"""Sinh website và PDF cho mọi ngôn ngữ: python3 tools/build.py [--pdf]

Nội dung gốc (tiếng Việt) ở content.py và trong file này, bọc bằng t("...").
Thêm ngôn ngữ: chép i18n/en.json thành i18n/<mã>.json, dịch phần giá trị, rồi thêm một dòng vào LANGS.
Thiếu câu dịch nào thì lệnh dừng và liệt kê các câu đó.
"""
import json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
from content import CAPS, F, M, TECH

MAIL = "vuongvanthong113.work@gmail.com"
URL = "https://kurikosho.github.io/my_resume/"
ROOT = Path(__file__).resolve().parent.parent
FONT = "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap"
# Ngôn ngữ đầu tiên là bản gốc, nằm ở thư mục gốc của website.
LANGS = {
    "vi": {"name": "Tiếng Việt", "short": "VN", "dir": "", "profile": "ho-so-nang-luc.html",
           "cv_pdf": "CV_VuongVanThong_VI.pdf", "profile_pdf": "HoSoNangLuc_VuongVanThong.pdf"},
    "en": {"name": "English", "short": "EN", "dir": "en/", "profile": "capability-profile.html",
           "cv_pdf": "CV_VuongVanThong_EN.pdf", "profile_pdf": "CapabilityProfile_VuongVanThong_EN.pdf"},
}
BASE = next(iter(LANGS))
missing = {}


def build(lang):
    L = LANGS[lang]
    words = {} if lang == BASE else json.loads((ROOT / f"tools/i18n/{lang}.json").read_text(encoding="utf-8"))
    up = "../" if L["dir"] else ""
    prof, files = L["profile"], up + "files/"
    cv_pdf, profile_pdf = files + L["cv_pdf"], files + L["profile_pdf"]

    def t(s):
        if lang != BASE and s not in words:
            missing.setdefault(lang, set()).add(s)
        return escape(words.get(s, s))

    def path(code, kind):
        o = LANGS[code]
        return o["dir"] + {"home": "index.html", "cv": "cv.html", "profile": o["profile"]}[kind]

    def items(xs):
        return "".join(f"<li>{t(x)}</li>" for x in xs)

    def when(p):
        m = lambda d: f"{d[1]:02d}/{d[0]}"
        return m(p[5]) if p[5] == p[6] else f"{m(p[5])} – {m(p[6]) if p[6] else t('nay')}"

    def page(kind, title, desc, body, contact=True):
        nav = "".join(f'<a href="{h}"{" aria-current=page" if k == kind else ""}>{t(n)}</a>' for k, h, n in (
            ("home", "index.html", "Trang chủ"), ("cv", "cv.html", "CV"), ("profile", prof, "Hồ sơ năng lực"),
            ("", prof + "#duan", "Dự án"), ("", ("" if contact else "index.html") + "#lienhe", "Liên hệ")))
        switch = "".join(f'<a href="{up}{path(c, kind)}" lang="{c}" hreflang="{c}" title="{o["name"]}" aria-label="{o["name"]}"'
                         f'{" aria-current=true" if c == lang else ""}>{o["short"]}</a>' for c, o in LANGS.items())
        full = lambda c: URL + re.sub(r"index\.html$", "", path(c, kind))
        alt = "".join(f'<link rel="alternate" hreflang="{c}" href="{full(c)}">' for c in LANGS)
        end = f'''<section id="lienhe" class="band blue"><div class="in"><div><h2>{t("Trao đổi về bài toán Odoo của bạn")}</h2><p>{t("Gửi cho tôi quy trình hiện tại và điểm đang vướng. Tôi sẽ bắt đầu từ đó.")}</p></div>
<div><a class="mail" href="mailto:{MAIL}">{MAIL}</a><div class="act"><button class="btn on" type="button" data-copy="{MAIL}" data-ok="{t("Đã sao chép")}" data-fail="{t("Hãy chọn và sao chép email")}">{t("Sao chép email")}</button><a class="btn" href="https://github.com/KuriKosho">GitHub KuriKosho</a></div></div></div></section>''' if contact else ""
        foot = t("Các dự án được thực hiện theo nhóm. Số module chỉ tính phần ghi tên tôi là tác giả hoặc đồng tác giả.") if contact else "Vương Văn Thông"
        out = ROOT / path(lang, kind)
        out.parent.mkdir(exist_ok=True)
        out.write_text(f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t(title)}</title>
<meta name="description" content="{t(desc)}">
<meta property="og:type" content="website"><meta property="og:title" content="{t(title)}"><meta property="og:description" content="{t(desc)}"><meta property="og:image" content="{URL}assets/avatar.jpg"><meta property="og:url" content="{full(lang)}">
<link rel="canonical" href="{full(lang)}">{alt}<link rel="alternate" hreflang="x-default" href="{full(BASE)}">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONT}"><link rel="stylesheet" href="{up}assets/style.css">
</head><body>
<nav aria-label="{t("Mục chính")}"><div class="in"><a class="me" href="index.html">Vương Văn Thông</a><div class="links">{nav}</div><div class="lang" role="group" aria-label="{t("Chọn ngôn ngữ")}">{switch}</div></div></nav>
<main>
{body}
{end}</main>
<footer><div class="in">{foot}</div></footer>
<script src="{up}assets/site.js"></script>
</body></html>
''', encoding="utf-8")

    facts = '<div class="facts">' + "".join(f"<div><b>{n}</b><span>{t(s)}</span></div>" for n, s in (
        ("3+", "năm kinh nghiệm"), ("13", "dự án ERP"), ("60+", "module Odoo"))) + "</div>"
    P = {p[0]: p for p in F + M}
    P["banve"] = ("banve", "AI đọc bản vẽ", "Báo giá nội thất")
    P["reel"] = ("reel", "Reel Maker", "Dựng video AI")

    photo = f'<img class="photo" src="{up}assets/avatar.jpg" width="480" height="600" alt="{t("Ảnh chân dung Vương Văn Thông")}">'

    # Trang chủ
    rack = "".join(f'<li{" class=wide" if i == "linecraft" else ""}><a href="{prof}#{i}"><b>{t(P[i][1])}</b><span>{t(P[i][2])}</span><i></i></a></li>'
                   for i in ("linecraft moda thucpham thuysan priority noithat vattu nhua thuebao dms marketing banve reel phuman chamcong").split())
    top = "".join(f'<div><h3>{t(p[3])}</h3><p>{t(p[7])}</p><a class="link" href="{prof}#{p[0]}">{t("Xem dự án")} {t(p[1])}</a></div>' for p in F[:3])
    cvs = "".join(f'<a class="btn{" on" if c == lang else ""}" href="{up}{path(c, "cv")}" lang="{c}">{LANGS[c]["name"]}</a>' for c in LANGS)
    page("home", "Vương Văn Thông – Kỹ sư Odoo ERP", "Portfolio của Vương Văn Thông, kỹ sư phần mềm Odoo ERP: sản xuất, kho, thương mại, tích hợp hệ thống và AI.", f'''<section id="top" class="band blue"><div class="in"><div>
<div class="who">{photo}<div><h1>Vương Văn Thông</h1><p class="role">{t("Kỹ sư phần mềm Odoo ERP")}</p></div></div>
<p class="lead">{t("Tôi đưa quy trình thật của nhà máy, kho hàng và công ty thương mại vào Odoo: phân tích yêu cầu, viết module, nối thiết bị và dịch vụ bên ngoài, rồi theo hệ thống đến khi vận hành.")}</p>
<div class="act"><a class="btn on" href="cv.html">{t("Xem CV")}</a><a class="btn" href="{prof}">{t("Hồ sơ năng lực")}</a></div>
{facts}
</div><ul class="rack" aria-label="{t("Các dự án, mỗi thùng hàng là một dự án")}">{rack}</ul></div></section>
<div class="doors"><section class="dcv"><h2>{t("CV")}</h2><p>{t("Bản tóm tắt cho nhà tuyển dụng: kinh nghiệm, kỹ năng, học vấn.")}</p><div class="act">{cvs}<a class="btn" href="{cv_pdf}" download>{t("Tải PDF")}</a></div></section>
<section class="dhs"><h2>{t("Hồ sơ năng lực")}</h2><p>{t("Bản đầy đủ cho khách hàng và đối tác: năng lực, từng dự án với luồng nghiệp vụ, dòng thời gian và công nghệ.")}</p><div class="act"><a class="btn on" href="{prof}">{t("Mở hồ sơ")}</a><a class="btn" href="{profile_pdf}" download>{t("Tải PDF")}</a></div></section></div>
<section class="band"><div class="in"><h2>{t("Dự án nổi bật")}</h2><div class="caps">{top}</div></div></section>''')

    # Hồ sơ năng lực
    flow = lambda xs: f'<ol class="flow" aria-label="{t("Luồng nghiệp vụ")}">{items(xs)}</ol>'
    feat = "".join(f'''
<article id="{p[0]}" data-g="{p[4]}"><header><h3>{t(p[3])}</h3><p>{when(p)}</p></header>
<div><p>{t(p[7])}</p><ul>{items(p[8])}</ul>
{flow(p[9])}<p class="tech">{t(p[10])}</p></div></article>''' for p in F)
    more = "".join(f'<article id="{p[0]}" data-g="{p[4]}"><h3>{t(p[3])}</h3><p class="when">{when(p)}</p><p>{t(p[7])}</p></article>' for p in M)
    start, stop = 2023 * 12 + 3, 2026 * 12 + 12  # trục thời gian: 04/2023 đến 12/2026
    pct = lambda n: f"{n / (stop - start) * 100:.1f}%"

    def bar(p):
        a = p[5][0] * 12 + p[5][1] - 1
        b = p[6][0] * 12 + p[6][1] if p[6] else stop
        return (f'<li><a href="#{p[0]}">{t(p[3])}</a><span><i{"" if p[6] else " class=now"} style="left:{pct(a - start)};width:{pct(b - a)}"></i></span>'
                f"<em>{when(p)}</em></li>")
    bars = "".join(map(bar, sorted(F + M, key=lambda p: p[5], reverse=True)))
    years = "".join(f'<b style="left:{pct(y * 12 - start)}">{y}</b>' for y in (2024, 2025, 2026))
    caps = "".join(f"<div><h3>{t(a)}</h3><p>{t(b)}</p></div>" for a, b in CAPS)
    tech = "".join(f"<div><dt>{t(a)}</dt><dd>{t(b)}</dd></div>" for a, b in TECH)
    filt = "".join(f'<button type="button" id="f-{k}" data-f="{k}" aria-pressed="{str(k == "all").lower()}">{t(n)}</button>' for k, n in (
        ("all", "Tất cả"), ("sanxuat", "Sản xuất"), ("thuongmai", "Thương mại"), ("tichhop", "Tích hợp"), ("nhansu", "Nhân sự"), ("ai", "AI")))
    page("profile", "Hồ sơ năng lực – Vương Văn Thông", "Hồ sơ năng lực Odoo ERP: năng lực, 13 dự án, dòng thời gian, nghiên cứu AI và công nghệ.", f'''<section class="band blue phead"><div class="in">{photo}<h1>{t("Hồ sơ năng lực")}</h1><p class="lead">{t("Vương Văn Thông, kỹ sư phần mềm Odoo ERP. Phân tích nghiệp vụ, phát triển module, tích hợp và triển khai cho sản xuất, kho và thương mại.")}</p>
<div class="act"><a class="btn on" href="{profile_pdf}" download>{t("Tải PDF")}</a><a class="btn" href="#duan">{t("Dự án")}</a><a class="btn" href="#thoigian">{t("Thời gian")}</a><a class="btn" href="#nghiencuu">{t("Nghiên cứu")}</a><a class="btn" href="#congnghe">{t("Công nghệ")}</a></div>{facts}</div></section>
<section id="nangluc" class="band"><div class="in"><h2>{t("Năng lực")}</h2><div class="caps">{caps}</div></div></section>
<section id="duan" class="band" style="padding-top:0"><div class="in"><h2>{t("Dự án tiêu biểu")}</h2>
<div class="filt" role="group" aria-label="{t("Lọc dự án theo lĩnh vực")}">{filt}</div><div class="feat">{feat}</div><div class="more">{more}</div></div></section>
<section id="thoigian" class="band blue"><div class="in"><h2>{t("Từ chấm công năm 2023 đến sản xuất và giá thành năm 2026")}</h2><div class="ax"><div>{years}</div></div><ul class="tl">{bars}</ul><p class="key">{t("Màu cam: dự án đang tiếp tục.")}</p></div></section>
<section id="nghiencuu" class="band"><div class="in"><h2>{t("Nghiên cứu và sản phẩm riêng")}</h2><div class="own">
<div id="banve"><h3>{t("AI đọc bản vẽ và lập báo giá trên Odoo 19")}</h3>
<p>{t("Dự án nghiên cứu, nhóm hai người.")}</p>
<p>{t("Hệ thống nhận bản vẽ nội thất PDF hoặc DXF, nhận diện sản phẩm, đối chiếu với danh mục và chuẩn bị báo giá nháp. Mỗi kết quả kèm vị trí nguồn trên bản vẽ để nhân viên kiểm tra và xác nhận.")}</p>
{flow(["Bản vẽ PDF, DXF", "AI nhận diện", "Đối chiếu danh mục", "Người kiểm tra", "Báo giá Odoo"])}
<p class="tech">{t("FastAPI, Next.js, PostgreSQL và pgvector, YOLO, Docker, OWL")}</p></div>
<div><div id="reel"><h3>Reel Maker</h3><p>{t("Ứng dụng desktop biến video đã quay thành reel dọc: nhận diện lời nói ngay trên máy, AI chọn đoạn và bỏ câu vấp, tự chạy phụ đề theo từng chữ, rồi mở trên timeline để chỉnh và xuất.")}</p><p class="tech">Rust, Axum, JavaScript, WebKitGTK, Whisper, FFmpeg</p></div>
<div><h3>Odoo Barcode Scanner</h3><p>{t("Tiện ích Chrome giả lập máy quét mã vạch USB, giúp kiểm thử ứng dụng Barcode của Odoo mà không cần phần cứng. Quét bằng camera hoặc hình ảnh, tạo mã Code 128, EAN, GS1 và QR.")}</p></div>
<div><h3>SketchOn</h3><p>{t("Tiện ích Chrome để vẽ và ghi chú trực tiếp lên trang web, chụp vùng chọn, sắp xếp vào sổ tay và xuất PDF, Word, Excel.")}</p></div></div>
</div></div></section>
<section id="congnghe" class="band" style="padding-top:0"><div class="in"><h2>{t("Công nghệ và ngôn ngữ")}</h2><dl>{tech}</dl></div></section>''')

    # CV: tối đa 3 việc mỗi dự án (Linecraft 4) để bản PDF vừa một trang A4
    def job(p):
        done = p[8][:4 if p[0] == "linecraft" else 3] if p in F else [p[7]]
        return f'<article class="job"><header><h3>{t(p[3])}</h3><span>{when(p)}</span></header><ul>{items(done)}</ul></article>'
    jobs = "".join(map(job, sorted(F + M, key=lambda p: (p[6] or (9999, 1), p[5]), reverse=True)))
    skills = "".join(f"<h2>{t(a)}</h2><p>{t(b)}</p>" for a, b in TECH)
    others = "".join(f'<a class="btn" href="{up}{path(c, "cv")}" lang="{c}">{LANGS[c]["name"]}</a>' for c in LANGS if c != lang)
    page("cv", "CV Vương Văn Thông – Kỹ sư Odoo ERP", "CV của Vương Văn Thông, kỹ sư phần mềm Odoo ERP.", f'''<div class="cvbar"><a class="btn on" href="{cv_pdf}" download>{t("Tải PDF")}</a>{others}<a class="btn" href="{prof}">{t("Hồ sơ năng lực đầy đủ")}</a></div>
<div class="cv"><aside>{photo}<h1>Vương Văn Thông</h1><p class="role">{t("Kỹ sư phần mềm Odoo ERP")}</p>
<h2>{t("Liên hệ")}</h2><p><a href="mailto:{MAIL}">{MAIL}</a></p><p><a href="https://github.com/KuriKosho">github.com/KuriKosho</a></p><p><a href="{URL}{L["dir"]}">kurikosho.github.io/my_resume</a></p>
{skills}
<h2>{t("Học vấn")}</h2><p>{t("Công nghệ thông tin")}</p><p>{t("Trường Đại học Công nghệ Thông tin và Truyền thông Việt – Hàn")}</p></aside>
<div class="body"><h2>{t("Tóm tắt")}</h2><p>{t("Hơn 3 năm phát triển phần mềm gồm ERP, web, di động và ứng dụng AI. Có kinh nghiệm phân tích yêu cầu, ánh xạ quy trình vào Odoo, phát triển module, tích hợp hệ thống ngoài và hỗ trợ triển khai. Làm việc trực tiếp với khách hàng để chuyển yêu cầu nghiệp vụ thành giải pháp kỹ thuật.")}</p>
<h2>{t("Kinh nghiệm dự án")}</h2>{jobs}
<h2>{t("Nghiên cứu và sản phẩm riêng")}</h2>
<article class="job"><header><h3>{t("AI đọc bản vẽ và lập báo giá trên Odoo 19")}</h3><span>{t("Dự án nghiên cứu, nhóm hai người")}</span></header><ul><li>{t("Nhận diện sản phẩm từ bản vẽ PDF, DXF, đối chiếu danh mục và tạo báo giá nháp để người dùng xác nhận")}</li><li>FastAPI, Next.js, PostgreSQL, pgvector, YOLO</li></ul></article>
<article class="job"><header><h3>Reel Maker</h3><span>{t("Ứng dụng desktop")}</span></header><ul><li>{t("Nhận diện lời nói trên máy, AI chọn đoạn, phụ đề theo từng chữ, chỉnh trên timeline")}</li></ul></article>
<article class="job"><header><h3>Odoo Barcode Scanner, SketchOn</h3><span>{t("Tiện ích Chrome")}</span></header><ul><li>{t("Giả lập máy quét mã vạch để kiểm thử Odoo; vẽ và ghi chú trực tiếp trên trang web")}</li></ul></article>
</div></div>''', contact=False)
    return [(L["dir"] + "cv.html", L["cv_pdf"]), (L["dir"] + prof, L["profile_pdf"])]


def pdf(job):
    src, name = job
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}", "--virtual-time-budget=8000",
                        "--no-pdf-header-footer", f"--print-to-pdf={ROOT}/files/{name}", f"file://{ROOT}/{src}"],
                       check=True, stderr=subprocess.DEVNULL, timeout=60)


jobs = [j for lang in LANGS for j in build(lang)]
if missing:
    sys.exit("\n".join(f"[{c}] chưa dịch: {s}" for c, ss in missing.items() for s in sorted(ss)))
if "--pdf" in sys.argv:
    CHROME = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None) or sys.exit("Cần Chrome hoặc Chromium để xuất PDF")
    (ROOT / "files").mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(pdf, jobs))
