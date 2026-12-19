const { db } = require('../../db/database');

class UserService {
  findById(id) {
    return db.prepare('SELECT * FROM users WHERE id = ?').get(id);
  }

  findByEmail(email) {
    return db.prepare('SELECT * FROM users WHERE LOWER(email) = LOWER(?)').get(email);
  }

  sanitizeUser(row) {
    if (!row) return null;
    return {
      id: row.id,
      name: row.name,
      email: row.email,
      phone: row.phone,
      role: row.role,
      isActive: Boolean(row.is_active),
      photoUrl: row.photo_url,
      createdAt: row.created_at,
      updatedAt: row.updated_at
    };
  }

  listUsers({ keyword = '', role = '', isActive = '', page = 1, limit = 10 }) {
    const conditions = [];
    const params = [];

    if (keyword) {
      conditions.push('(LOWER(name) LIKE LOWER(?) OR LOWER(email) LIKE LOWER(?))');
      params.push(`%${keyword}%`, `%${keyword}%`);
    }
    if (role) {
      conditions.push('role = ?');
      params.push(role);
    }
    if (isActive !== '' && isActive !== undefined) {
      conditions.push('is_active = ?');
      params.push(isActive === 'true' || isActive === true || isActive === '1' ? 1 : 0);
    }

    const whereClause = conditions.length > 0 ? `WHERE ${conditions.join(' AND ')}` : '';
    const offset = (Math.max(1, Number(page)) - 1) * Math.max(1, Number(limit));

    const totalRow = db
      .prepare(`SELECT COUNT(*) AS total FROM users ${whereClause}`)
      .get(...params);

    const rows = db
      .prepare(`SELECT * FROM users ${whereClause} ORDER BY id DESC LIMIT ? OFFSET ?`)
      .all(...params, Number(limit), offset);

    return {
      items: rows.map((r) => this.sanitizeUser(r)),
      pagination: {
        total: totalRow.total,
        page: Number(page),
        limit: Number(limit)
      }
    };
  }

  createUser({ name, email, phone = '', passwordHash, role }) {
    const stmt = db.prepare(
      'INSERT INTO users (name, email, phone, password_hash, role, is_active) VALUES (?, ?, ?, ?, ?, 1)'
    );
    const result = stmt.run(name.trim(), email.trim().toLowerCase(), phone, passwordHash, role);
    return this.sanitizeUser(this.findById(result.lastInsertRowid));
  }

  updateProfile(userId, { name, phone, photoUrl }) {
    const existing = this.findById(userId);
    if (!existing) return null;
    db.prepare(
      "UPDATE users SET name = ?, phone = ?, photo_url = ?, updated_at = datetime('now') WHERE id = ?"
    ).run(
      name !== undefined ? name.trim() : existing.name,
      phone !== undefined ? phone.trim() : existing.phone,
      photoUrl !== undefined ? photoUrl : existing.photo_url,
      userId
    );
    return this.sanitizeUser(this.findById(userId));
  }

  updatePassword(userId, newPasswordHash) {
    db.prepare("UPDATE users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?").run(
      newPasswordHash,
      userId
    );
  }

  updateRole(userId, newRole) {
    db.prepare("UPDATE users SET role = ?, updated_at = datetime('now') WHERE id = ?").run(
      newRole,
      userId
    );
    return this.sanitizeUser(this.findById(userId));
  }

  deactivateUser(userId) {
    db.prepare("UPDATE users SET is_active = 0, updated_at = datetime('now') WHERE id = ?").run(userId);
    return this.sanitizeUser(this.findById(userId));
  }

  deleteUser(userId) {
    const existing = this.findById(userId);
    if (!existing) return null;
    db.prepare('DELETE FROM users WHERE id = ?').run(userId);
    return this.sanitizeUser(existing);
  }

  countActiveAdmins() {
    const row = db
      .prepare("SELECT COUNT(*) AS cnt FROM users WHERE role = 'Admin' AND is_active = 1")
      .get();
    return row.cnt;
  }
}

module.exports = new UserService();
