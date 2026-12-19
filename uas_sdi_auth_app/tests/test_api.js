const http = require('http');
const app = require('../src/server');

function request(port, method, path, body = null, token = null) {
  return new Promise((resolve, reject) => {
    const data = body ? JSON.stringify(body) : null;
    const headers = {};
    if (data) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = Buffer.byteLength(data);
    }
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const req = http.request({ hostname: '127.0.0.1', port, path, method, headers }, (res) => {
      let raw = '';
      res.on('data', (chunk) => (raw += chunk));
      res.on('end', () => {
        try {
          resolve({ status: res.statusCode, body: JSON.parse(raw) });
        } catch {
          resolve({ status: res.statusCode, body: raw });
        }
      });
    });
    req.on('error', reject);
    if (data) req.write(data);
    req.end();
  });
}

async function runTests() {
  const server = app.listen(0);
  const { port } = server.address();

  try {
    // Login as Manager (0 active tasks) and Creator (1 active task 'In Progress')
    const managerLogin = await request(port, 'POST', '/api/v1/auth/login', {
      email: 'manager@contenthub.id',
      password: 'Password123!'
    });
    const managerToken = managerLogin.body.data.accessToken;
    const origManagerName = managerLogin.body.data.userProfile.name;
    const origManagerPhone = managerLogin.body.data.userProfile.phone;

    const creatorLogin = await request(port, 'POST', '/api/v1/auth/login', {
      email: 'creator@contenthub.id',
      password: 'Password123!'
    });
    const creatorToken = creatorLogin.body.data.accessToken;

    const results = [];

    // TC-01: Update Own Profile valid (SUCCESS -> 200)
    const t1 = await request(
      port,
      'PUT',
      '/api/v1/users/me',
      { name: origManagerName, phone: origManagerPhone || '081234567891' },
      managerToken
    );
    results.push({
      no: 1,
      scenario: 'Edit Profil valid (Manager — FR-AUT-03)',
      expected: 200,
      actual: t1.status,
      message: t1.body.message,
      pass: t1.status === 200
    });

    // TC-02: Update Own Profile blocked by active task (FAILED -> 409)
    const t2 = await request(
      port,
      'PUT',
      '/api/v1/users/me',
      { name: 'Budi Santoso Updated', phone: '081299998888' },
      creatorToken
    );
    results.push({
      no: 2,
      scenario: 'Edit Profil ditolak karena tugas aktif (Creator — FR-AUT-03)',
      expected: 409,
      actual: t2.status,
      message: t2.body.message,
      pass: t2.status === 409
    });

    // TC-03: Update Own Profile with empty name (FAILED -> 400)
    const t3 = await request(
      port,
      'PUT',
      '/api/v1/users/me',
      { name: '', phone: '081234567891' },
      managerToken
    );
    results.push({
      no: 3,
      scenario: 'Edit Profil nama kosong (FR-AUT-03)',
      expected: 400,
      actual: t3.status,
      message: t3.body.message,
      pass: t3.status === 400
    });

    // TC-04: Update Own Profile without token (FAILED -> 401)
    const t4 = await request(port, 'PUT', '/api/v1/users/me', { name: 'Tanpa Token', phone: '0812' }, null);
    results.push({
      no: 4,
      scenario: 'Edit Profil tanpa token autentikasi',
      expected: 401,
      actual: t4.status,
      message: t4.body.message,
      pass: t4.status === 401
    });

    // TC-05: Change Password valid (SUCCESS -> 200)
    const t5 = await request(
      port,
      'PUT',
      '/api/v1/users/me/password',
      { oldPassword: 'Password123!', newPassword: 'NewPass123!', confirmPassword: 'NewPass123!' },
      managerToken
    );
    results.push({
      no: 5,
      scenario: 'Ganti Password valid (Manager — FR-AUT-04)',
      expected: 200,
      actual: t5.status,
      message: t5.body.message,
      pass: t5.status === 200
    });

    // TC-06: Change Password wrong old password (FAILED -> 401)
    const t6 = await request(
      port,
      'PUT',
      '/api/v1/users/me/password',
      { oldPassword: 'SalahPassword!', newPassword: 'Password123!', confirmPassword: 'Password123!' },
      managerToken
    );
    results.push({
      no: 6,
      scenario: 'Ganti Password kata sandi lama salah (FR-AUT-04)',
      expected: 401,
      actual: t6.status,
      message: t6.body.message,
      pass: t6.status === 401
    });

    // TC-07: Change Password too short / mismatch (FAILED -> 400)
    const t7 = await request(
      port,
      'PUT',
      '/api/v1/users/me/password',
      { oldPassword: 'NewPass123!', newPassword: '123', confirmPassword: '456' },
      managerToken
    );
    results.push({
      no: 7,
      scenario: 'Ganti Password baru < 8 karakter (FR-AUT-04)',
      expected: 400,
      actual: t7.status,
      message: t7.body.message,
      pass: t7.status === 400
    });

    // Restore Manager password back to default Password123!
    await request(
      port,
      'PUT',
      '/api/v1/users/me/password',
      { oldPassword: 'NewPass123!', newPassword: 'Password123!', confirmPassword: 'Password123!' },
      managerToken
    );

    // Check Global Activity Logs endpoint
    const logsRes = await request(port, 'GET', '/api/v1/logs/auth-events?limit=5', null, managerToken);
    results.push({
      no: 8,
      scenario: 'Membaca Log Aktivitas Global (/api/v1/logs/auth-events)',
      expected: 200,
      actual: logsRes.status,
      message: `${(logsRes.body.data || []).length} log terbaru dikembalikan`,
      pass: logsRes.status === 200 && Array.isArray(logsRes.body.data)
    });

    console.log(JSON.stringify(results, null, 2));
    if (results.some((r) => !r.pass)) process.exitCode = 1;
  } finally {
    server.close();
  }
}

runTests();
