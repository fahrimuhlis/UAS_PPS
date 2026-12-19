# ContentHub — Modul 5: Otentifikasi & Manajemen Akun (SOA + Node.js)

Implementasi **Service-Oriented Architecture (SOA) 4-Layer** untuk **Modul 5: Otentifikasi & Manajemen Akun (FR-AUT-01 s.d. FR-AUT-08)** dari studi kasus *SRS Sistem Manajemen Konten Pemasaran v1.6*.

## Arsitektur 4-Layer SOA
1. **Task Service Layer** (`src/services/task/`): `AuthSessionTaskService`, `AccountLifecycleTaskService`
2. **Micro Service Layer** (`src/services/micro/`): `CredentialSecurityService`, `RBACGuardValidationService`, `ProfileMediaValidationService`
3. **Entity Service Layer** (`src/services/entity/`): `UserService`, `SessionService`, `TaskReferenceService`
4. **Utility Service Layer** (`src/services/utility/`): `AuthMiddleware`, `EmailService`, `ActivityLogService`, `FileStorageService`

## Menjalankan Aplikasi
```bash
npm install
npm start
```
Akses aplikasi client-side di `http://localhost:3000`.
- Akun Demo Admin: `admin@contenthub.id` / `Password123!`
- Akun Demo Manager: `manager@contenthub.id` / `Password123!`
- Akun Demo Creator: `creator@contenthub.id` / `Password123!`

## Menjalankan Uji API
```bash
npm run test:api
```
