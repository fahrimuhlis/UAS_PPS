const API_BASE = '/api/v1';

const DEMO_ACCOUNTS = {
  Admin: { email: 'admin@contenthub.id', password: 'Password123!' },
  Manager: { email: 'manager@contenthub.id', password: 'Password123!' },
  Creator: { email: 'creator@contenthub.id', password: 'Password123!' }
};

const ROLE_TITLES = {
  Admin: 'Administrator Sistem',
  Manager: 'Manajer Konten',
  Creator: 'Kreator Konten'
};

const ACTION_LABELS = {
  LOGIN_SUCCESS: { label: 'Login', tone: 'neutral' },
  LOGIN_FAILED: { label: 'Login Gagal', tone: 'danger' },
  LOGIN_BLOCKED_INACTIVE: { label: 'Akun Nonaktif', tone: 'danger' },
  LOGOUT_SUCCESS: { label: 'Logout', tone: 'neutral' },
  UPDATE_PROFILE: { label: 'Edit Profil', tone: 'success' },
  CHANGE_PASSWORD: { label: 'Ganti Password', tone: 'success' },
  REGISTER_USER: { label: 'User Dibuat', tone: 'neutral' },
  UPDATE_ROLE: { label: 'Ubah Role', tone: 'neutral' },
  DEACTIVATE_USER: { label: 'User Dinonaktifkan', tone: 'danger' },
  DELETE_USER: { label: 'User Dihapus', tone: 'danger' }
};

let authToken = localStorage.getItem('contenthub_token') || '';
let currentUser = null;
let currentView = 'dashboard';
let cachedLogs = [];
let selectedPhotoFile = null;

// Elements
const loginView = document.getElementById('loginView');
const appShell = document.getElementById('appShell');
const loginForm = document.getElementById('loginForm');
const loginEmail = document.getElementById('loginEmail');
const loginPassword = document.getElementById('loginPassword');
const loginAlert = document.getElementById('loginAlert');
const userDropdown = document.getElementById('userDropdown');
const userMenuTrigger = document.getElementById('userMenuTrigger');
const topbarBreadcrumb = document.getElementById('topbarBreadcrumb');
const toastContainer = document.getElementById('toastContainer');

// ==================== HELPERS ====================
function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function getInitials(name) {
  if (!name) return 'U';
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[1][0]).toUpperCase();
}

function renderAvatar(el, user, previewDataUrl = null) {
  if (!el) return;
  const imgSrc = previewDataUrl || (user && user.photoUrl);
  if (imgSrc) {
    el.innerHTML = `<img src="${escapeHtml(imgSrc)}" alt="Foto profil" />`;
  } else {
    el.textContent = getInitials(user ? user.name : 'U');
  }
}

function showToast(message, type = 'success') {
  const div = document.createElement('div');
  div.className = `toast toast-${type}`;
  div.textContent = message;
  toastContainer.appendChild(div);
  setTimeout(() => {
    div.style.opacity = '0';
    div.style.transition = 'opacity 0.2s ease';
    setTimeout(() => div.remove(), 220);
  }, 3600);
}

function showInlineAlert(el, message, type = 'error') {
  if (!message) {
    el.className = 'inline-alert hidden';
    el.textContent = '';
    return;
  }
  el.textContent = message;
  el.className = `inline-alert inline-alert-${type}`;
}

function parseSqliteDate(raw) {
  if (!raw) return new Date();
  // SQLite datetime('now') produces "YYYY-MM-DD HH:MM:SS" in UTC
  const iso = raw.includes('T') ? raw : `${raw.replace(' ', 'T')}Z`;
  const parsed = new Date(iso);
  return Number.isNaN(parsed.getTime()) ? new Date(raw) : parsed;
}

function formatDateId(raw) {
  const d = parseSqliteDate(raw);
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agt', 'Sep', 'Okt', 'Nov', 'Des'];
  const day = d.getDate();
  const month = months[d.getMonth()];
  const year = d.getFullYear();
  return `${day} ${month} ${year}`;
}

function formatRelativeTime(raw) {
  const d = parseSqliteDate(raw);
  const diffSec = Math.floor((Date.now() - d.getTime()) / 1000);
  if (diffSec < 60) return 'Baru saja';
  const diffMin = Math.floor(diffSec / 60);
  if (diffMin < 60) return `${diffMin} menit yang lalu`;
  const diffHour = Math.floor(diffMin / 60);
  if (diffHour < 24) return `${diffHour} jam yang lalu`;
  const diffDay = Math.floor(diffHour / 24);
  if (diffDay < 30) return `${diffDay} hari yang lalu`;
  const diffMonth = Math.floor(diffDay / 30);
  if (diffMonth < 12) return `${diffMonth} bulan yang lalu`;
  const diffYear = Math.floor(diffMonth / 12);
  return `${diffYear} tahun yang lalu`;
}

function getActionMeta(actionType) {
  return ACTION_LABELS[actionType] || { label: actionType || 'Aktivitas', tone: 'neutral' };
}

async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    credentials: 'include'
  });
  let data = {};
  try {
    data = await res.json();
  } catch {
    data = { success: false, message: 'Respons server tidak valid.' };
  }
  return { status: res.status, ok: res.ok, data };
}

// ==================== PASSWORD VISIBILITY TOGGLES ====================
document.querySelectorAll('[data-toggle-pw]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const input = document.getElementById(btn.dataset.togglePw);
    if (!input) return;
    input.type = input.type === 'password' ? 'text' : 'password';
  });
});

// ==================== LOGIN VIEW LOGIC ====================
document.querySelectorAll('#loginRoleSelector .role-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    const role = btn.dataset.role;
    document.querySelectorAll('#loginRoleSelector .role-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    const demo = DEMO_ACCOUNTS[role];
    if (demo) {
      loginEmail.value = demo.email;
      loginPassword.value = demo.password;
    }
    showInlineAlert(loginAlert, '');
  });
});

loginForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  showInlineAlert(loginAlert, '');
  const submitBtn = document.getElementById('btnLoginSubmit');
  submitBtn.disabled = true;
  submitBtn.textContent = 'Memproses...';

  const res = await apiFetch('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: loginEmail.value.trim(),
      password: loginPassword.value,
      rememberMe: true
    })
  });

  submitBtn.disabled = false;
  submitBtn.textContent = 'Masuk';

  if (res.ok) {
    authToken = res.data.data.accessToken;
    currentUser = res.data.data.userProfile;
    localStorage.setItem('contenthub_token', authToken);
    enterApp('dashboard');
    showToast(`Selamat datang, ${currentUser.name}!`, 'success');
  } else {
    showInlineAlert(loginAlert, res.data.message || 'Login gagal. Periksa kembali email & password.');
  }
});

// ==================== SHELL & NAVIGATION ====================
function syncUserIdentityUI() {
  if (!currentUser) return;
  const roleTitle = ROLE_TITLES[currentUser.role] || currentUser.role;

  // Sidebar footer
  renderAvatar(document.getElementById('sidebarAvatar'), currentUser);
  document.getElementById('sidebarUserName').textContent = currentUser.name;
  document.getElementById('sidebarUserRole').textContent = currentUser.role;

  // Topbar & Dropdown
  renderAvatar(document.getElementById('topbarAvatar'), currentUser);
  document.getElementById('topbarUserName').textContent = currentUser.name;
  document.getElementById('dropdownUserName').textContent = currentUser.name;
  document.getElementById('dropdownUserEmail').textContent = currentUser.email;

  // Sidebar Dev Role Switcher active state
  document.querySelectorAll('#sidebarRoleSwitcher .dev-pill').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.switchRole === currentUser.role);
  });

  // Dashboard heading
  document.getElementById('dashboardTitle').textContent = `Dasbor ${currentUser.role}`;

  // Profile View
  renderAvatar(document.getElementById('profileAvatar'), currentUser);
  document.getElementById('profileDisplayName').textContent = currentUser.name;
  document.getElementById('profileDisplayTitle').textContent = roleTitle;
  document.getElementById('profileRoleBadge').textContent = currentUser.role;
  document.getElementById('detailName').textContent = currentUser.name;
  document.getElementById('detailEmail').textContent = currentUser.email;
  document.getElementById('detailPhone').textContent = currentUser.phone || '-';
  document.getElementById('detailRoleTitle').textContent = roleTitle;
  document.getElementById('detailRoleBadge').textContent = currentUser.role;

  // Edit Profile Form
  populateEditForm();
}

function populateEditForm() {
  if (!currentUser) return;
  selectedPhotoFile = null;
  document.getElementById('editPhotoInput').value = '';
  const nameBadge = document.getElementById('selectedPhotoName');
  nameBadge.classList.add('hidden');
  nameBadge.textContent = '';

  renderAvatar(document.getElementById('editAvatarPreview'), currentUser);
  document.getElementById('editName').value = currentUser.name || '';
  document.getElementById('editEmail').value = currentUser.email || '';
  document.getElementById('editPhone').value = currentUser.phone || '';
  document.getElementById('editRole').value = ROLE_TITLES[currentUser.role] || currentUser.role;

  document.getElementById('editOldPassword').value = '';
  document.getElementById('editNewPassword').value = '';
  document.getElementById('editConfirmPassword').value = '';
  showInlineAlert(document.getElementById('editProfileAlert'), '');
}

function navigateTo(view) {
  currentView = view;
  closeDropdown();

  const sections = {
    dashboard: document.getElementById('viewDashboard'),
    profile: document.getElementById('viewProfile'),
    editProfile: document.getElementById('viewEditProfile'),
    logs: document.getElementById('viewLogs')
  };

  Object.entries(sections).forEach(([key, el]) => {
    el.classList.toggle('hidden', key !== view);
  });

  // Update sidebar active state
  document.querySelectorAll('.sidebar-nav .nav-item:not(.disabled)').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.view === view);
  });

  // Breadcrumb
  const roleLabel = currentUser ? `Dasbor ${currentUser.role}` : 'Dasbor';
  if (view === 'dashboard') {
    topbarBreadcrumb.textContent = roleLabel;
    loadDashboardSummary();
  } else if (view === 'profile') {
    topbarBreadcrumb.textContent = 'Profil Pengguna';
    refreshCurrentUser();
  } else if (view === 'editProfile') {
    topbarBreadcrumb.textContent = 'Profil Pengguna';
    populateEditForm();
  } else if (view === 'logs') {
    topbarBreadcrumb.innerHTML = `<span class="crumb-muted">${escapeHtml(roleLabel)} / </span>Log Aktivitas Global`;
    loadGlobalLogs();
  }
}

function enterApp(initialView = 'dashboard') {
  loginView.classList.add('hidden');
  appShell.classList.remove('hidden');
  syncUserIdentityUI();
  navigateTo(initialView);
}

function exitToLogin() {
  authToken = '';
  currentUser = null;
  localStorage.removeItem('contenthub_token');
  closeDropdown();
  appShell.classList.add('hidden');
  loginView.classList.remove('hidden');
}

// Sidebar Nav Clicks
document.querySelectorAll('.sidebar-nav .nav-item:not(.disabled)').forEach((btn) => {
  btn.addEventListener('click', () => {
    navigateTo(btn.dataset.view);
  });
});

document.getElementById('sidebarProfileBtn').addEventListener('click', () => navigateTo('profile'));
document.getElementById('btnNotifBell').addEventListener('click', () => navigateTo('logs'));
document.getElementById('btnViewAllLogs').addEventListener('click', () => navigateTo('logs'));
document.getElementById('btnGoEditProfile').addEventListener('click', () => navigateTo('editProfile'));
document.getElementById('btnQuickEditAvatar').addEventListener('click', () => navigateTo('editProfile'));
document.getElementById('btnCancelEdit').addEventListener('click', () => navigateTo('profile'));

// Topbar User Dropdown
function closeDropdown() {
  userDropdown.classList.add('hidden');
  userMenuTrigger.setAttribute('aria-expanded', 'false');
}

userMenuTrigger.addEventListener('click', (e) => {
  e.stopPropagation();
  const willOpen = userDropdown.classList.contains('hidden');
  userDropdown.classList.toggle('hidden', !willOpen);
  userMenuTrigger.setAttribute('aria-expanded', String(willOpen));
});

document.addEventListener('click', (e) => {
  if (!e.target.closest('.user-menu-wrap')) {
    closeDropdown();
  }
});

document.getElementById('btnDropdownProfile').addEventListener('click', () => navigateTo('profile'));

document.getElementById('btnDropdownLogout').addEventListener('click', async () => {
  await apiFetch('/auth/logout', { method: 'POST' });
  exitToLogin();
  showToast('Anda telah keluar. Sesi berhasil diinvalidasi.', 'success');
});

// Sidebar Dev Role Switcher
document.querySelectorAll('#sidebarRoleSwitcher .dev-pill').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const targetRole = btn.dataset.switchRole;
    if (!targetRole || (currentUser && currentUser.role === targetRole)) return;
    const demo = DEMO_ACCOUNTS[targetRole];
    if (!demo) return;

    const res = await apiFetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        email: demo.email,
        password: demo.password,
        rememberMe: true
      })
    });

    if (res.ok) {
      authToken = res.data.data.accessToken;
      currentUser = res.data.data.userProfile;
      localStorage.setItem('contenthub_token', authToken);
      syncUserIdentityUI();
      navigateTo(currentView);
      showToast(`Beralih ke akun ${currentUser.name} (${currentUser.role})`, 'success');
    } else {
      showToast(`Gagal beralih ke ${targetRole}: kata sandi default mungkin sudah diubah. Silakan login manual.`, 'error');
    }
  });
});

// ==================== DATA LOADERS ====================
async function refreshCurrentUser() {
  const res = await apiFetch('/users/me');
  if (res.ok) {
    currentUser = res.data.data;
    syncUserIdentityUI();
  } else if (res.status === 401) {
    exitToLogin();
  }
}

async function loadDashboardSummary() {
  const res = await apiFetch('/dashboard/summary');
  if (!res.ok) {
    if (res.status === 401) exitToLogin();
    return;
  }

  const summary = res.data.data;
  document.getElementById('statActiveUsers').textContent = summary.activeUsers ?? 0;
  document.getElementById('statInactiveUsers').textContent = summary.inactiveUsers ?? 0;
  document.getElementById('statTotalLogs').textContent = summary.totalLogs ?? 0;
  document.getElementById('statTodayLogs').textContent = summary.todayLogs ?? 0;
  document.getElementById('notifBadgeCount').textContent = summary.todayLogs ?? 0;

  const feed = document.getElementById('recentActivityList');
  const logs = summary.recentLogs || [];
  if (logs.length === 0) {
    feed.innerHTML = '<div class="empty-state">Belum ada aktivitas tercatat di database.</div>';
    return;
  }

  feed.innerHTML = logs
    .map((log) => {
      return `
        <div class="activity-row">
          <div class="activity-text">
            <strong>${escapeHtml(log.user_name)}</strong> ${escapeHtml(log.description)}
          </div>
          <div class="activity-time">${escapeHtml(formatRelativeTime(log.created_at))}</div>
        </div>
      `;
    })
    .join('');
}

async function loadGlobalLogs() {
  const res = await apiFetch('/logs/auth-events?limit=200');
  if (!res.ok) {
    if (res.status === 401) exitToLogin();
    return;
  }
  cachedLogs = res.data.data || [];
  renderLogsTable();
}

function getFilteredLogs() {
  const keyword = document.getElementById('logSearchInput').value.trim().toLowerCase();
  const actionFilter = document.getElementById('logActionFilter').value;

  return cachedLogs.filter((log) => {
    if (actionFilter !== 'ALL' && log.action_type !== actionFilter) {
      return false;
    }
    if (!keyword) return true;
    const actionLabel = getActionMeta(log.action_type).label.toLowerCase();
    const haystack = [
      log.user_name,
      log.user_email,
      log.action_type,
      actionLabel,
      log.description,
      log.ip_address
    ]
      .join(' ')
      .toLowerCase();
    return haystack.includes(keyword);
  });
}

function renderLogsTable() {
  const tbody = document.getElementById('logsTableBody');
  const rows = getFilteredLogs();

  if (rows.length === 0) {
    tbody.innerHTML = '<tr><td colspan="4" class="empty-state">Tidak ada log aktivitas yang cocok dengan pencarian.</td></tr>';
    return;
  }

  tbody.innerHTML = rows
    .map((log) => {
      const meta = getActionMeta(log.action_type);
      const pillClass =
        meta.tone === 'danger'
          ? 'action-pill action-pill-danger'
          : meta.tone === 'success'
          ? 'action-pill action-pill-success'
          : 'action-pill';

      return `
        <tr>
          <td>
            <div class="log-date-main">${escapeHtml(formatDateId(log.created_at))}</div>
            <div class="log-date-sub">${escapeHtml(formatRelativeTime(log.created_at))}</div>
          </td>
          <td>
            <div class="log-user-name">${escapeHtml(log.user_name)}</div>
          </td>
          <td>
            <span class="${pillClass}">${escapeHtml(meta.label)}</span>
          </td>
          <td>${escapeHtml(log.description)}</td>
        </tr>
      `;
    })
    .join('');
}

document.getElementById('logSearchInput').addEventListener('input', renderLogsTable);
document.getElementById('logActionFilter').addEventListener('change', renderLogsTable);
document.getElementById('btnRefreshLogs').addEventListener('click', () => {
  loadGlobalLogs();
  showToast('Log aktivitas berhasil dimuat ulang.', 'success');
});

document.getElementById('btnExportLogs').addEventListener('click', () => {
  const rows = getFilteredLogs();
  if (rows.length === 0) {
    showToast('Tidak ada data log untuk diekspor.', 'error');
    return;
  }
  const csvHeaders = ['ID', 'Waktu (UTC)', 'Pengguna', 'Email', 'Aksi', 'Detail', 'IP Address'];
  const csvRows = rows.map((r) => [
    r.id,
    r.created_at,
    r.user_name,
    r.user_email,
    getActionMeta(r.action_type).label,
    r.description,
    r.ip_address
  ]);

  const csvContent = [csvHeaders, ...csvRows]
    .map((cols) => cols.map((c) => `"${String(c ?? '').replace(/"/g, '""')}"`).join(','))
    .join('\r\n');

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `log_aktivitas_contenthub_${Date.now()}.csv`;
  a.click();
  URL.revokeObjectURL(url);
  showToast('File CSV log aktivitas berhasil diunduh.', 'success');
});

// ==================== EDIT PROFILE & CHANGE PASSWORD ====================
document.getElementById('btnPickPhoto').addEventListener('click', () => {
  document.getElementById('editPhotoInput').click();
});

document.getElementById('editPhotoInput').addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (!file) return;
  selectedPhotoFile = file;

  const nameBadge = document.getElementById('selectedPhotoName');
  nameBadge.textContent = file.name;
  nameBadge.classList.remove('hidden');

  const reader = new FileReader();
  reader.onload = () => {
    renderAvatar(document.getElementById('editAvatarPreview'), currentUser, reader.result);
  };
  reader.readAsDataURL(file);
});

document.getElementById('editProfileForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const alertEl = document.getElementById('editProfileAlert');
  showInlineAlert(alertEl, '');

  const newName = document.getElementById('editName').value.trim();
  const newPhone = document.getElementById('editPhone').value.trim();
  const oldPassword = document.getElementById('editOldPassword').value;
  const newPassword = document.getElementById('editNewPassword').value;
  const confirmPassword = document.getElementById('editConfirmPassword').value;

  const profileChanged =
    newName !== (currentUser.name || '') ||
    newPhone !== (currentUser.phone || '') ||
    Boolean(selectedPhotoFile);

  const wantsPasswordChange = Boolean(oldPassword || newPassword || confirmPassword);

  if (!newName) {
    showInlineAlert(alertEl, 'Nama lengkap wajib diisi.');
    return;
  }

  if (wantsPasswordChange) {
    if (!oldPassword || !newPassword || !confirmPassword) {
      showInlineAlert(alertEl, 'Untuk mengganti password, isi Password Lama, Password Baru, dan Konfirmasi Password.');
      return;
    }
    if (newPassword.length < 8) {
      showInlineAlert(alertEl, 'Password baru minimal harus 8 karakter.');
      return;
    }
    if (newPassword !== confirmPassword) {
      showInlineAlert(alertEl, 'Konfirmasi password baru tidak cocok.');
      return;
    }
  }

  if (!profileChanged && !wantsPasswordChange) {
    showToast('Tidak ada perubahan yang perlu disimpan.', 'success');
    navigateTo('profile');
    return;
  }

  const saveBtn = document.getElementById('btnSaveProfile');
  saveBtn.disabled = true;
  saveBtn.textContent = 'Menyimpan...';

  const messages = [];

  try {
    // 1. Update profile (FR-AUT-03)
    if (profileChanged) {
      const formData = new FormData();
      formData.append('name', newName);
      formData.append('phone', newPhone);
      if (selectedPhotoFile) {
        formData.append('photoFile', selectedPhotoFile);
      }
      const profRes = await apiFetch('/users/me', {
        method: 'PUT',
        body: formData
      });
      if (!profRes.ok) {
        showInlineAlert(alertEl, profRes.data.message || 'Gagal memperbarui profil.');
        return;
      }
      currentUser = profRes.data.data;
      messages.push('Profil berhasil diperbarui');
    }

    // 2. Change password (FR-AUT-04)
    if (wantsPasswordChange) {
      const pwRes = await apiFetch('/users/me/password', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          oldPassword,
          newPassword,
          confirmPassword
        })
      });
      if (!pwRes.ok) {
        showInlineAlert(alertEl, pwRes.data.message || 'Gagal mengubah kata sandi.');
        // Sync any profile change that already succeeded
        syncUserIdentityUI();
        return;
      }
      messages.push('Kata sandi berhasil diperbarui');
    }

    syncUserIdentityUI();
    showToast(`${messages.join(' & ')}.`, 'success');
    navigateTo('profile');
  } finally {
    saveBtn.disabled = false;
    saveBtn.textContent = 'Simpan Perubahan';
  }
});

// ==================== BOOTSTRAP ====================
(async function bootstrap() {
  if (!authToken) {
    exitToLogin();
    return;
  }
  const res = await apiFetch('/users/me');
  if (res.ok) {
    currentUser = res.data.data;
    enterApp('dashboard');
  } else {
    exitToLogin();
  }
})();
