import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "uas_diagrams")
os.makedirs(OUT_DIR, exist_ok=True)


def draw_box(ax, x, y, w, h, title, subtitle="", fc="#FFFFFF", ec="#0F2942", lw=1.6, title_color="#0F2942", sub_color="#475569", title_size=9.5, sub_size=7.8, badge=None, badge_fc="#0D9488"):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if badge:
        bw = min(w - 0.16, max(1.2, len(badge) * 0.082 + 0.22))
        b = patches.FancyBboxPatch(
            (x + (w - bw) / 2, y + h - 0.22), bw, 0.26,
            boxstyle="round,pad=0.01,rounding_size=0.08",
            facecolor=badge_fc, edgecolor="none", zorder=4
        )
        ax.add_patch(b)
        ax.text(x + w / 2, y + h - 0.09, badge, ha="center", va="center", fontsize=6.6, fontweight="bold", color="#FFFFFF", zorder=5)
    if subtitle:
        ty = y + h * 0.62 if not badge else y + h * 0.56
        sy = y + h * 0.30 if not badge else y + h * 0.26
        ax.text(x + w / 2, ty, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color, zorder=5)
        ax.text(x + w / 2, sy, subtitle, ha="center", va="center", fontsize=sub_size, color=sub_color, zorder=5)
    else:
        ty = y + h / 2 if not badge else y + h * 0.44
        ax.text(x + w / 2, ty, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color, zorder=5)


def draw_diamond(ax, cx, cy, w, h, text, fc="#FFFBEB", ec="#D97706", text_size=8.0):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    poly = patches.Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=text_size, fontweight="bold", color="#78350F", zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, label="", lx=None, ly=None, color="#334155", rad=0.0):
    style = f"arc3,rad={rad}" if rad != 0 else "arc3,rad=0"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4, shrinkA=2, shrinkB=2, connectionstyle=style),
        zorder=2
    )
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2
        ax.text(tx, ty, label, ha="center", va="center", fontsize=7.4, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.15", fc="#FFFFFF", ec="none", alpha=0.88), zorder=6)


def make_2c_diagram():
    fig, ax = plt.subplots(figsize=(11, 6.8), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(5.5, 6.45, "Arsitektur Implementasi Layanan SOA pada Node.js, Basis Data & Komponen Pendukung",
            ha="center", va="center", fontsize=12.4, fontweight="bold", color="#0F2942")
    ax.text(5.5, 6.12, "Modul 5: Otentifikasi & Manajemen Akun (ContentHub — Fokus Edit Profil, Ganti Password & Log Aktivitas)",
            ha="center", va="center", fontsize=9.0, color="#475569")

    # Outer Node.js Runtime container
    node_bg = patches.FancyBboxPatch((2.6, 0.5), 5.6, 5.25, boxstyle="round,pad=0.05,rounding_size=0.18",
                                     facecolor="#F8FAFC", edgecolor="#0F2942", linewidth=1.8, linestyle="-", zorder=1)
    ax.add_patch(node_bg)
    ax.text(5.4, 5.52, "Node.js v26 + Express.js Server Runtime (:3000)", ha="center", va="center",
            fontsize=10, fontweight="bold", color="#0F2942")

    # Client Side (Left)
    draw_box(ax, 0.25, 3.55, 1.95, 1.55, "Client-Side Web App", "Content Hub UI\n(Dasbor, Profil, Edit Profil,\nLog Aktivitas Global)", fc="#EFF6FF", ec="#1D4ED8", sub_size=7.4)
    draw_box(ax, 0.25, 1.35, 1.95, 1.4, "API Testing Client", "Postman Collection\nJSON / Form-Data &\nBearer Token Header", fc="#F0FDFA", ec="#0D9488", sub_size=7.4)

    # Express Router & Middleware
    draw_box(ax, 2.9, 4.45, 5.0, 0.78, "Express Router (/api/v1/*) & AuthMiddleware",
             "CORS, JSON Parser, Cookie-Parser, Multer, JWT Verification & RBAC Guard", fc="#E0F2FE", ec="#0284C7")

    # Task Layer
    draw_box(ax, 2.9, 3.35, 2.35, 0.78, "AuthSessionTaskService", "Orkestrasi Login & Logout", fc="#FFFFFF", ec="#0F2942")
    draw_box(ax, 5.55, 3.35, 2.35, 0.78, "AccountLifecycleTaskService", "Orkestrasi Edit Profil (FR-AUT-03)\n& Ganti Password (FR-AUT-04)", fc="#FFFFFF", ec="#0F2942", sub_size=7.2)

    # Micro Layer
    draw_box(ax, 2.9, 2.25, 5.0, 0.78, "Micro Service Layer (Business Rules)",
             "CredentialSecurityService (bcryptjs)  |  RBACGuardValidationService\nProfileMediaValidationService (JPG/PNG <= 5 MB)", fc="#FEF3C7", ec="#D97706", sub_size=7.4)

    # Entity Layer
    draw_box(ax, 2.9, 1.15, 5.0, 0.78, "Entity Service Layer (Data Access)",
             "UserService  |  SessionService (JWT)  |  TaskReferenceService", fc="#ECFDF5", ec="#059669")

    # Utility Services inside Node
    draw_box(ax, 2.9, 0.62, 5.0, 0.36, "Utility Services: EmailService (SMTP)  |  ActivityLogService  |  FileStorageService",
             "", fc="#F1F5F9", ec="#64748B", title_size=7.2)

    # External / Data Components (Right)
    draw_box(ax, 8.65, 3.5, 2.1, 1.6, "Database SQLite\n(node:sqlite)", "content_hub.db\nTabel: users, sessions,\ncontent_tasks, activity_logs", fc="#ECFDF5", ec="#047857", sub_size=7.3)
    draw_box(ax, 8.65, 1.95, 2.1, 1.1, "Persistent Storage", "uploads/profile-photos/\n(JPG/PNG <= 5 MB)", fc="#F5F3FF", ec="#6D28D9")
    draw_box(ax, 8.65, 0.6, 2.1, 1.0, "SMTP Mail Server", "Notifikasi Kredensial\n& Perubahan Sandi", fc="#FFF1F2", ec="#BE123C")

    # Arrows
    draw_arrow(ax, 2.22, 4.35, 2.88, 4.82, "HTTP/JSON")
    draw_arrow(ax, 2.22, 2.1, 2.88, 4.65, "Bearer JWT", lx=2.35, ly=3.15)
    draw_arrow(ax, 4.1, 4.43, 4.1, 4.15)
    draw_arrow(ax, 6.7, 4.43, 6.7, 4.15)
    draw_arrow(ax, 4.1, 3.33, 4.1, 3.05)
    draw_arrow(ax, 6.7, 3.33, 6.7, 3.05)
    draw_arrow(ax, 5.4, 2.23, 5.4, 1.95)
    draw_arrow(ax, 5.4, 1.13, 5.4, 0.99)

    draw_arrow(ax, 7.92, 1.55, 8.63, 4.1, "SQL Query", lx=8.28, ly=2.95)
    draw_arrow(ax, 7.92, 0.80, 8.63, 2.45, "Save File", lx=8.32, ly=1.68)
    draw_arrow(ax, 7.92, 0.72, 8.63, 1.05, "SMTP")

    out_path = os.path.join(OUT_DIR, "fig_2c_nodejs_component_architecture.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def make_2e_orchestration():
    fig, ax = plt.subplots(figsize=(10.6, 9.4), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 9.4)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(5.3, 9.08, "Flowchart Orkestrasi Layanan AccountLifecycleTaskService (FR-AUT-03 & FR-AUT-04)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#0F2942")
    ax.text(5.3, 8.76, "Kotak berwarna dengan lencana (badge) menyoroti Underlying Services pada Micro, Entity, dan Utility Layer",
            ha="center", va="center", fontsize=8.4, color="#0D9488", fontweight="bold")

    # Legend
    draw_box(ax, 0.4, 8.16, 2.15, 0.36, "Utility Service Layer", fc="#E0F2FE", ec="#0284C7", title_size=8.0)
    draw_box(ax, 2.85, 8.16, 2.2, 0.36, "Micro Service Layer", fc="#FEF3C7", ec="#D97706", title_size=8.0)
    draw_box(ax, 5.35, 8.16, 2.2, 0.36, "Entity Service Layer", fc="#DCFCE7", ec="#15803D", title_size=8.0)
    draw_box(ax, 7.85, 8.16, 2.35, 0.36, "Task / Keputusan", fc="#F1F5F9", ec="#0F2942", title_size=8.0)

    # Start
    draw_box(ax, 3.65, 7.42, 3.3, 0.50, "Mulai: Request Masuk ke Task Layer\n(PUT /users/me atau PUT /users/me/password)", fc="#0F2942", ec="#0F2942", title_color="#FFFFFF", title_size=8.0)

    # Step 1: AuthMiddleware
    draw_box(ax, 3.3, 6.32, 4.0, 0.74, "Verifikasi JWT Token & Sesi Aktif Pengguna",
             "Cek Bearer/Cookie, validitas SessionService & isActive == true",
             fc="#E0F2FE", ec="#0284C7", badge="UTILITY: AuthMiddleware", badge_fc="#0284C7")
    draw_diamond(ax, 5.3, 5.56, 2.6, 0.70, "Token & Sesi\nValid?")
    draw_box(ax, 7.7, 5.26, 2.5, 0.60, "Kembalikan Error\nHTTP 401 / 403", fc="#FEE2E2", ec="#DC2626", title_color="#991B1B", title_size=8.2)

    # Branch left (FR-AUT-03) vs right (FR-AUT-04)
    draw_diamond(ax, 5.3, 4.54, 2.85, 0.68, "Jenis Operasi\nOrkestrasi?")

    # LEFT BRANCH: Edit Profil (FR-AUT-03)
    draw_box(ax, 0.35, 3.32, 4.3, 0.80, "Validasi Nama & Foto Profil (JPG/PNG <= 5 MB)",
             "ProfileMediaValidationService.validatePhoto() -> 400 / 413",
             fc="#FEF3C7", ec="#D97706", badge="MICRO: ProfileMediaValidation", badge_fc="#D97706", sub_size=7.4)
    draw_box(ax, 0.35, 2.20, 4.3, 0.80, "Cek Tugas Konten Aktif (In Progress / Review)",
             "RBACGuard -> TaskReferenceService.getActiveTasksByUser() -> 409",
             fc="#FEF3C7", ec="#D97706", badge="MICRO: RBACGuard + ENTITY: TaskRef", badge_fc="#D97706", sub_size=7.3)
    draw_box(ax, 0.35, 1.08, 4.3, 0.80, "Simpan Foto, Update Profil & Catat Audit Log",
             "FileStorage + UserService.updateProfile() + ActivityLogService",
             fc="#DCFCE7", ec="#15803D", badge="ENTITY: UserService + UTILITY", badge_fc="#15803D", sub_size=7.3)

    # RIGHT BRANCH: Ganti Password (FR-AUT-04)
    draw_box(ax, 5.95, 3.32, 4.3, 0.80, "Validasi Sandi Baru (>= 8) & Cek Sandi Lama",
             "CredentialSecurityService.verifyPassword() -> 400 / 401",
             fc="#FEF3C7", ec="#D97706", badge="MICRO: CredentialSecurityService", badge_fc="#D97706", sub_size=7.4)
    draw_box(ax, 5.95, 2.20, 4.3, 0.80, "Cek Tugas Berstatus Review & Hash Sandi Baru",
             "RBACGuard + TaskReferenceService('Review') -> hashPassword()",
             fc="#FEF3C7", ec="#D97706", badge="MICRO + ENTITY: TaskReference", badge_fc="#D97706", sub_size=7.3)
    draw_box(ax, 5.95, 1.08, 4.3, 0.80, "Simpan Hash, Kirim Email & Catat Audit Log",
             "UserService.updatePassword() + EmailService + ActivityLog",
             fc="#E0F2FE", ec="#0284C7", badge="ENTITY + UTILITY: Email & Log", badge_fc="#0284C7", sub_size=7.3)

    # End
    draw_box(ax, 3.45, 0.16, 3.7, 0.56, "Selesai: Kirim Respons JSON Sukses\n(HTTP 200 OK + Catatan Activity Logs)", fc="#0F2942", ec="#0F2942", title_color="#FFFFFF", title_size=8.2)

    # Arrows
    draw_arrow(ax, 5.3, 7.40, 5.3, 7.08)
    draw_arrow(ax, 5.3, 6.30, 5.3, 5.92)
    draw_arrow(ax, 6.62, 5.56, 7.68, 5.56, "Tidak")
    draw_arrow(ax, 5.3, 5.20, 5.3, 4.90, "Ya")
    draw_arrow(ax, 3.86, 4.54, 2.5, 4.14, "Edit Profil (FR-AUT-03)", lx=2.65, ly=4.52)
    draw_arrow(ax, 6.74, 4.54, 8.1, 4.14, "Ganti Sandi (FR-AUT-04)", lx=8.0, ly=4.52)
    draw_arrow(ax, 2.5, 3.30, 2.5, 3.02)
    draw_arrow(ax, 2.5, 2.18, 2.5, 1.90)
    draw_arrow(ax, 8.1, 3.30, 8.1, 3.02)
    draw_arrow(ax, 8.1, 2.18, 8.1, 1.90)
    draw_arrow(ax, 2.5, 1.06, 4.15, 0.74)
    draw_arrow(ax, 8.1, 1.06, 6.45, 0.74)

    out_path = os.path.join(OUT_DIR, "fig_2e_orchestration_flowchart.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def make_3a_flowchart():
    fig, ax = plt.subplots(figsize=(9.8, 9.0), dpi=300)
    ax.set_xlim(0, 9.8)
    ax.set_ylim(0, 9.0)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(4.9, 8.68, "Flowchart Layanan: Edit Profil (FR-AUT-03) & Ganti Password (FR-AUT-04)",
            ha="center", va="center", fontsize=11.6, fontweight="bold", color="#0F2942")
    ax.text(4.9, 8.38, "PUT /api/v1/users/me & PUT /api/v1/users/me/password — AccountLifecycleTaskService",
            ha="center", va="center", fontsize=8.6, color="#475569")

    draw_box(ax, 2.75, 7.62, 4.3, 0.50, "Mulai: PUT /api/v1/users/me atau /users/me/password\n(Header: Bearer JWT | Body: Profil / Foto / Sandi)", fc="#0F2942", ec="#0F2942", title_color="#FFFFFF", title_size=8.0)

    draw_diamond(ax, 4.9, 6.80, 3.1, 0.74, "AuthMiddleware:\nJWT Valid & Sesi Aktif?")
    draw_box(ax, 7.2, 6.50, 2.3, 0.60, "HTTP 401 / 403\nSesi Tidak Valid", fc="#FEE2E2", ec="#DC2626", title_color="#991B1B", title_size=8.0)

    draw_diamond(ax, 4.9, 5.64, 3.3, 0.78, "Input Valid?\n(Nama/Foto <=5MB atau\nSandi Lama & Baru >=8)")
    draw_box(ax, 7.2, 5.34, 2.3, 0.60, "HTTP 400 / 401 / 413\nValidasi Ditolak", fc="#FEE2E2", ec="#DC2626", title_color="#991B1B", title_size=8.0)

    draw_diamond(ax, 4.9, 4.40, 3.3, 0.78, "RBACGuard + TaskRef:\nAda Tugas Aktif\n(In Progress / Review)?")
    draw_box(ax, 7.2, 4.10, 2.3, 0.60, "HTTP 409 Conflict\nMutasi Diblokir Tugas", fc="#FEE2E2", ec="#DC2626", title_color="#991B1B", title_size=8.0)

    draw_box(ax, 2.55, 3.08, 4.7, 0.72, "Simpan Perubahan ke SQLite & FileStorage",
             "UserService.updateProfile() / updatePassword() + FileStorageService",
             fc="#DCFCE7", ec="#15803D", badge="ENTITY + FILE STORAGE", badge_fc="#15803D", sub_size=7.5)

    draw_box(ax, 2.55, 1.98, 4.7, 0.72, "Kirim Notifikasi Email & Catat Audit Log Global",
             "EmailService (jika ubah sandi) + ActivityLogService.recordAuthEvent()",
             fc="#E0F2FE", ec="#0284C7", badge="UTILITY SERVICES", badge_fc="#0284C7", sub_size=7.5)

    draw_box(ax, 2.75, 0.75, 4.3, 0.66, "Selesai: Kembalikan HTTP 200 OK\n{ success: true, message, data }",
             fc="#ECFDF5", ec="#059669", title_color="#065F46", title_size=8.2)

    draw_arrow(ax, 4.9, 7.60, 4.9, 7.18)
    draw_arrow(ax, 6.46, 6.80, 7.18, 6.80, "Tidak")
    draw_arrow(ax, 4.9, 6.42, 4.9, 6.04, "Ya")
    draw_arrow(ax, 6.56, 5.64, 7.18, 5.64, "Tidak")
    draw_arrow(ax, 4.9, 5.24, 4.9, 4.80, "Ya")
    draw_arrow(ax, 6.56, 4.40, 7.18, 4.40, "Ya")
    draw_arrow(ax, 4.9, 4.00, 4.9, 3.82, "Tidak", ly=3.92)
    draw_arrow(ax, 4.9, 3.06, 4.9, 2.72)
    draw_arrow(ax, 4.9, 1.96, 4.9, 1.43)

    out_path = os.path.join(OUT_DIR, "fig_3a_profile_password_flowchart.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    print(make_2c_diagram())
    print(make_2e_orchestration())
    print(make_3a_flowchart())
