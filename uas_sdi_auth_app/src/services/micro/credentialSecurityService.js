const bcrypt = require('bcryptjs');

class CredentialSecurityService {
  hashPassword(plainPassword) {
    return bcrypt.hashSync(plainPassword, 10);
  }

  verifyPassword(plainPassword, passwordHash) {
    return bcrypt.compareSync(plainPassword, passwordHash);
  }

  validateNewPasswordPair(newPassword, confirmPassword) {
    if (!newPassword || newPassword.length < 8) {
      return { valid: false, message: 'Kata sandi baru minimal harus 8 karakter.' };
    }
    if (newPassword !== confirmPassword) {
      return { valid: false, message: 'Konfirmasi kata sandi tidak cocok.' };
    }
    return { valid: true };
  }
}

module.exports = new CredentialSecurityService();
