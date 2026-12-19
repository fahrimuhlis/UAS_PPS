const fs = require('fs');
const path = require('path');

const uploadDir = path.join(__dirname, '..', '..', '..', 'uploads', 'profile-photos');
if (!fs.existsSync(uploadDir)) {
  fs.mkdirSync(uploadDir, { recursive: true });
}

class FileStorageService {
  saveProfilePhoto(userId, file) {
    if (!file) return null;
    const ext = file.mimetype === 'image/png' ? '.png' : '.jpg';
    const filename = `user_${userId}_${Date.now()}${ext}`;
    const fullPath = path.join(uploadDir, filename);
    fs.writeFileSync(fullPath, file.buffer);
    return {
      fileName: filename,
      photoUrl: `/uploads/profile-photos/${filename}`
    };
  }
}

module.exports = new FileStorageService();
