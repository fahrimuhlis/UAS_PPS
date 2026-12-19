const { ALLOWED_ROLES } = require('../../config/constants');
const userService = require('../entity/userService');
const sessionService = require('../entity/sessionService');
const credentialSecurityService = require('../micro/credentialSecurityService');
const rbacGuardValidationService = require('../micro/rbacGuardValidationService');
const profileMediaValidationService = require('../micro/profileMediaValidationService');
const emailService = require('../utility/emailService');
const activityLogService = require('../utility/activityLogService');
const fileStorageService = require('../utility/fileStorageService');

class AccountLifecycleTaskService {
  /**
   * FR-AUT-05: Register New User (Admin)
   * Orchestrates: RBACGuard (caller Admin via middleware) -> Input & Email Uniqueness Check ->
   * CredentialSecurityService (bcrypt hash) -> UserService (save user) ->
   * EmailService (send temporary credential) -> ActivityLogService (audit)
   */
  registerNewUser({ actor, name, email, role, tempPassword, phone = '', ipAddress = '127.0.0.1' }) {
    if (!name || !name.trim() || !email || !email.trim() || !role || !tempPassword) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Input ditolak: nama, email, role, dan tempPassword wajib diisi.'
        }
      };
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email.trim())) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Input ditolak: format email tidak valid.'
        }
      };
    }

    if (!ALLOWED_ROLES.includes(role)) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: `Input ditolak: role harus salah satu dari ${ALLOWED_ROLES.join(', ')}.`
        }
      };
    }

    if (String(tempPassword).length < 8) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Input ditolak: tempPassword minimal 8 karakter.'
        }
      };
    }

    const existing = userService.findByEmail(email.trim());
    if (existing) {
      return {
        statusCode: 409,
        body: {
          success: false,
          message: 'Email sudah digunakan oleh akun lain.'
        }
      };
    }

    const passwordHash = credentialSecurityService.hashPassword(tempPassword);
    const createdUser = userService.createUser({
      name,
      email,
      phone,
      passwordHash,
      role
    });

    const emailStatus = emailService.sendAccountNotice({
      recipientEmail: createdUser.email,
      noticeType: 'NEW_ACCOUNT_CREDENTIALS',
      payload: { name: createdUser.name, role: createdUser.role }
    });

    activityLogService.recordAuthEvent({
      userId: actor.id,
      actionType: 'REGISTER_USER',
      description: `Admin (${actor.email}) mendaftarkan akun baru: ${createdUser.email} sebagai ${createdUser.role}`,
      ipAddress
    });

    return {
      statusCode: 201,
      body: {
        success: true,
        message: 'Pengguna baru berhasil didaftarkan.',
        data: {
          user: createdUser,
          emailSent: emailStatus.sent
        }
      }
    };
  }

  /**
   * FR-AUT-03: Update Own Profile
   */
  updateOwnProfile({ user, name, phone, file, ipAddress = '127.0.0.1' }) {
    if (!name || !name.trim()) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Nama lengkap wajib diisi.'
        }
      };
    }

    const mediaCheck = profileMediaValidationService.validatePhoto(file);
    if (!mediaCheck.valid) {
      return {
        statusCode: mediaCheck.statusCode,
        body: { success: false, message: mediaCheck.message }
      };
    }

    const taskCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(user.id);
    if (!taskCheck.allowed) {
      return {
        statusCode: taskCheck.statusCode,
        body: {
          success: false,
          message: taskCheck.message,
          activeTasks: taskCheck.activeTasks
        }
      };
    }

    let photoUrl;
    if (file) {
      const stored = fileStorageService.saveProfilePhoto(user.id, file);
      photoUrl = stored.photoUrl;
    }

    const updated = userService.updateProfile(user.id, { name, phone, photoUrl });
    activityLogService.recordAuthEvent({
      userId: user.id,
      actionType: 'UPDATE_PROFILE',
      description: `Pengguna memperbarui profil akun: ${user.email}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Profil berhasil diperbarui.',
        data: updated
      }
    };
  }

  /**
   * FR-AUT-04: Change Password
   */
  changePassword({ user, oldPassword, newPassword, confirmPassword, ipAddress = '127.0.0.1' }) {
    if (!oldPassword || !newPassword || !confirmPassword) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Kata sandi lama, baru, dan konfirmasi wajib diisi.'
        }
      };
    }

    const pairCheck = credentialSecurityService.validateNewPasswordPair(newPassword, confirmPassword);
    if (!pairCheck.valid) {
      return {
        statusCode: 400,
        body: { success: false, message: pairCheck.message }
      };
    }

    const dbUser = userService.findById(user.id);
    if (!credentialSecurityService.verifyPassword(oldPassword, dbUser.password_hash)) {
      return {
        statusCode: 401,
        body: {
          success: false,
          message: 'Kata sandi lama tidak sesuai.'
        }
      };
    }

    const reviewCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(user.id, 'Review');
    if (!reviewCheck.allowed) {
      return {
        statusCode: reviewCheck.statusCode,
        body: {
          success: false,
          message: reviewCheck.message,
          activeTasks: reviewCheck.activeTasks
        }
      };
    }

    const newHash = credentialSecurityService.hashPassword(newPassword);
    userService.updatePassword(user.id, newHash);
    emailService.sendAccountNotice({
      recipientEmail: dbUser.email,
      noticeType: 'PASSWORD_CHANGED',
      payload: { changedAt: new Date().toISOString() }
    });
    activityLogService.recordAuthEvent({
      userId: user.id,
      actionType: 'CHANGE_PASSWORD',
      description: `Pengguna mengubah kata sandi akun: ${dbUser.email}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Kata sandi berhasil diperbarui.'
      }
    };
  }

  /**
   * FR-AUT-07: Update User Role (Admin)
   */
  updateUserRole({ actor, targetUserId, newRole, ipAddress = '127.0.0.1' }) {
    if (!ALLOWED_ROLES.includes(newRole)) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: `Role tidak valid. Pilih salah satu: ${ALLOWED_ROLES.join(', ')}.`
        }
      };
    }

    const targetUser = userService.findById(targetUserId);
    if (!targetUser) {
      return {
        statusCode: 404,
        body: { success: false, message: 'Pengguna tidak ditemukan.' }
      };
    }

    const adminCheck = rbacGuardValidationService.ensureNotLastActiveAdmin(targetUser, newRole, false);
    if (!adminCheck.allowed) {
      return {
        statusCode: adminCheck.statusCode,
        body: { success: false, message: adminCheck.message }
      };
    }

    const updated = userService.updateRole(targetUserId, newRole);
    activityLogService.recordAuthEvent({
      userId: actor.id,
      actionType: 'UPDATE_ROLE',
      description: `Admin (${actor.email}) mengubah role ${targetUser.email} menjadi ${newRole}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Peran pengguna berhasil diperbarui.',
        data: updated
      }
    };
  }

  /**
   * FR-AUT-08: Deactivate User Account (Admin)
   */
  deactivateUser({ actor, targetUserId, ipAddress = '127.0.0.1' }) {
    const targetUser = userService.findById(targetUserId);
    if (!targetUser) {
      return {
        statusCode: 404,
        body: { success: false, message: 'Pengguna tidak ditemukan.' }
      };
    }

    const adminCheck = rbacGuardValidationService.ensureNotLastActiveAdmin(targetUser, null, true);
    if (!adminCheck.allowed) {
      return {
        statusCode: adminCheck.statusCode,
        body: { success: false, message: adminCheck.message }
      };
    }

    const taskCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(targetUserId);
    if (!taskCheck.allowed) {
      return {
        statusCode: taskCheck.statusCode,
        body: {
          success: false,
          message: taskCheck.message,
          activeTasks: taskCheck.activeTasks
        }
      };
    }

    const updated = userService.deactivateUser(targetUserId);
    sessionService.revokeAllUserSessions(targetUserId);
    activityLogService.recordAuthEvent({
      userId: actor.id,
      actionType: 'DEACTIVATE_USER',
      description: `Admin (${actor.email}) menonaktifkan akun ${targetUser.email}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Akun pengguna berhasil dinonaktifkan dan sesi diinvalidasi.',
        data: updated
      }
    };
  }

  /**
   * FR-AUT-08: Delete User Account (Admin)
   */
  deleteUser({ actor, targetUserId, ipAddress = '127.0.0.1' }) {
    const targetUser = userService.findById(targetUserId);
    if (!targetUser) {
      return {
        statusCode: 404,
        body: { success: false, message: 'Pengguna tidak ditemukan.' }
      };
    }

    const adminCheck = rbacGuardValidationService.ensureNotLastActiveAdmin(targetUser, null, true);
    if (!adminCheck.allowed) {
      return {
        statusCode: adminCheck.statusCode,
        body: { success: false, message: adminCheck.message }
      };
    }

    const taskCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(targetUserId);
    if (!taskCheck.allowed) {
      return {
        statusCode: taskCheck.statusCode,
        body: {
          success: false,
          message: taskCheck.message,
          activeTasks: taskCheck.activeTasks
        }
      };
    }

    sessionService.revokeAllUserSessions(targetUserId);
    const deleted = userService.deleteUser(targetUserId);
    activityLogService.recordAuthEvent({
      userId: actor.id,
      actionType: 'DELETE_USER',
      description: `Admin (${actor.email}) menghapus akun ${targetUser.email}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Akun pengguna berhasil dihapus.',
        data: deleted
      }
    };
  }
}

module.exports = new AccountLifecycleTaskService();
