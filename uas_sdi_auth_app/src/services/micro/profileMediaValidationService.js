const { ALLOWED_PHOTO_MIMES, MAX_PHOTO_SIZE_BYTES } = require('../../config/constants');

class ProfileMediaValidationService {
  validatePhoto(file) {
    if (!file) return { valid: true };
    if (!ALLOWED_PHOTO_MIMES.includes(file.mimetype)) {
      return {
        valid: false,
        statusCode: 400,
        message: 'Format foto tidak didukung. Gunakan format JPG atau PNG.'
      };
    }
    if (file.size > MAX_PHOTO_SIZE_BYTES) {
      return {
        valid: false,
        statusCode: 413,
        message: 'Ukuran foto melebihi batas maksimal 5 MB.'
      };
    }
    return { valid: true };
  }
}

module.exports = new ProfileMediaValidationService();
