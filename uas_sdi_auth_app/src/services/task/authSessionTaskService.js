const userService = require('../entity/userService');
const sessionService = require('../entity/sessionService');
const credentialSecurityService = require('../micro/credentialSecurityService');
const activityLogService = require('../utility/activityLogService');

class AuthSessionTaskService {
  login({ email, password, rememberMe = false, ipAddress = '127.0.0.1' }) {
    if (!email || !password) {
      return {
        statusCode: 400,
        body: {
          success: false,
          message: 'Email dan kata sandi wajib diisi.'
        }
      };
    }

    const user = userService.findByEmail(email.trim());
    if (!user) {
      activityLogService.recordAuthEvent({
        userId: null,
        actionType: 'LOGIN_FAILED',
        description: `Percobaan login gagal untuk email tidak terdaftar: ${email}`,
        ipAddress
      });
      return {
        statusCode: 401,
        body: {
          success: false,
          message: 'Email atau kata sandi salah.'
        }
      };
    }

    if (!user.is_active) {
      activityLogService.recordAuthEvent({
        userId: user.id,
        actionType: 'LOGIN_BLOCKED_INACTIVE',
        description: `Login ditolak karena akun nonaktif: ${user.email}`,
        ipAddress
      });
      return {
        statusCode: 403,
        body: {
          success: false,
          message: 'Akun Anda tidak aktif. Hubungi Admin.'
        }
      };
    }

    const passwordValid = credentialSecurityService.verifyPassword(password, user.password_hash);
    if (!passwordValid) {
      activityLogService.recordAuthEvent({
        userId: user.id,
        actionType: 'LOGIN_FAILED',
        description: `Kata sandi tidak cocok untuk akun: ${user.email}`,
        ipAddress
      });
      return {
        statusCode: 401,
        body: {
          success: false,
          message: 'Email atau kata sandi salah.'
        }
      };
    }

    const session = sessionService.createSession(user, Boolean(rememberMe));
    activityLogService.recordAuthEvent({
      userId: user.id,
      actionType: 'LOGIN_SUCCESS',
      description: `Pengguna berhasil login (role: ${user.role}, rememberMe: ${Boolean(rememberMe)})`,
      ipAddress
    });

    return {
      statusCode: 200,
      cookieMaxAge: session.maxAgeMs,
      token: session.token,
      body: {
        success: true,
        message: 'Login berhasil.',
        data: {
          accessToken: session.token,
          expiresAt: session.expiresAt,
          userProfile: userService.sanitizeUser(user),
          role: user.role
        }
      }
    };
  }

  logout({ user, token, ipAddress = '127.0.0.1' }) {
    sessionService.revokeToken(token);
    activityLogService.recordAuthEvent({
      userId: user.id,
      actionType: 'LOGOUT_SUCCESS',
      description: `Pengguna logout dan sesi diinvalidasi: ${user.email}`,
      ipAddress
    });

    return {
      statusCode: 200,
      body: {
        success: true,
        message: 'Logout berhasil. Token sesi telah diinvalidasi.'
      }
    };
  }
}

module.exports = new AuthSessionTaskService();
