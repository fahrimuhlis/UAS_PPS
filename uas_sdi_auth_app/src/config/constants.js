module.exports = {
  PORT: process.env.PORT || 3000,
  JWT_SECRET: process.env.JWT_SECRET || 'contenthub-soa-jwt-secret-2026',
  TOKEN_TTL_DEFAULT: '24h',
  TOKEN_TTL_REMEMBER: '30d',
  MAX_PHOTO_SIZE_BYTES: 5 * 1024 * 1024, // 5 MB
  ALLOWED_PHOTO_MIMES: ['image/jpeg', 'image/png'],
  ALLOWED_ROLES: ['Admin', 'Manager', 'Creator'],
  ACTIVE_TASK_STATUSES: ['In Progress', 'Review']
};
