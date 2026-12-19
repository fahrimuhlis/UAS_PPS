const { db } = require('../../db/database');

class ActivityLogService {
  recordAuthEvent({ userId = null, actionType, description, ipAddress = '127.0.0.1' }) {
    const stmt = db.prepare(
      'INSERT INTO activity_logs (user_id, action_type, description, ip_address) VALUES (?, ?, ?, ?)'
    );
    const result = stmt.run(userId, actionType, description, ipAddress);
    return {
      id: result.lastInsertRowid,
      userId,
      actionType,
      description,
      ipAddress,
      createdAt: new Date().toISOString()
    };
  }

  getRecentLogs(limit = 50) {
    return db
      .prepare(`
        SELECT
          al.id,
          al.user_id,
          al.action_type,
          al.description,
          al.ip_address,
          al.created_at,
          COALESCE(u.name, 'Sistem / Tamu') AS user_name,
          COALESCE(u.email, '-') AS user_email,
          COALESCE(u.role, '-') AS user_role
        FROM activity_logs al
        LEFT JOIN users u ON u.id = al.user_id
        ORDER BY al.id DESC
        LIMIT ?
      `)
      .all(limit);
  }

  getDashboardSummary() {
    const activeUsers = db.prepare('SELECT COUNT(*) AS cnt FROM users WHERE is_active = 1').get().cnt;
    const inactiveUsers = db.prepare('SELECT COUNT(*) AS cnt FROM users WHERE is_active = 0').get().cnt;
    const totalLogs = db.prepare('SELECT COUNT(*) AS cnt FROM activity_logs').get().cnt;
    const todayLogs = db
      .prepare("SELECT COUNT(*) AS cnt FROM activity_logs WHERE date(created_at, 'localtime') = date('now', 'localtime')")
      .get().cnt;
    const recentLogs = this.getRecentLogs(10);

    return {
      activeUsers,
      inactiveUsers,
      totalLogs,
      todayLogs,
      recentLogs
    };
  }
}

module.exports = new ActivityLogService();
