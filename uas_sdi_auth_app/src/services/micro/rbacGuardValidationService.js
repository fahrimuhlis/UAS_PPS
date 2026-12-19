const userService = require('../entity/userService');
const taskReferenceService = require('../entity/taskReferenceService');

class RBACGuardValidationService {
  ensureNotLastActiveAdmin(targetUser, nextRole = null, isDeactivating = false) {
    const isCurrentlyActiveAdmin = targetUser.role === 'Admin' && targetUser.is_active === 1;
    const losesAdminPrivilege =
      (nextRole && nextRole !== 'Admin') || isDeactivating;

    if (isCurrentlyActiveAdmin && losesAdminPrivilege) {
      const activeAdminCount = userService.countActiveAdmins();
      if (activeAdminCount <= 1) {
        return {
          allowed: false,
          statusCode: 403,
          message: 'Tidak dapat mengubah atau menonaktifkan satu-satunya Admin aktif yang tersisa.'
        };
      }
    }
    return { allowed: true };
  }

  ensureNoBlockingActiveTasks(userId, statusFilter = null) {
    const check = taskReferenceService.getActiveTasksByUser(userId, statusFilter);
    if (check.hasBlockingTasks) {
      return {
        allowed: false,
        statusCode: 409,
        message: `Mutasi ditolak: pengguna masih memiliki ${check.activeTaskCount} tugas konten aktif (${check.tasks.map((t) => t.status).join(', ')}). Alihkan tugas terlebih dahulu.`,
        activeTasks: check.tasks
      };
    }
    return { allowed: true };
  }
}

module.exports = new RBACGuardValidationService();
