const jwt = require('jsonwebtoken');
const { db } = require('../../db/database');
const {
  JWT_SECRET,
  TOKEN_TTL_DEFAULT,
  TOKEN_TTL_REMEMBER
} = require('../../config/constants');

class SessionService {
  createSession(user, rememberMe = false) {
    const ttl = rememberMe ? TOKEN_TTL_REMEMBER : TOKEN_TTL_DEFAULT;
    const msDuration = rememberMe ? 30 * 24 * 3600 * 1000 : 24 * 3600 * 1000;
    const expiresAt = new Date(Date.now() + msDuration).toISOString();

    const token = jwt.sign(
      { userId: user.id, email: user.email, role: user.role },
      JWT_SECRET,
      { expiresIn: ttl }
    );

    db.prepare(
      'INSERT INTO sessions (user_id, token, remember_me, expires_at, is_revoked) VALUES (?, ?, ?, ?, 0)'
    ).run(user.id, token, rememberMe ? 1 : 0, expiresAt);

    return { token, expiresAt, maxAgeMs: msDuration };
  }

  findValidSession(token) {
    return db
      .prepare(
        "SELECT * FROM sessions WHERE token = ? AND is_revoked = 0 AND datetime(expires_at) > datetime('now')"
      )
      .get(token);
  }

  revokeToken(token) {
    db.prepare('UPDATE sessions SET is_revoked = 1 WHERE token = ?').run(token);
  }

  revokeAllUserSessions(userId) {
    db.prepare('UPDATE sessions SET is_revoked = 1 WHERE user_id = ?').run(userId);
  }
}

module.exports = new SessionService();
