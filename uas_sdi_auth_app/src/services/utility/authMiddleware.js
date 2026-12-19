const jwt = require('jsonwebtoken');
const { JWT_SECRET } = require('../../config/constants');
const sessionService = require('../entity/sessionService');
const userService = require('../entity/userService');

function extractToken(req) {
  const authHeader = req.headers.authorization;
  if (authHeader && authHeader.startsWith('Bearer ')) {
    return authHeader.slice(7).trim();
  }
  if (req.cookies && req.cookies.accessToken) {
    return req.cookies.accessToken;
  }
  return null;
}

function requireAuth(req, res, next) {
  const token = extractToken(req);
  if (!token) {
    return res.status(401).json({
      success: false,
      message: 'Token sesi tidak ditemukan. Silakan login terlebih dahulu.'
    });
  }

  try {
    const decoded = jwt.verify(token, JWT_SECRET);
    const activeSession = sessionService.findValidSession(token);
    if (!activeSession) {
      return res.status(401).json({
        success: false,
        message: 'Sesi sudah tidak berlaku atau telah logout.'
      });
    }

    const user = userService.findById(decoded.userId);
    if (!user) {
      return res.status(401).json({
        success: false,
        message: 'Pengguna tidak ditemukan.'
      });
    }
    if (!user.is_active) {
      return res.status(403).json({
        success: false,
        message: 'Akun Anda tidak aktif. Hubungi Admin.'
      });
    }

    req.user = {
      id: user.id,
      name: user.name,
      email: user.email,
      role: user.role,
      isActive: Boolean(user.is_active)
    };
    req.token = token;
    next();
  } catch (err) {
    return res.status(401).json({
      success: false,
      message: 'Token JWT tidak valid atau telah kedaluwarsa.'
    });
  }
}

function requireRoles(...allowedRoles) {
  return (req, res, next) => {
    if (!req.user || !allowedRoles.includes(req.user.role)) {
      return res.status(403).json({
        success: false,
        message: `Akses ditolak. Diperlukan peran: ${allowedRoles.join(' / ')}.`
      });
    }
    next();
  };
}

module.exports = { requireAuth, requireRoles, extractToken };
