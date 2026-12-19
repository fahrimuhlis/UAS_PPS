import os
import docx
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NAVY = RGBColor(15, 41, 66)
TEAL = RGBColor(13, 148, 136)
DARK_TEXT = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)


def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('shd'):
            tcPr.remove(child)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_cell_margins(cell, top=95, bottom=95, left=135, right=135):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_page_number_fields(run_page, run_total):
    run_page._r.append(parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w')))
    run_total._r.append(parse_xml(r'<w:fldSimple %s w:instr="NUMPAGES"/>' % nsdecls('w')))


def add_p(doc, text="", bold=False, italic=False, size=10.2, color=DARK_TEXT, space_before=0, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    if text:
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return p


def add_bullet(doc, lead, body, size=9.8):
    p = doc.add_paragraph(style='List Bullet')
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    if lead:
        r1 = p.add_run(lead)
        r1.font.name = "Arial"
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
    r2 = p.add_run(body)
    r2.font.name = "Arial"
    r2.font.size = Pt(size)
    r2.font.color.rgb = DARK_TEXT
    return p


def add_question_box(doc, label, question_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="0D9488", sz="6")
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, "F0FDFA")
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.2
    r1 = p.add_run(f"{label} ")
    r1.font.name = "Arial"
    r1.font.size = Pt(10.2)
    r1.font.bold = True
    r1.font.color.rgb = NAVY
    r2 = p.add_run(question_text)
    r2.font.name = "Arial"
    r2.font.size = Pt(9.8)
    r2.font.bold = True
    r2.font.italic = True
    r2.font.color.rgb = RGBColor(15, 118, 110)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def add_section_heading(doc, text):
    p = doc.add_paragraph(style='Heading 1')
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="0D9488"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)
    return p


def add_sub_heading(doc, text):
    p = doc.add_paragraph(style='Heading 2')
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p


def add_code_block(doc, code_str, caption=""):
    if caption:
        add_p(doc, caption, bold=True, size=9.2, color=NAVY, space_before=4, space_after=2)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="334155", sz="4")
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, "0F172A")
    set_cell_margins(cell, top=95, bottom=95, left=135, right=135)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.12
    r = p.add_run(code_str.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.0)
    r.font.color.rgb = RGBColor(226, 232, 240)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc, headers, rows, col_widths_cm=None, font_size=8.6):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")

    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_bg(cell, "0F2942")
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Arial"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[j])

    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        r_trPr = row._tr.get_or_add_trPr()
        r_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Arial"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_TEXT
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[j])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_figure(doc, img_path, width_inches, caption):
    if not os.path.exists(img_path):
        add_p(doc, f"[Gambar tidak ditemukan: {img_path}]", italic=True, color=MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(img_path, width=Inches(width_inches))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(8)
    cr = cp.add_run(caption)
    cr.font.name = "Arial"
    cr.font.size = Pt(8.8)
    cr.font.italic = True
    cr.font.color.rgb = MUTED


def add_placeholder_box(doc, title, instructions):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="D97706", sz="8")
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, "FFFBEB")
    set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(f"[ {title} ]\n")
    r1.font.name = "Arial"
    r1.font.size = Pt(10.0)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(180, 83, 9)
    r2 = p.add_run(instructions)
    r2.font.name = "Arial"
    r2.font.size = Pt(9.0)
    r2.font.color.rgb = DARK_TEXT
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)


def resolve_asset(*candidates):
    for c in candidates:
        if os.path.exists(c):
            return c
    return candidates[0]


def build_report():
    doc = docx.Document()

    # Page Setup A4
    for s in doc.sections:
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.0)
        s.bottom_margin = Cm(2.0)
        s.left_margin = Cm(2.0)
        s.right_margin = Cm(2.0)
        s.different_first_page_header_footer = True

        hp = s.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hp.paragraph_format.tab_stops.add_tab_stop(Cm(17.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT)
        r1 = hp.add_run("TUGAS UAS [INDIVIDU] — PENGEMBANGAN DAN PENERAPAN SISTEM\t")
        r1.font.name = "Arial"
        r1.font.size = Pt(8)
        r1.font.bold = True
        r1.font.color.rgb = NAVY
        r2 = hp.add_run("Fahri Muhlis Abdillah | NRP: 6026261001")
        r2.font.name = "Arial"
        r2.font.size = Pt(8)
        r2.font.color.rgb = MUTED
        hp._p.get_or_add_pPr().append(
            parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr>')
        )

        fp = s.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.paragraph_format.tab_stops.add_tab_stop(Cm(17.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT)
        fr1 = fp.add_run("Modul 5: Otentifikasi & Manajemen Akun (FR-AUT-03 & FR-AUT-04)\tHalaman ")
        fr1.font.name = "Arial"
        fr1.font.size = Pt(8)
        fr1.font.color.rgb = MUTED
        r_pg = fp.add_run()
        r_pg.font.name = "Arial"
        r_pg.font.size = Pt(8)
        r_pg.font.color.rgb = MUTED
        fr2 = fp.add_run(" dari ")
        fr2.font.name = "Arial"
        fr2.font.size = Pt(8)
        fr2.font.color.rgb = MUTED
        r_tot = fp.add_run()
        r_tot.font.name = "Arial"
        r_tot.font.size = Pt(8)
        r_tot.font.color.rgb = MUTED
        add_page_number_fields(r_pg, r_tot)

    # ==================== COVER PAGE ====================
    logo_path = resolve_asset(
        os.path.join(BASE_DIR, "uas_diagrams", "its_logo.png"),
        r"e:\Anti\its_logo.png"
    )
    if os.path.exists(logo_path):
        lp = doc.add_paragraph()
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.paragraph_format.space_before = Pt(18)
        lp.paragraph_format.space_after = Pt(14)
        lp.add_run().add_picture(logo_path, width=Inches(1.35))

    add_p(doc, "TUGAS AKHIR SEMESTER (INDIVIDU)", bold=True, size=18, color=NAVY, space_before=6, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_p(doc, "PENGEMBANGAN DAN PENERAPAN SISTEM", bold=True, size=13.5, color=TEAL, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_p(
        doc,
        "PERANCANGAN ARSITEKTUR SOA & IMPLEMENTASI LAYANAN NODE.JS\nMODUL 5: OTENTIFIKASI & MANAJEMEN AKUN\n(Fokus Implementasi: Edit Profil FR-AUT-03, Ganti Password FR-AUT-04 & Log Aktivitas Global)",
        bold=True,
        size=11.0,
        color=DARK_TEXT,
        space_after=6,
        align=WD_ALIGN_PARAGRAPH.CENTER
    )
    add_p(doc, "Studi Kasus: SRS Sistem Manajemen Konten Pemasaran (Content Hub) v1.6", italic=True, size=10.2, color=MUTED, space_after=32, align=WD_ALIGN_PARAGRAPH.CENTER)

    id_tbl = doc.add_table(rows=5, cols=2)
    id_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(id_tbl, color="0F2942", sz="6")
    id_rows = [
        ("Nama Mahasiswa", "Fahri Muhlis Abdillah"),
        ("NRP", "6026261001"),
        ("Modul Tanggung Jawab", "Modul 5: Otentifikasi & Manajemen Akun (FR-AUT-01 s.d. FR-AUT-08)"),
        ("Fokus Implementasi UAS", "Edit Profil (FR-AUT-03), Ganti Password (FR-AUT-04) & Log Aktivitas Global"),
        ("Mata Kuliah", "Pengembangan dan Penerapan Sistem (System Development & Implementation)")
    ]
    for i, (k, v) in enumerate(id_rows):
        c0, c1 = id_tbl.rows[i].cells[0], id_tbl.rows[i].cells[1]
        c0.width, c1.width = Cm(5.5), Cm(11.0)
        set_cell_bg(c0, "F1F5F9")
        set_cell_bg(c1, "FFFFFF")
        set_cell_margins(c0, 85, 85, 115, 115)
        set_cell_margins(c1, 85, 85, 115, 115)
        r0 = c0.paragraphs[0].add_run(k)
        r0.font.name, r0.font.size, r0.font.bold, r0.font.color.rgb = "Arial", Pt(9.8), True, NAVY
        r1 = c1.paragraphs[0].add_run(v)
        r1.font.name, r1.font.size, r1.font.color.rgb = "Arial", Pt(9.8), DARK_TEXT

    add_p(
        doc,
        "PROGRAM PASCASARJANA DEPARTEMEN SISTEM INFORMASI\nFAKULTAS TEKNOLOGI ELEKTRO DAN INFORMATIKA CERDAS (FTEIC)\nINSTITUT TEKNOLOGI SEPULUH NOPEMBER (ITS)\nSURABAYA — 2026",
        bold=True,
        size=10,
        color=NAVY,
        space_before=52,
        space_after=0,
        align=WD_ALIGN_PARAGRAPH.CENTER
    )

    doc.add_page_break()

    # ==================== TABLE OF CONTENTS ====================
    add_section_heading(doc, "TABLE OF CONTENTS (DAFTAR ISI)")
    add_p(doc, "Catatan: Daftar isi berikut mengikuti struktur seluruh poin soal wajib UAS.", italic=True, size=9.0, color=MUTED, space_after=8)
    toc_rows = [
        ("1.", "Project Overview and Individual Responsibility"),
        ("1.a.", "Division of Tasks and Individual Responsibility (Pembagian 5 Anggota & 7 Modul)"),
        ("1.b.", "Project Background, Problems, and Objectives"),
        ("1.c.", "Mapping from Requirements to Use Cases (FR-AUT-01 s.d. FR-AUT-08)"),
        ("2.", "Service-Oriented Architecture (SOA) Design and Implementation"),
        ("2.a.", "Final SOA Architecture 4-Layer, Layer Functions & Evaluation (Gambar 2.1)"),
        ("2.b.", "Services Contract Table (15 REST Endpoints) & Parameter Acquisition"),
        ("2.c.", "Service Implementation Architecture: Node.js, SQLite & Components (Gambar 2.2)"),
        ("2.d.", "Managing Input Parameters, HTTP Status Codes, JSON Payloads & Client Communication"),
        ("2.e.", "Orchestration Flowchart with Highlighted Underlying Services (Gambar 2.3)"),
        ("3.", "Video Tutorial Explanation (Server-Side and Client-Side)"),
        ("3.a.(i)", "Service Overview: Edit Profil (FR-AUT-03) & Ganti Password (FR-AUT-04) (Gambar 3.1)"),
        ("3.a.(ii)", "Node.js Implementation (Route Handler & AccountLifecycleTaskService)"),
        ("3.a.(iii)", "Server-Side Test Scenarios (SUCCESS & FAILED — Tabel 3.1)"),
        ("3.a.(iv)", "Testing Proof with Postman (Koleksi Postman & Panduan Screenshot)"),
        ("3.b.(i)", "Client-Side Demo Scenarios (Content Hub Web App: SUCCESS & FAILED)"),
        ("3.b.(ii)", "Client-Side Application Coding (Fetch API Edit Profil, Ganti Password & Log)"),
        ("3.b.(iii)", "Verification of Expected Demo Results"),
        ("4.", "Attachment (YouTube, GitHub, Postman Collection & Lampiran Tugas 9–10)"),
    ]
    add_styled_table(doc, ["No.", "Bagian Laporan"], toc_rows, col_widths_cm=[2.0, 15.0], font_size=9.0)

    doc.add_page_break()

    # ==================== QUESTION 1 ====================
    add_section_heading(doc, "1. Project Overview and Individual Responsibility")
    add_question_box(doc, "1.", "Give an overview (aka BRIEF) regarding the project as a whole and the part of the project that is part of your responsibility (use case or use case description).")

    # 1.a
    add_sub_heading(doc, "1.a. Division of Tasks and Individual Responsibility")
    add_question_box(doc, "1.a.", "Show the division of tasks/work of each group member. Explain the part you are working on.")
    add_p(doc, "Proyek Sistem Manajemen Konten Pemasaran (Content Hub) berdasarkan SRS Versi 1.6 dikerjakan oleh lima anggota kelompok yang membagi lingkup pekerjaan ke dalam tujuh modul fungsional. Pembagian modul dan cakupan Functional Requirements (FR) setiap anggota kelompok dirangkum pada Tabel 1.1.")

    group_rows = [
        ("1", "Muhammad Naufal Fawwaz Ramadhan", "6026261022", "Modul 1: Manajemen Kampanye", "FR-CAM-01 s.d. FR-CAM-07 (7 FR)"),
        ("2", "Rizka Ferdiansyah", "6026261012", "Modul 2: Manajemen Tugas Konten", "FR-TSK-01 s.d. FR-TSK-11 (11 FR)"),
        ("3", "Safaru Khoiron Jamil", "6026261009", "Modul 3: Manajemen Penjadwalan Konten dan Modul 4: Penulisan Caption Konten", "FR-SCH-01 s.d. FR-SCH-06, FR-CAP-01 s.d. FR-CAP-05 (11 FR)"),
        ("4", "Fahri Muhlis Abdillah", "6026261001", "Modul 5: Otentifikasi dan Manajemen Akun", "FR-AUT-01 s.d. FR-AUT-08 (8 FR)"),
        ("5", "Rayhan Rafi Arviandy", "6026261011", "Modul 6: Log Publikasi dan Aktivitas serta Modul 7: Dashboard, Notifikasi, dan Admin Panel", "FR-LOG-01 s.d. FR-LOG-05, FR-DSH-01 s.d. FR-DSH-06 (11 FR)"),
    ]
    add_styled_table(doc, ["No.", "Nama Anggota", "NRP", "Modul Tanggung Jawab", "Cakupan FR"], group_rows, col_widths_cm=[0.9, 4.1, 2.3, 5.2, 4.5], font_size=8.4)

    add_p(doc, "Bagian yang menjadi tanggung jawab saya adalah Modul 5: Otentifikasi dan Manajemen Akun (FR-AUT-01 s.d. FR-AUT-08). Modul ini berfungsi sebagai gerbang keamanan (security gate) dan tata kelola identitas untuk tiga peran berbasis Role-Based Access Control (RBAC): Admin (pengelolaan akun, data master, dan log audit global), Manager (perencanaan kampanye, penugasan, dan reviu), serta Creator (eksekusi tugas konten dan penulisan caption).")
    add_p(doc, "Pada implementasi Tugas UAS ini, pengerjaan server-side, pengujian Postman, serta aplikasi web client-side Content Hub difokuskan pada layanan autentikasi sesi (Login/Logout) dan dua kasus utama manajemen akun mandiri, yaitu UC-AUT-03: Edit Profil (FR-AUT-03) dan UC-AUT-04: Ganti Password (FR-AUT-04), yang terhubung langsung dengan pembacaan Log Aktivitas Global dari basis data SQLite (activity_logs). Menu Manajemen Pengguna dan Data Master pada sidebar antarmuka sengaja dinonaktifkan agar demonstrasi tetap berfokus pada studi kasus yang menjadi tanggung jawab.")

    # 1.b
    add_sub_heading(doc, "1.b. Project Background, Problems, and Objectives")
    add_question_box(doc, "1.b.", "Explain the background of this project, the problems that need to be resolved, objectives, etc. The results of previous work or assignments can be attached at the end of this report.")
    add_p(doc, "Latar Belakang Proyek: Tim pemasaran internal memproduksi berbagai konten secara paralel untuk kanal seperti Instagram, TikTok, LinkedIn, dan email marketing. Ketika alur kerja masih tersebar di spreadsheet dan grup percakapan, koordinasi antara Manager dan Creator melambat, jejak revisi sulit dilacak, serta keamanan akses akun staf tidak terkendali secara terpusat.")
    add_p(doc, "Permasalahan Utama yang Diselesaikan (Khususnya pada Modul 5):")
    add_bullet(doc, "Keamanan Autentikasi & Sesi Pengguna: ", "Dibutuhkan autentikasi berbasis token JWT dan cookie HttpOnly dengan pengecekan status aktif akun (is_active) serta pencabutan sesi (revocation) saat logout.")
    add_bullet(doc, "Integritas Mutasi Profil & Kata Sandi terhadap Tugas Aktif: ", "Perubahan profil (FR-AUT-03) atau kata sandi (FR-AUT-04) perlu tervalidasi secara ketat terhadap format media (JPG/PNG maks. 5 MB), verifikasi kata sandi lama (bcrypt), panjang sandi minimal 8 karakter, serta aturan pemblokiran saat pengguna masih memegang tugas konten aktif (In Progress / Review).")
    add_bullet(doc, "Keterlacakan Aktivitas Akun (Audit Trail): ", "Setiap proses login, gagal login, logout, edit profil, dan ganti kata sandi wajib tercatat kronologis pada tabel activity_logs di basis data sehingga dapat dipantau pada halaman Dasbor dan Log Aktivitas Global.")
    add_p(doc, "Tujuan Proyek: Membangun aplikasi web internal Sistem Manajemen Konten Pemasaran (Content Hub) berbasis Service-Oriented Architecture (SOA) 4-Layer menggunakan Node.js, Express.js, dan SQLite untuk menstandardisasi kontrol akses, pemeliharaan profil serta keamanan kredensial pengguna, dan pencatatan jejak audit otomatis. Ringkasan Tugas 9 (Evaluasi UI) dan Tugas 10 (Perancangan SOA) dilampirkan pada Bagian 4.")

    # 1.c
    add_sub_heading(doc, "1.c. Mapping from Requirements to Use Cases")
    add_question_box(doc, "1.c.", "Show the mapping from requirements to use cases for which you are responsible.")
    add_p(doc, "Tabel 1.2 memetakan seluruh 8 Functional Requirements pada Modul 5 ke masing-masing Use Case beserta aktornya. FR-AUT-03 (Edit Profil) dan FR-AUT-04 (Ganti Password) menjadi fokus utama implementasi dan demo UAS, didukung oleh FR-AUT-01/02 (Login/Logout) dan pencatatan Log Aktivitas Global.")

    mapping_rows = [
        ("FR-AUT-01", "UC-AUT-01: Login Pengguna", "Admin, Manager, Creator", "Verifikasi email & hash bcrypt, cek is_active, penerbitan JWT & sesi, serta pencatatan ActivityLog."),
        ("FR-AUT-02", "UC-AUT-02: Logout Pengguna", "Admin, Manager, Creator", "Invalidasi token sesi pada tabel sessions, hapus cookie accessToken, dan catat log logout."),
        ("FR-AUT-03", "UC-AUT-03: Edit Profil Akun (Fokus UAS)", "Admin, Manager, Creator", "Pembaruan nama lengkap, nomor telepon, dan foto profil (JPG/PNG <= 5 MB); diblokir (HTTP 409) jika masih ada tugas aktif (In Progress / Review)."),
        ("FR-AUT-04", "UC-AUT-04: Ganti Kata Sandi (Fokus UAS)", "Admin, Manager, Creator", "Verifikasi kata sandi lama (bcrypt), validasi sandi baru >= 8 karakter & konfirmasi cocok, cek ketiadaan tugas Review, simpan hash baru, kirim email notifikasi & catat log."),
        ("FR-AUT-05", "UC-AUT-05: Mendaftarkan Pengguna Baru", "Admin", "Registrasi akun baru dengan validasi email unik, hashing sandi sementara, pengiriman email, dan audit log."),
        ("FR-AUT-06", "UC-AUT-06: Membaca Daftar Pengguna", "Admin", "Pencarian, filter role/status aktif, dan paginasi data seluruh pengguna."),
        ("FR-AUT-07", "UC-AUT-07: Memperbarui Peran Pengguna (RBAC)", "Admin", "Perubahan role dengan validasi penjagaan agar minimal tersisa 1 Admin aktif."),
        ("FR-AUT-08", "UC-AUT-08: Menonaktifkan / Menghapus Akun", "Admin", "Validasi Admin terakhir dan ketiadaan tugas aktif target, penonaktifan/penghapusan akun, pencabutan sesi, dan audit log."),
    ]
    add_styled_table(doc, ["Req. ID", "Use Case Terkait", "Aktor", "Ringkasan Fungsional & Aturan Bisnis"], mapping_rows, col_widths_cm=[2.0, 4.4, 2.8, 7.8], font_size=8.3)

    # ==================== QUESTION 2 ====================
    doc.add_page_break()
    add_section_heading(doc, "2. Service-Oriented Architecture (SOA) Design and Implementation")
    add_question_box(doc, "2.", "Based on your own use case description, develop an architecture for SOA.")

    # 2.a
    add_sub_heading(doc, "2.a. Final SOA Architecture and Layer Evaluation")
    add_question_box(doc, "2.a.", "Show and explain the final architecture of the SOA you designed. What is the function of each layer? Are the services on the right layer?")

    soa_img = resolve_asset(
        os.path.join(BASE_DIR, "arsitektur_soa_otentikasi_putih.png"),
        r"e:\Anti\arsitektur_soa_otentikasi_putih.png"
    )
    add_figure(doc, soa_img, 6.4, "Gambar 2.1 Arsitektur Akhir SOA 4-Layer Modul 5: Otentifikasi & Manajemen Akun (Tugas 10)")

    add_p(doc, "Arsitektur SOA pada Gambar 2.1 mengikuti pola 4-Layer Services Design dari Thomas Erl dengan pembagian tanggung jawab tiap lapisan sebagai berikut:")
    add_bullet(doc, "1. Task Service Layer (Lapisan Orkestrasi Proses Bisnis): ", "Mengatur alur proses bisnis end-to-end yang bersifat non-agnostic. Terdiri dari AuthSessionTaskService (orkestrasi Login & Logout) dan AccountLifecycleTaskService (orkestrasi Edit Profil FR-AUT-03, Ganti Password FR-AUT-04, serta siklus akun lainnya).")
    add_bullet(doc, "2. Micro Service Layer (Lapisan Aturan Bisnis Khusus): ", "Memisahkan validasi aturan bisnis spesifik agar dapat dipakai ulang tanpa mencampur logika data. Terdiri dari CredentialSecurityService (hashing & verifikasi bcryptjs, validasi pasangan sandi baru), RBACGuardValidationService (pengecekan tugas aktif pemblokir & aturan Admin terakhir), serta ProfileMediaValidationService (validasi tipe MIME JPG/PNG & batas ukuran <= 5 MB).")
    add_bullet(doc, "3. Entity Service Layer (Lapisan Akses Entitas Inti): ", "Menangani operasi CRUD dan pembacaan data entitas bisnis yang bersifat agnostic. Terdiri dari UserService (tabel users), SessionService (tabel sessions & token JWT), dan TaskReferenceService (pembacaan status tugas aktif pada tabel content_tasks).")
    add_bullet(doc, "4. Utility Service Layer (Lapisan Utilitas Lintas Modul): ", "Menyediakan fungsi teknis umum lintas modul: AuthMiddleware (validasi JWT & sesi), EmailService (notifikasi perubahan sandi/kredensial), ActivityLogService (pencatatan & pembacaan tabel activity_logs beserta ringkasan dasbor), dan FileStorageService (penyimpanan foto profil ke uploads/profile-photos/).")

    add_p(doc, "Evaluasi Penempatan Layanan (Are the services on the right layer?): Ya, seluruh layanan telah ditempatkan pada lapisan yang sesuai dengan prinsip loose coupling dan high cohesion. AccountLifecycleTaskService tidak menjalankan query SQL langsung melainkan mengorkestrasi Micro, Entity, dan Utility Services. ProfileMediaValidationService dan CredentialSecurityService dipisahkan di Micro Service Layer agar aturan panjang password atau batas ukuran foto dapat diubah sewaktu-waktu tanpa memodifikasi Entity Service (UserService). Sementara itu, AuthMiddleware, FileStorageService, EmailService, dan ActivityLogService berada di Utility Service Layer karena digunakan lintas modul.")

    # 2.b
    add_sub_heading(doc, "2.b. Services Contract Table and Parameter Retrieval")
    add_question_box(doc, "2.b.", "Show in tabular form the services to be created and how to access the services provided. Explain how to get the parameters sent to these services.")
    add_p(doc, "Tabel 2.1 merinci 15 REST API endpoint yang tersedia pada server lokal http://localhost:3000 dengan prefix /api/v1 dan format data JSON (serta multipart/form-data khusus unggahan foto profil pada PUT /api/v1/users/me).")

    services_rows = [
        ("POST", "/api/v1/auth/login", "AuthSessionTaskService (Task): Autentikasi pengguna & penerbitan token JWT (FR-AUT-01)", "JSON Body: { email, password, rememberMe }", "200: { success, message, data: { accessToken, expiresAt, userProfile, role } }. Error: 400, 401, 403."),
        ("POST", "/api/v1/auth/logout", "AuthSessionTaskService (Task): Invalidasi sesi aktif & hapus cookie (FR-AUT-02)", "Header: Authorization: Bearer <JWT> / Cookie accessToken", "200: { success, message }. Error: 401."),
        ("GET", "/api/v1/auth/session", "AuthMiddleware (Utility): Verifikasi validitas token sesi aktif", "Header: Authorization: Bearer <JWT> / Cookie", "200: { success, message, data: user }. Error: 401, 403."),
        ("GET", "/api/v1/users/me", "UserService (Entity): Mengambil rincian profil akun yang sedang login (FR-AUT-03)", "Header: Authorization: Bearer <JWT>", "200: { success, data: userProfile }. Error: 401."),
        ("PUT", "/api/v1/users/me", "AccountLifecycleTaskService (Task — Fokus UAS): Edit nama, nomor telepon & foto profil (FR-AUT-03)", "Multipart Form: name, phone, photoFile (opsional JPG/PNG <= 5MB); Header JWT", "200: { success, message, data: updatedProfile }. Error: 400, 401, 409 (+ activeTasks), 413."),
        ("PUT", "/api/v1/users/me/password", "AccountLifecycleTaskService (Task — Fokus UAS): Mengubah kata sandi akun mandiri (FR-AUT-04)", "JSON Body: { oldPassword, newPassword, confirmPassword }; Header JWT", "200: { success, message }. Error: 400, 401, 409 (+ activeTasks)."),
        ("GET", "/api/v1/dashboard/summary", "ActivityLogService (Utility): Ringkasan statistik dasbor (User Aktif/Nonaktif, Total Log, Log Hari Ini) & 10 aktivitas terbaru", "Header: Authorization: Bearer <JWT>", "200: { success, data: { activeUsers, inactiveUsers, totalLogs, todayLogs, recentLogs } }. Error: 401."),
        ("GET", "/api/v1/logs/auth-events", "ActivityLogService (Utility): Mengambil daftar Log Aktivitas Global dari database (JOIN nama & email pengguna)", "Query (opsional): ?limit=<1..500>; Header JWT", "200: { success, data: [{ id, user_id, user_name, action_type, description, ip_address, created_at }] }. Error: 401."),
        ("GET", "/api/v1/users/:userId/active-tasks", "TaskReferenceService (Entity): Memeriksa daftar tugas konten aktif milik pengguna", "Path: userId; Query: ?statusFilter; Header JWT", "200: { success, data: { activeTaskCount, hasBlockingTasks, tasks } }. Error: 401, 404."),
        ("POST", "/api/v1/users", "AccountLifecycleTaskService (Task): Registrasi pengguna baru oleh Admin (FR-AUT-05)", "JSON Body: { name, email, role, tempPassword, phone? }; Header JWT Admin", "201: { success, message, data: { user, emailSent } }. Error: 400, 403, 409."),
        ("GET", "/api/v1/users", "UserService (Entity): Daftar pengguna dengan pencarian & paginasi (FR-AUT-06)", "Query: keyword, role, isActive, page, limit; Header JWT Admin", "200: { success, data: users[], pagination }. Error: 401, 403."),
        ("GET", "/api/v1/users/:userId", "UserService (Entity): Detail satu pengguna berdasarkan ID (FR-AUT-06)", "Path: userId; Header JWT Admin", "200: { success, data: user }. Error: 403, 404."),
        ("PATCH", "/api/v1/users/:userId/role", "AccountLifecycleTaskService (Task): Ubah peran RBAC pengguna (FR-AUT-07)", "Path: userId; JSON Body: { newRole }; Header JWT Admin", "200: { success, message, data: user }. Error: 400, 403, 404."),
        ("PATCH", "/api/v1/users/:userId/deactivate", "AccountLifecycleTaskService (Task): Menonaktifkan akun & cabut seluruh sesi (FR-AUT-08)", "Path: userId; Header JWT Admin", "200: { success, message, data: user }. Error: 403, 404, 409."),
        ("DELETE", "/api/v1/users/:userId", "AccountLifecycleTaskService (Task): Menghapus permanen akun bebas tugas aktif (FR-AUT-08)", "Path: userId; Header JWT Admin", "200: { success, message, data: deleted }. Error: 403, 404, 409."),
    ]
    add_styled_table(doc, ["Method", "Path", "Description", "Input Parameters", "Return Values"], services_rows, col_widths_cm=[1.4, 3.7, 4.4, 3.6, 3.9], font_size=7.6)

    add_p(doc, "Cara Memperoleh Parameter pada Express.js (Node.js): Parameter yang dikirim klien dibaca melalui empat saluran standar HTTP pada objek request (req): (1) JSON Body melalui middleware express.json() -> req.body (dipakai pada login dan ganti password); (2) Multipart Form-Data melalui middleware multer (memoryStorage) -> req.body untuk field teks (name, phone) dan req.file untuk buffer foto profil pada PUT /api/v1/users/me; (3) Path & Query Parameters melalui req.params.userId dan req.query.limit; serta (4) Header & Cookie melalui req.headers.authorization (format Bearer <JWT>) atau req.cookies.accessToken yang diekstrak oleh AuthMiddleware menjadi objek req.user.")

    # 2.c
    add_sub_heading(doc, "2.c. Service Implementation Architecture (Node.js, Database, and Components)")
    add_question_box(doc, "2.c.", "Show and explain how to implement the services related to Node.js, database, other components, etc. Give a picture/figure to show the relationship.")

    add_figure(
        doc,
        os.path.join(BASE_DIR, "uas_diagrams", "fig_2c_nodejs_component_architecture.png"),
        6.4,
        "Gambar 2.2 Arsitektur Implementasi Layanan SOA pada Node.js, SQLite & Komponen Pendukung"
    )

    add_p(doc, "Seluruh layanan pada Gambar 2.2 dibangun menggunakan runtime Node.js v26 dan framework Express.js (:3000) dengan struktur komponen terpisah sebagai berikut:")
    add_bullet(doc, "Route Handlers & Middleware (src/routes/api.js, src/server.js): ", "Mengatur seluruh endpoint /api/v1/*, menyajikan antarmuka web statis (public/) dan berkas unggahan (/uploads), serta menerapkan pipeline cors, express.json(), cookie-parser, multer, dan AuthMiddleware.")
    add_bullet(doc, "Modul 4-Layer SOA (src/services/): ", "Dipisahkan secara fisik ke empat folder: task/, micro/, entity/, dan utility/ agar dependensi mengalir satu arah dari lapisan atas ke bawah.")
    add_bullet(doc, "Basis Data Relasional SQLite (src/db/database.js): ", "Memanfaatkan modul bawaan Node.js node:sqlite (DatabaseSync) yang menyimpan file content_hub.db berisi empat tabel berelasi dengan PRAGMA foreign_keys = ON: users, sessions, content_tasks, dan activity_logs.")
    add_bullet(doc, "Komponen Keamanan & Utilitas: ", "bcryptjs melakukan hashing & verifikasi kata sandi (10 salt rounds), jsonwebtoken membuat/memverifikasi JWT, FileStorageService menyimpan foto ke uploads/profile-photos/, dan EmailService mencatat notifikasi perubahan kata sandi.")

    # 2.d
    add_sub_heading(doc, "2.d. Managing Input Parameters, Return Values, and Client-Side Communication")
    add_question_box(doc, "2.d.", "How do you manage input parameters and return values? Also, explain how to communicate with the client-side if a SUCCESS/FAIL scenario occurs.")
    add_p(doc, "Pengelolaan Input Parameters dilakukan secara berlapis: AuthMiddleware memeriksa validitas JWT dan status aktif akun sebelum permintaan masuk ke Task Service; kemudian AccountLifecycleTaskService memvalidasi kelengkapan input (nama tidak kosong, field password lengkap), mendelegasikan pengecekan tipe/ukuran foto ke ProfileMediaValidationService, verifikasi hash bcrypt & panjang sandi >= 8 karakter ke CredentialSecurityService, serta pengecekan tugas konten aktif ke RBACGuardValidationService.")
    add_p(doc, "Pengelolaan Return Values memakai kontrak JSON seragam { success: boolean, message: string, data?: object, activeTasks?: array } beserta kode status HTTP semantik yang dirangkum pada Tabel 2.2.")

    status_rows = [
        ("200", "OK", "Login, Logout, ambil profil/dasbor/log, Edit Profil (FR-AUT-03), atau Ganti Password (FR-AUT-04) berhasil. Client menampilkan toast hijau, memperbarui avatar/profil, dan menyegarkan Log Aktivitas Global."),
        ("201", "Created", "Pendaftaran akun baru (FR-AUT-05) berhasil disimpan ke tabel users."),
        ("400", "Bad Request", "Input wajib kosong (nama kosong), format foto bukan JPG/PNG, password baru < 8 karakter, atau konfirmasi password tidak cocok. Client menampilkan kotak peringatan merah (inline alert) di dalam form."),
        ("401", "Unauthorized", "Token JWT tidak dikirim/kedaluwarsa pada header Authorization, atau kata sandi lama tidak sesuai saat Ganti Password. Client menolak aksi dan mengarahkan ulang ke halaman login bila sesi habis."),
        ("403", "Forbidden", "Akun tidak aktif (is_active = 0) atau peran tidak memiliki otorisasi endpoint tertentu."),
        ("404", "Not Found", "ID pengguna target tidak ditemukan pada tabel users."),
        ("409", "Conflict", "Aturan bisnis pemblokiran: pengguna masih memiliki tugas konten aktif (In Progress / Review) saat Edit Profil atau Ganti Password. Client mempertahankan form terbuka dan menampilkan pesan penolakan spesifik."),
        ("413", "Payload Too Large", "Ukuran foto profil yang diunggah melebihi batas maksimal 5 MB."),
        ("500", "Internal Server Error", "Kesalahan tak terduga pada server atau basis data."),
    ]
    add_styled_table(doc, ["Status Code", "Status", "Kondisi pada Modul 5 (FR-AUT-03 / FR-AUT-04) & Respons Client-Side"], status_rows, col_widths_cm=[2.0, 3.0, 12.0], font_size=8.2)

    add_code_block(doc, """{
  "success": true,
  "message": "Profil berhasil diperbarui.",
  "data": {
    "id": 2,
    "name": "Siti Rahmawati",
    "email": "manager@contenthub.id",
    "phone": "081234567891",
    "role": "Manager",
    "isActive": true,
    "photoUrl": "/uploads/profile-photos/user_2_1797299900.png"
  }
}""", "Contoh Respons JSON Skenario SUCCESS — Edit Profil (HTTP 200 OK)")

    add_code_block(doc, """{
  "success": false,
  "message": "Mutasi ditolak: pengguna masih memiliki 1 tugas konten aktif (In Progress). Alihkan tugas terlebih dahulu.",
  "activeTasks": [
    {
      "id": 1,
      "title": "Kampanye Promo Akhir Tahun - Video Reels",
      "status": "In Progress"
    }
  ]
}""", "Contoh Respons JSON Skenario FAIL — Pemblokiran Tugas Aktif (HTTP 409 Conflict)")

    add_p(doc, "Komunikasi Client-Side (public/app.js): Aplikasi web menggunakan Fetch API dengan helper apiFetch() yang otomatis melampirkan header Authorization: Bearer <token> dan credentials: 'include'. Ketika res.ok bernilai true (SUCCESS), antarmuka menyinkronkan profil pada sidebar/topbar/halaman profil, menampilkan notifikasi toast hijau, dan memperbarui data Log Aktivitas Global dari SQLite. Ketika res.ok bernilai false (FAIL), aplikasi membaca res.data.message lalu menampilkan banner peringatan merah langsung pada form tanpa menutup halaman sehingga pengguna dapat segera memperbaiki inputnya.")

    # 2.e
    add_sub_heading(doc, "2.e. Orchestration Flowchart with Highlighted Underlying Services")
    add_question_box(doc, "2.e.", "Show and explain the flowchart related to the orchestration with underlying services. Highlight the underlying services in the flowchart.")

    add_figure(
        doc,
        os.path.join(BASE_DIR, "uas_diagrams", "fig_2e_orchestration_flowchart.png"),
        6.2,
        "Gambar 2.3 Flowchart Orkestrasi AccountLifecycleTaskService (FR-AUT-03 & FR-AUT-04) dengan Penyorotan Underlying Services"
    )

    add_p(doc, "Gambar 2.3 memperlihatkan orkestrasi pada AccountLifecycleTaskService untuk dua operasi fokus UAS, yaitu Edit Profil (FR-AUT-03) dan Ganti Password (FR-AUT-04), di mana setiap underlying service disorot dengan warna dan lencana layer:")
    add_bullet(doc, "1. AuthMiddleware (Utility Layer — Biru): ", "Memverifikasi JWT Bearer/Cookie, memeriksa keaktifan token pada SessionService, dan memastikan status akun is_active == 1. Jika tidak valid, proses berhenti dengan HTTP 401/403.")
    add_bullet(doc, "2. Cabang Kiri — Edit Profil (FR-AUT-03: PUT /api/v1/users/me): ", "Task Service memanggil ProfileMediaValidationService (Micro Layer — Kuning) untuk mengecek format JPG/PNG & ukuran <= 5 MB (HTTP 400/413), kemudian memanggil RBACGuardValidationService + TaskReferenceService (Micro + Entity Layer) untuk memastikan pengguna tidak memegang tugas aktif berstatus In Progress/Review (HTTP 409). Jika lolos, FileStorageService menyimpan foto, UserService.updateProfile() memperbarui tabel users, dan ActivityLogService mencatat aksi UPDATE_PROFILE.")
    add_bullet(doc, "3. Cabang Kanan — Ganti Password (FR-AUT-04: PUT /api/v1/users/me/password): ", "Task Service memanggil CredentialSecurityService (Micro Layer — Kuning) untuk mengecek panjang sandi baru >= 8 karakter, kecocokan konfirmasi (HTTP 400), dan verifikasi bcrypt terhadap kata sandi lama (HTTP 401). Berikutnya, RBACGuardValidationService mengecek ketiadaan tugas berstatus Review (HTTP 409). Jika lolos, hash baru disimpan melalui UserService.updatePassword(), notifikasi dikirim via EmailService, dan jejak audit CHANGE_PASSWORD disimpan oleh ActivityLogService.")

    # ==================== QUESTION 3 ====================
    doc.add_page_break()
    add_section_heading(doc, "3. Video Tutorial Explanation (Server-Side and Client-Side)")
    add_question_box(doc, "3.(a)", "Explain in a video tutorial (20 - 30 minutes) that explores the server-side and how you implement one of the services that is your responsibility using NodeJS. (Note: Your face must be visible when explaining; otherwise, the score will be ZERO.)")

    # 3.a.(i)
    add_sub_heading(doc, "3.a.(i) Service Overview (Usability, Flowchart, and Design)")
    add_question_box(doc, "i.", "Explain one of the services that will be created (usability, flowchart, design).")
    add_p(doc, "Layanan utama yang dibahas pada sisi server adalah layanan Pemeliharaan Akun Mandiri pada AccountLifecycleTaskService, yaitu Edit Profil (FR-AUT-03: PUT /api/v1/users/me) dan Ganti Password (FR-AUT-04: PUT /api/v1/users/me/password).")
    add_p(doc, "Kegunaan (Usability): Layanan ini memungkinkan setiap pengguna terautentikasi (Admin, Manager, maupun Creator) memperbarui identitas diri (nama lengkap, nomor telepon, dan foto profil) serta mengamankan akun secara berkala dengan mengganti kata sandi tanpa harus bergantung pada intervensi manual administrator. Setiap perubahan langsung dilindungi oleh aturan validasi keamanan dan tercatat otomatis di Log Aktivitas Global.")
    add_p(doc, "Desain & Flowchart: Mengikuti arsitektur 4-Layer SOA (Gambar 2.1) dan alur pemeriksaan berjenjang pada Gambar 3.1 (verifikasi token -> validasi input/media/sandi lama -> pengecekan tugas aktif -> persistensi SQLite & FileStorage -> pengiriman email & audit log -> HTTP 200 OK).")

    add_figure(
        doc,
        os.path.join(BASE_DIR, "uas_diagrams", "fig_3a_profile_password_flowchart.png"),
        5.8,
        "Gambar 3.1 Flowchart Layanan Edit Profil (FR-AUT-03) & Ganti Password (FR-AUT-04)"
    )

    # 3.a.(ii)
    add_sub_heading(doc, "3.a.(ii) Node.js Implementation (Input Parameters and Return Values)")
    add_question_box(doc, "ii.", "Explain how to implement it with NodeJS. How are input parameters obtained? How will the return value be communicated to a client-side script?")
    add_p(doc, "Implementasi server-side berada pada Route Handler src/routes/api.js dan orkestrator src/services/task/accountLifecycleTaskService.js. Pada endpoint PUT /api/v1/users/me, multer mengekstrak req.body (name, phone) dan req.file (photoFile), sedangkan pada PUT /api/v1/users/me/password, express.json() mengekstrak oldPassword, newPassword, dan confirmPassword. Identitas pengguna pemanggil (req.user) disediakan oleh AuthMiddleware dari Bearer JWT. Hasil eksekusi dikembalikan dalam bentuk JSON via res.status(result.statusCode).json(result.body).")

    add_code_block(doc, """// File: src/routes/api.js (Route Handler FR-AUT-03 & FR-AUT-04)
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
});""", "Cuplikan Kode 3.1 Route Express untuk Edit Profil & Ganti Password (src/routes/api.js)")

    add_code_block(doc, """// File: src/services/task/accountLifecycleTaskService.js
updateOwnProfile({ user, name, phone, file, ipAddress = '127.0.0.1' }) {
  if (!name || !name.trim()) {
    return { statusCode: 400, body: { success: false, message: 'Nama lengkap wajib diisi.' } };
  }
  const mediaCheck = profileMediaValidationService.validatePhoto(file);
  if (!mediaCheck.valid) {
    return { statusCode: mediaCheck.statusCode, body: { success: false, message: mediaCheck.message } };
  }
  const taskCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(user.id);
  if (!taskCheck.allowed) {
    return {
      statusCode: taskCheck.statusCode,
      body: { success: false, message: taskCheck.message, activeTasks: taskCheck.activeTasks }
    };
  }
  let photoUrl;
  if (file) photoUrl = fileStorageService.saveProfilePhoto(user.id, file).photoUrl;

  const updated = userService.updateProfile(user.id, { name, phone, photoUrl });
  activityLogService.recordAuthEvent({
    userId: user.id,
    actionType: 'UPDATE_PROFILE',
    description: `Pengguna memperbarui profil akun: ${user.email}`,
    ipAddress
  });
  return { statusCode: 200, body: { success: true, message: 'Profil berhasil diperbarui.', data: updated } };
}

changePassword({ user, oldPassword, newPassword, confirmPassword, ipAddress = '127.0.0.1' }) {
  if (!oldPassword || !newPassword || !confirmPassword) {
    return { statusCode: 400, body: { success: false, message: 'Kata sandi lama, baru, dan konfirmasi wajib diisi.' } };
  }
  const pairCheck = credentialSecurityService.validateNewPasswordPair(newPassword, confirmPassword);
  if (!pairCheck.valid) return { statusCode: 400, body: { success: false, message: pairCheck.message } };

  const dbUser = userService.findById(user.id);
  if (!credentialSecurityService.verifyPassword(oldPassword, dbUser.password_hash)) {
    return { statusCode: 401, body: { success: false, message: 'Kata sandi lama tidak sesuai.' } };
  }
  const reviewCheck = rbacGuardValidationService.ensureNoBlockingActiveTasks(user.id, 'Review');
  if (!reviewCheck.allowed) {
    return { statusCode: reviewCheck.statusCode, body: { success: false, message: reviewCheck.message, activeTasks: reviewCheck.activeTasks } };
  }
  userService.updatePassword(user.id, credentialSecurityService.hashPassword(newPassword));
  emailService.sendAccountNotice({ recipientEmail: dbUser.email, noticeType: 'PASSWORD_CHANGED', payload: { changedAt: new Date().toISOString() } });
  activityLogService.recordAuthEvent({
    userId: user.id,
    actionType: 'CHANGE_PASSWORD',
    description: `Pengguna mengubah kata sandi akun: ${dbUser.email}`,
    ipAddress
  });
  return { statusCode: 200, body: { success: true, message: 'Kata sandi berhasil diperbarui.' } };
}""", "Cuplikan Kode 3.2 Implementasi Orkestrasi Edit Profil & Ganti Password (accountLifecycleTaskService.js)")

    # 3.a.(iii)
    add_sub_heading(doc, "3.a.(iii) Server-Side Test Scenarios (SUCCESS and FAILED)")
    add_question_box(doc, "iii.", "Give an example of a SUCCESS test scenario and a FAILED scenario for the service. Explain each test scenario.")
    add_p(doc, "Pengujian otomatis telah dijalankan terhadap server Node.js melalui skrip tests/test_api.js dan koleksi Postman dengan 8 skenario (3 skenario SUCCESS dan 5 skenario FAILED) yang mencakup Edit Profil (FR-AUT-03), Ganti Password (FR-AUT-04), serta pembacaan Log Aktivitas Global. Hasil pengujian dirangkum pada Tabel 3.1.")

    test_rows = [
        ("TC-01", "Edit Profil valid (Manager — 0 tugas aktif) [SUCCESS]", "PUT /api/v1/users/me (Bearer Manager)", "200", "Profil berhasil diperbarui & log UPDATE_PROFILE tercatat", "200 — Profil berhasil diperbarui.", "PASS"),
        ("TC-02", "Edit Profil ditolak tugas aktif (Creator — 1 tugas In Progress) [FAILED]", "PUT /api/v1/users/me (Bearer Creator)", "409", "Mutasi ditolak (409) beserta daftar activeTasks", "409 — Mutasi ditolak: pengguna masih memiliki 1 tugas konten aktif (In Progress).", "PASS"),
        ("TC-03", "Edit Profil dengan nama lengkap kosong [FAILED]", "PUT /api/v1/users/me (name: '')", "400", "Input ditolak karena nama wajib diisi", "400 — Nama lengkap wajib diisi.", "PASS"),
        ("TC-04", "Edit Profil tanpa menyertakan token autentikasi [FAILED]", "PUT /api/v1/users/me (tanpa Authorization)", "401", "Akses ditolak karena token tidak ditemukan", "401 — Token sesi tidak ditemukan. Silakan login terlebih dahulu.", "PASS"),
        ("TC-05", "Ganti Password valid (Manager) [SUCCESS]", "PUT /api/v1/users/me/password (Bearer Manager)", "200", "Hash baru tersimpan, EmailService & log CHANGE_PASSWORD tercatat", "200 — Kata sandi berhasil diperbarui.", "PASS"),
        ("TC-06", "Ganti Password dengan kata sandi lama salah [FAILED]", "PUT /api/v1/users/me/password (oldPassword salah)", "401", "Ditolak karena verifikasi bcrypt kata sandi lama gagal", "401 — Kata sandi lama tidak sesuai.", "PASS"),
        ("TC-07", "Ganti Password baru < 8 karakter / konfirmasi beda [FAILED]", "PUT /api/v1/users/me/password (newPassword: '123')", "400", "Ditolak oleh CredentialSecurityService", "400 — Kata sandi baru minimal harus 8 karakter.", "PASS"),
        ("TC-08", "Membaca Log Aktivitas Global dari SQLite [SUCCESS]", "GET /api/v1/logs/auth-events?limit=5", "200", "Daftar log terbaru beserta nama pengguna dikembalikan", "200 — 5 log terbaru dikembalikan.", "PASS"),
    ]
    add_styled_table(doc, ["No.", "Test Scenarios", "Request", "Exp.", "Expected Result", "Actual Result", "Status"], test_rows, col_widths_cm=[1.1, 3.6, 2.9, 1.0, 3.2, 3.9, 1.3], font_size=7.7)

    # 3.a.(iv)
    add_sub_heading(doc, "3.a.(iv) Testing Proof with Postman")
    add_question_box(doc, "iv.", "Then, show the testing with Postman (or a similar application). Don't forget to include a screenshot.")
    add_p(doc, "Pengujian API telah didokumentasikan dalam file koleksi Postman siap pakai: uas_sdi_auth_app/postman/modul5-profile-password.postman_collection.json. Langkah menjalankan pengujian di Postman:")
    add_bullet(doc, "Langkah 1 (Jalankan Server): ", "Klik 2x JALANKAN_WEB.bat atau jalankan `node src/server.js` di folder uas_sdi_auth_app hingga aktif pada http://localhost:3000.")
    add_bullet(doc, "Langkah 2 (Import Koleksi & Setup Token): ", "Import file modul5-profile-password.postman_collection.json ke Postman. Jalankan request pada folder '0. Setup Autentikasi' (Login Manager & Login Creator) sehingga variabel koleksi managerToken dan creatorToken terisi otomatis melalui skrip Tests.")
    add_bullet(doc, "Langkah 3 (Eksekusi TC-01 s.d. TC-07 & Screenshot): ", "Jalankan TC-01 (200 OK), TC-02 (409 Conflict), TC-03 (400 Bad Request), TC-04 (401 Unauthorized), TC-05 (200 OK Ganti Password), TC-06 (401 Sandi Lama Salah), dan TC-08 (Reset Password ke default), lalu tempelkan screenshot Postman pada kotak di bawah sebelum ekspor PDF final.")

    add_placeholder_box(
        doc,
        "TEMPELKAN SCREENSHOT PENGUJIAN POSTMAN (TC-01 s.d. TC-06) DI SINI",
        "Import file uas_sdi_auth_app/postman/modul5-profile-password.postman_collection.json ke aplikasi Postman, jalankan skenario SUCCESS (200 OK) dan FAILED (409 Conflict, 400 Bad Request, 401 Unauthorized), lalu tempelkan gambar tangkapan layarnya di sini."
    )

    # 3.b
    doc.add_page_break()
    add_sub_heading(doc, "3.b. Client-Side Application Demo (Web Application)")
    add_question_box(doc, "3.(b)", "Explain in your video tutorial that discusses how you use the service on a client-side basis using a web application or a mobile phone. Choose one according to your programming skills.")

    # 3.b.(i)
    add_sub_heading(doc, "3.b.(i) Demo Scenarios (SUCCESS and FAILED)")
    add_question_box(doc, "i.", "Explain the scenario that will be used for the demo. Provide at least two scenarios, for example, a SUCCESS and a FAILED scenario.")
    add_p(doc, "Aplikasi client-side dibangun dalam bentuk Web Application Content Hub (HTML5, CSS3, dan Vanilla JavaScript dengan Fetch API) pada http://localhost:3000. Sesuai fokus studi kasus, antarmuka menyediakan halaman Login (dengan mode cepat Dev role), Dasbor Ringkasan, Profil Pengguna, Edit Profil & Ganti Password, serta Log Aktivitas Global yang langsung membaca tabel activity_logs di SQLite; sedangkan menu Manajemen Pengguna dan Data Master dinonaktifkan pada sidebar.")
    add_p(doc, "Empat skenario demonstrasi yang dijalankan pada video tutorial:")
    add_bullet(doc, "Skenario Demo 1 (SUCCESS — Login & Edit Profil + Upload Foto, HTTP 200): ", "Pengguna masuk pada halaman Login Content Hub sebagai Admin/Manager, membuka menu Profil dari dropdown kanan atas (atau kartu profil bawah sidebar), lalu klik tombol 'Edit Profil'. Pengguna mengubah nama/nomor telepon dan memilih foto profil (JPG/PNG <= 5 MB), kemudian klik 'Simpan Perubahan'. Hasil: toast hijau 'Profil berhasil diperbarui.' muncul, foto avatar langsung berubah di seluruh UI, dan entri 'Edit Profil' tampil paling atas di halaman Log Aktivitas Global.")
    add_bullet(doc, "Skenario Demo 2 (SUCCESS — Ganti Password Mandiri, HTTP 200): ", "Pada halaman Edit Profil, pengguna mengisi Password Lama, Password Baru (>= 8 karakter), dan Konfirmasi Password yang cocok, lalu klik 'Simpan Perubahan'. Hasil: server memverifikasi bcrypt, menyimpan hash baru, menampilkan toast hijau 'Kata sandi berhasil diperbarui.', dan mencatat aksi 'Ganti Password' pada Log Aktivitas Global.")
    add_bullet(doc, "Skenario Demo 3 (FAILED — Edit Profil Diblokir Tugas Aktif, HTTP 409 Conflict): ", "Menggunakan tombol 'Dev: Ganti Role' di kiri bawah sidebar, beralih ke akun Creator (Budi Santoso — creator@contenthub.id) yang masih memiliki 1 tugas konten aktif ('Kampanye Promo Akhir Tahun - Video Reels' berstatus In Progress). Saat Creator mencoba menyimpan perubahan di Edit Profil, server menolak dengan HTTP 409 dan UI menampilkan kotak peringatan merah di dalam form.")
    add_bullet(doc, "Skenario Demo 4 (FAILED — Ganti Password dengan Kata Sandi Lama Salah, HTTP 401): ", "Pengguna mengisi Password Lama yang keliru lalu menekan 'Simpan Perubahan'. Server menolak dengan HTTP 401 Unauthorized dan form menampilkan pesan 'Kata sandi lama tidak sesuai.' tanpa mengubah data di basis data.")

    # 3.b.(ii)
    add_sub_heading(doc, "3.b.(ii) Client-Side Application Coding")
    add_question_box(doc, "ii.", "Show and explain the application coding that will be demonstrated.")
    add_p(doc, "Pemanggilan layanan dari aplikasi web ke server Node.js berada pada file public/app.js melalui fungsi helper apiFetch() dan event handler submit form editProfileForm. Handler ini mendeteksi apakah pengguna mengubah profil (mengirim FormData ke PUT /api/v1/users/me) dan/atau mengisi kolom ganti sandi (mengirim JSON ke PUT /api/v1/users/me/password), kemudian menyinkronkan tampilan profil serta log aktivitas sesuai respons server.")

    add_code_block(doc, """// File: public/app.js (Helper Fetch API & Handler Edit Profil + Ganti Password)
async function apiFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (authToken) headers['Authorization'] = `Bearer ${authToken}`;
  const res = await fetch(`/api/v1${path}`, { ...options, headers, credentials: 'include' });
  const data = await res.json();
  return { status: res.status, ok: res.ok, data };
}

document.getElementById('editProfileForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const alertEl = document.getElementById('editProfileAlert');
  showInlineAlert(alertEl, '');

  // 1. Panggil FR-AUT-03: Edit Profil & Upload Foto (PUT /api/v1/users/me)
  if (profileChanged) {
    const formData = new FormData();
    formData.append('name', newName);
    formData.append('phone', newPhone);
    if (selectedPhotoFile) formData.append('photoFile', selectedPhotoFile);

    const profRes = await apiFetch('/users/me', { method: 'PUT', body: formData });
    if (!profRes.ok) {
      showInlineAlert(alertEl, profRes.data.message || 'Gagal memperbarui profil.');
      return;
    }
    currentUser = profRes.data.data;
  }

  // 2. Panggil FR-AUT-04: Ganti Password (PUT /api/v1/users/me/password)
  if (wantsPasswordChange) {
    const pwRes = await apiFetch('/users/me/password', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ oldPassword, newPassword, confirmPassword })
    });
    if (!pwRes.ok) {
      showInlineAlert(alertEl, pwRes.data.message || 'Gagal mengubah kata sandi.');
      syncUserIdentityUI();
      return;
    }
  }

  syncUserIdentityUI();
  showToast('Perubahan profil / kata sandi berhasil disimpan.', 'success');
  navigateTo('profile');
});""", "Cuplikan Kode 3.3 Integrasi Client-Side Fetch API untuk Edit Profil & Ganti Password (public/app.js)")

    # 3.b.(iii)
    add_sub_heading(doc, "3.b.(iii) Verification of Expected Demo Results")
    add_question_box(doc, "iii.", "Show that the scenario is as expected.")
    add_p(doc, "Saat diuji langsung pada aplikasi web http://localhost:3000, keempat skenario berjalan sesuai rancangan. Pada skenario SUCCESS (Edit Profil & Ganti Password oleh Admin/Manager), notifikasi toast hijau tampil, foto avatar dan rincian profil langsung terbarui, statistik 'Log Hari Ini' pada Dasbor bertambah secara real-time, serta entri baru 'Edit Profil' dan 'Ganti Password' langsung tampil pada tabel Log Aktivitas Global (dapat dicari, difilter berdasarkan jenis aksi, dan diekspor ke CSV). Pada skenario FAILED (Creator dengan tugas aktif In Progress maupun kata sandi lama salah), server mengembalikan kode 409/401, form menampilkan kotak peringatan merah informatif, dan data di SQLite tetap aman tidak berubah.")

    add_placeholder_box(
        doc,
        "OPSIONAL: TEMPELKAN SCREENSHOT WEB APP CONTENT HUB (PROFIL, EDIT PROFIL & LOG AKTIVITAS GLOBAL) DI SINI",
        "Anda dapat menempelkan tangkapan layar aplikasi web http://localhost:3000 saat demonstrasi skenario SUCCESS (Edit Profil/Ganti Password + Log Aktivitas Global) dan FAILED (HTTP 409 Creator) sebelum menyimpan PDF final."
    )

    # ==================== QUESTION 4 ====================
    doc.add_page_break()
    add_section_heading(doc, "4. Attachment")
    add_question_box(doc, "4.", "Attachment.")

    att_rows = [
        ("a.", "Video tutorial on YouTube (compulsory, public — wajah wajib terlihat, durasi 20–30 menit)", "[Isi tautan YouTube Public di sini sebelum ekspor PDF final]"),
        ("b.", "Source code on GitHub (compulsory — berisi folder uas_sdi_auth_app)", "[Isi tautan repositori GitHub Anda di sini sebelum ekspor PDF final]"),
        ("c.", "Web hosting (optional)", "Dijalankan secara lokal pada http://localhost:3000 (tersedia peluncur cepat JALANKAN_WEB.bat)"),
        ("d.", "Another attachment (optional)", "1) Koleksi Postman: uas_sdi_auth_app/postman/modul5-profile-password.postman_collection.json\n2) Ringkasan Tugas 9 & Tugas 10 (terlampir di bawah)."),
    ]
    add_styled_table(doc, ["No", "Description", "Link"], att_rows, col_widths_cm=[1.1, 7.6, 8.3], font_size=8.8)

    add_sub_heading(doc, "Lampiran: Ringkasan Tugas Sebelumnya (Tugas 9 & Tugas 10)")
    add_p(doc, "Berikut ringkasan keterkaitan tugas sebelumnya dengan implementasi UAS Modul 5:")
    add_bullet(doc, "Tugas 9 (Evaluasi Desain UI — Laws of UX & Human Error): ", "Mengevaluasi antarmuka pembaruan profil dan penggantian kata sandi menggunakan Fitts's Law, Postel's Law, dan Jakob's Law agar tombol aksi utama mudah dijangkau, pesan kesalahan validasi foto (<= 5 MB) serta sandi lama jelas, dan mencegah kekeliruan model mental terkait pemblokiran tugas aktif.")
    add_bullet(doc, "Tugas 10 (SOA Architectural Design): ", "Mentrasformasikan delapan use case Modul 5 (FR-AUT-01 s.d. FR-AUT-08) menjadi Business Process Flowchart (Gambar Lampiran 1), menyusun arsitektur akhir SOA 4-Layer, dan menetapkan kontrak REST API v1.")

    flow_img = resolve_asset(
        os.path.join(BASE_DIR, "flowchart_otentikasi_putih.png"),
        r"e:\Anti\flowchart_otentikasi_putih.png"
    )
    add_figure(doc, flow_img, 6.2, "Gambar Lampiran 1. Business Process Flowchart Modul 5: Otentifikasi & Manajemen Akun (Tugas 10)")

    out_docx = os.path.join(BASE_DIR, "TUGAS_UAS_SDI_FAHRI_MUHLIS_ABDILLAH.docx")
    doc.save(out_docx)
    print("Saved DOCX:", out_docx)


if __name__ == "__main__":
    build_report()
