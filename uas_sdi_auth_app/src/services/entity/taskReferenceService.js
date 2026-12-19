const { db } = require('../../db/database');
const { ACTIVE_TASK_STATUSES } = require('../../config/constants');

class TaskReferenceService {
  getActiveTasksByUser(userId, statusFilter = null) {
    const statuses = statusFilter ? [statusFilter] : ACTIVE_TASK_STATUSES;
    const placeholders = statuses.map(() => '?').join(', ');
    const tasks = db
      .prepare(`SELECT * FROM content_tasks WHERE user_id = ? AND status IN (${placeholders})`)
      .all(userId, ...statuses);
    return {
      userId: Number(userId),
      activeTaskCount: tasks.length,
      hasBlockingTasks: tasks.length > 0,
      tasks
    };
  }
}

module.exports = new TaskReferenceService();
