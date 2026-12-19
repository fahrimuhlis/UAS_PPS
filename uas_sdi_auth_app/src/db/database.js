const path = require('path');
const fs = require('fs');
const { DatabaseSync } = require('node:sqlite');
const bcrypt = require('bcryptjs');

const dataDir = path.join(__dirname, '..', '..', 'data');
if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir, { recursive: true });
}

const dbPath = path.join(dataDir, 'content_hub.db');
const db = new DatabaseSync(dbPath);

function initDatabase() {
  db.exec(`
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      phone TEXT DEFAULT '',
      password_hash TEXT NOT NULL,
      role TEXT NOT NULL CHECK(role IN ('Admin', 'Manager', 'Creator')),
      is_active INTEGER NOT NULL DEFAULT 1,
      photo_url TEXT DEFAULT '',
      created_at TEXT NOT NULL DEFAULT (datetime('now')),
      updated_at TEXT NOT NULL DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS sessions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      token TEXT NOT NULL UNIQUE,
      remember_me INTEGER NOT NULL DEFAULT 0,
      expires_at TEXT NOT NULL,
      is_revoked INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT (datetime('now')),
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS content_tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      title TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('Draft', 'In Progress', 'Review', 'Approved')),
      created_at TEXT NOT NULL DEFAULT (datetime('now')),
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS activity_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER,
      action_type TEXT NOT NULL,
      description TEXT NOT NULL,
      ip_address TEXT DEFAULT '127.0.0.1',
      created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
  `);

  const countRow = db.prepare('SELECT COUNT(*) AS cnt FROM users').get();
  if (countRow.cnt === 0) {
    const defaultHash = bcrypt.hashSync('Password123!', 10);
    const insertUser = db.prepare(
      'INSERT INTO users (name, email, phone, password_hash, role, is_active) VALUES (?, ?, ?, ?, ?, ?)'
    );
    insertUser.run('Fahri Muhlis Abdillah', 'admin@contenthub.id', '081234567890', defaultHash, 'Admin', 1);
    insertUser.run('Siti Rahmawati', 'manager@contenthub.id', '081234567891', defaultHash, 'Manager', 1);
    insertUser.run('Budi Santoso', 'creator@contenthub.id', '081234567892', defaultHash, 'Creator', 1);

    // Seed active task for Creator (user_id = 3) so FR-AUT-03/04/08 blocking rule can be demonstrated
    const insertTask = db.prepare(
      'INSERT INTO content_tasks (user_id, title, status) VALUES (?, ?, ?)'
    );
    insertTask.run(3, 'Kampanye Promo Akhir Tahun - Video Reels', 'In Progress');
  }
}

module.exports = { db, initDatabase };
