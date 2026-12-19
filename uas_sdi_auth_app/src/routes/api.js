const express = require('express');
const multer = require('multer');
const { requireAuth, requireRoles } = require('../services/utility/authMiddleware');
const authSessionTaskService = require('../services/task/authSessionTaskService');
const accountLifecycleTaskService = require('../services/task/accountLifecycleTaskService');
const userService = require('../services/entity/userService');
const taskReferenceService = require('../services/entity/taskReferenceService');
const activityLogService = require('../services/utility/activityLogService');

const router = express.Router();
const upload = multer({ storage: multer.memoryStorage() });

// 1. Login User (FR-AUT-01)
router.post('/auth/login', (req, res) => {
  const { email, password, rememberMe } = req.body || {};
  const result = authSessionTaskService.login({
    email,
    password,
    rememberMe,
    ipAddress: req.ip
  });

  if (result.token) {
    res.cookie('accessToken', result.token, {
      httpOnly: true,
      sameSite: 'lax',
      maxAge: result.cookieMaxAge
    });
  }
  return res.status(result.statusCode).json(result.body);
});

// 2. Logout User (FR-AUT-02)
router.post('/auth/logout', requireAuth, (req, res) => {
  const result = authSessionTaskService.logout({
    user: req.user,
    token: req.token,
    ipAddress: req.ip
  });
  res.clearCookie('accessToken');
  return res.status(result.statusCode).json(result.body);
});

// 3. Verify Active Session
router.get('/auth/session', requireAuth, (req, res) => {
  return res.status(200).json({
    success: true,
    message: 'Sesi aktif valid.',
    data: req.user
  });
});

// 4. Get Own Profile (FR-AUT-03)
router.get('/users/me', requireAuth, (req, res) => {
  const user = userService.sanitizeUser(userService.findById(req.user.id));
  return res.status(200).json({
    success: true,
    data: user
  });
});

// 5. Update Own Profile (FR-AUT-03)
router.put('/users/me', requireAuth, upload.single('photoFile'), (req, res) => {
  const { name, phone } = req.body || {};
  const result = accountLifecycleTaskService.updateOwnProfile({
    user: req.user,
    name,
    phone,
    file: req.file,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 6. Change Password (FR-AUT-04)
router.put('/users/me/password', requireAuth, (req, res) => {
  const { oldPassword, newPassword, confirmPassword } = req.body || {};
  const result = accountLifecycleTaskService.changePassword({
    user: req.user,
    oldPassword,
    newPassword,
    confirmPassword,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 7. Register New User - Admin Only (FR-AUT-05)
router.post('/users', requireAuth, requireRoles('Admin'), (req, res) => {
  const { name, email, role, tempPassword, phone } = req.body || {};
  const result = accountLifecycleTaskService.registerNewUser({
    actor: req.user,
    name,
    email,
    role,
    tempPassword,
    phone,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 8. List / Search Users - Admin Only (FR-AUT-06)
router.get('/users', requireAuth, requireRoles('Admin'), (req, res) => {
  const { keyword, role, isActive, page, limit } = req.query;
  const result = userService.listUsers({ keyword, role, isActive, page, limit });
  return res.status(200).json({
    success: true,
    data: result.items,
    pagination: result.pagination
  });
});

// 9. Get User Detail - Admin Only (FR-AUT-06)
router.get('/users/:userId', requireAuth, requireRoles('Admin'), (req, res) => {
  const user = userService.findById(req.params.userId);
  if (!user) {
    return res.status(404).json({ success: false, message: 'Pengguna tidak ditemukan.' });
  }
  return res.status(200).json({
    success: true,
    data: userService.sanitizeUser(user)
  });
});

// 10. Update User Role - Admin Only (FR-AUT-07)
router.patch('/users/:userId/role', requireAuth, requireRoles('Admin'), (req, res) => {
  const { newRole } = req.body || {};
  const result = accountLifecycleTaskService.updateUserRole({
    actor: req.user,
    targetUserId: req.params.userId,
    newRole,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 11. Deactivate User - Admin Only (FR-AUT-08)
router.patch('/users/:userId/deactivate', requireAuth, requireRoles('Admin'), (req, res) => {
  const result = accountLifecycleTaskService.deactivateUser({
    actor: req.user,
    targetUserId: req.params.userId,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 12. Delete User Account - Admin Only (FR-AUT-08)
router.delete('/users/:userId', requireAuth, requireRoles('Admin'), (req, res) => {
  const result = accountLifecycleTaskService.deleteUser({
    actor: req.user,
    targetUserId: req.params.userId,
    ipAddress: req.ip
  });
  return res.status(result.statusCode).json(result.body);
});

// 13. Check User Active Tasks (Entity Service endpoint)
router.get('/users/:userId/active-tasks', requireAuth, (req, res) => {
  const user = userService.findById(req.params.userId);
  if (!user) {
    return res.status(404).json({ success: false, message: 'Pengguna tidak ditemukan.' });
  }
  const result = taskReferenceService.getActiveTasksByUser(req.params.userId, req.query.statusFilter);
  return res.status(200).json({
    success: true,
    data: result
  });
});

// 14. Recent Activity Logs - Authenticated users (global database activity view)
router.get('/logs/auth-events', requireAuth, (req, res) => {
  const limit = Math.min(Math.max(Number(req.query.limit) || 100, 1), 500);
  const logs = activityLogService.getRecentLogs(limit);
  return res.status(200).json({ success: true, data: logs });
});

// 15. Dashboard Summary - Authenticated users
router.get('/dashboard/summary', requireAuth, (req, res) => {
  const summary = activityLogService.getDashboardSummary();
  return res.status(200).json({ success: true, data: summary });
});

module.exports = router;
