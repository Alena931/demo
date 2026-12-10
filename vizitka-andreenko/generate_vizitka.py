#!/usr/bin/env python3
"""Lasmart business card, 50×90 mm trim + 2 mm bleed, portrait. Front and back PDFs."""

from __future__ import annotations

import io
import shutil
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import Color
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
ART = Path("/opt/cursor/artifacts")
ICONS = ROOT / "icons"
LOCKUP = ICONS / "lasmart-lockup.png"

# Portrait: 50×90 trim, 54×94 bleed, 7 mm from bleed edge = 5 mm from trim.
TRIM_W, TRIM_H = 50.0, 90.0
BLEED = 2.0
SAFE = 5.0
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED  # 54×94

NAVY = Color(45 / 255, 45 / 255, 110 / 255)
MAGENTA = Color(132 / 255, 44 / 255, 116 / 255)
WHITE = Color(1, 1, 1)

pdfmetrics.registerFont(TTFont("Inter", "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Medium", "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Bold", "/usr/share/fonts/truetype/macos/Inter-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Semi", "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"))

PERSON = {
    "name_lines": ("Андреенко", "Анастасия"),
    "title_lines": ("Менеджер по работе", "с клиентами"),
    "email": "andreenko@lasmart.ru",
    "phone": "+7 (962) 715-48",
    "tg": "@andreenkoanastasiya",
    "web": "lasmart.ru",
    "slogan_lines": ("СТРОИМ АНАЛИТИКУ", "ДЛЯ УВЕРЕННЫХ РЕШЕНИЙ"),
    "qr": "https://lasmart.ru/",
}

_LOCKUP_SIZE = Image.open(LOCKUP).size
LOCKUP_ASPECT = _LOCKUP_SIZE[1] / _LOCKUP_SIZE[0]


def page_y_from_trim_top(trim_top_mm: float) -> float:
    """ReportLab y of a point measured down from the top of the trim box."""
    return (PAGE_H - BLEED - trim_top_mm) * mm


def draw_logo(c: canvas.Canvas, cx: float, trim_top: float, width: float) -> float:
    """Draw official lockup, top-aligned at trim_top mm. Returns height in mm."""
    height = width * LOCKUP_ASPECT
    x = cx - (width * mm) / 2
    y = page_y_from_trim_top(trim_top + height)
    c.drawImage(
        str(LOCKUP),
        x,
        y,
        width=width * mm,
        height=height * mm,
        mask="auto",
        preserveAspectRatio=True,
        anchor="sw",
    )
    return height


def qr_reader(url: str) -> ImageReader:
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=(45, 45, 110), back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)
    return ImageReader(buf)


def icon_reader(name: str) -> ImageReader:
    return ImageReader(str(ICONS / f"{name}.png"))


def contact_row(c, icon_name, text, x, baseline_y, icon_s, font, size, color):
    c.drawImage(
        icon_reader(icon_name),
        x,
        baseline_y - 0.4 * mm,
        width=icon_s,
        height=icon_s,
        mask="auto",
        preserveAspectRatio=True,
        anchor="sw",
    )
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x + icon_s + 1.6 * mm, baseline_y, text)


def draw_front(c: canvas.Canvas) -> None:
    c.setFillColor(WHITE)
    c.rect(0, 0, PAGE_W * mm, PAGE_H * mm, stroke=0, fill=1)

    cx = PAGE_W * mm / 2
    logo_w = 32.0
    logo_h = draw_logo(c, cx, trim_top=6.5, width=logo_w)

    name_top = 6.5 + logo_h + 6.0
    c.setFillColor(NAVY)
    c.setFont("Inter-Bold", 11.0)
    for i, line in enumerate(PERSON["name_lines"]):
        c.drawCentredString(cx, page_y_from_trim_top(name_top + i * 5.2), line)

    c.setFillColor(MAGENTA)
    c.setFont("Inter", 7.0)
    title_y = name_top + 5.2 * len(PERSON["name_lines"]) + 4.5
    for i, line in enumerate(PERSON["title_lines"]):
        c.drawCentredString(cx, page_y_from_trim_top(title_y + i * 3.8), line)

    contacts = [
        ("email", PERSON["email"], "Inter", 6.2),
        ("phone", PERSON["phone"], "Inter", 6.2),
        ("tg", PERSON["tg"], "Inter", 6.2),
        ("web", PERSON["web"].upper(), "Inter-Semi", 6.2),
    ]
    icon = 3.1 * mm
    text_w = max(pdfmetrics.stringWidth(t, f, s) for _, t, f, s in contacts)
    block_w = icon + 1.6 * mm + text_w
    col_x = cx - block_w / 2
    row0 = title_y + 3.8 * len(PERSON["title_lines"]) + 6.5
    pitch = 6.0
    for i, (icon_name, text, font, size) in enumerate(contacts):
        contact_row(c, icon_name, text, col_x, page_y_from_trim_top(row0 + i * pitch), icon, font, size, MAGENTA)

    c.setFillColor(MAGENTA)
    c.setFont("Inter-Semi", 5.6)
    slogan_y = 80.0
    for i, line in enumerate(PERSON["slogan_lines"]):
        c.drawCentredString(cx, page_y_from_trim_top(slogan_y + i * 3.4), line)


def draw_back(c: canvas.Canvas) -> None:
    c.setFillColor(NAVY)
    c.rect(0, 0, PAGE_W * mm, PAGE_H * mm, stroke=0, fill=1)

    cx = PAGE_W * mm / 2
    draw_logo(c, cx, trim_top=8.0, width=32.0)

    qr_s = 24.0 * mm
    qx = cx - qr_s / 2
    # Center the QR in the space under the lockup, above the caption.
    qy = (BLEED + 22.0) * mm
    pad = 1.5 * mm
    c.setFillColor(WHITE)
    c.roundRect(qx - pad, qy - pad, qr_s + 2 * pad, qr_s + 2 * pad, 1.3 * mm, stroke=0, fill=1)
    c.drawImage(qr_reader(PERSON["qr"]), qx, qy, width=qr_s, height=qr_s, mask="auto")

    c.setFillColor(WHITE)
    c.setFont("Inter-Medium", 6.2)
    c.drawCentredString(cx, (BLEED + 9.0) * mm, "lasmart.ru")


def set_print_boxes(path: Path) -> None:
    reader = PdfReader(str(path))
    writer = PdfWriter()
    page = reader.pages[0]
    w, h = PAGE_W * mm, PAGE_H * mm
    inset = BLEED * mm
    page.mediabox.lower_left = (0, 0)
    page.mediabox.upper_right = (w, h)
    page.cropbox.lower_left = (0, 0)
    page.cropbox.upper_right = (w, h)
    page.bleedbox.lower_left = (0, 0)
    page.bleedbox.upper_right = (w, h)
    page.trimbox.lower_left = (inset, inset)
    page.trimbox.upper_right = (w - inset, h - inset)
    writer.add_page(page)
    with path.open("wb") as f:
        writer.write(f)


def write_pdf(dest: Path, drawer) -> None:
    c = canvas.Canvas(str(dest), pagesize=(PAGE_W * mm, PAGE_H * mm))
    c.setTitle("Lasmart — визитка Андреенко")
    c.setAuthor("Lasmart")
    drawer(c)
    c.showPage()
    c.save()
    set_print_boxes(dest)


def raster_preview(pdf: Path, png: Path) -> None:
    import pymupdf

    doc = pymupdf.open(pdf)
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72), alpha=False)
    pix.save(str(png))


def overlay_guides(src: Path, dest: Path) -> None:
    im = Image.open(src).convert("RGBA")
    dpi = 300
    px = dpi / 25.4
    d = ImageDraw.Draw(im)
    bleed_px = BLEED * px
    trim = [bleed_px, bleed_px, (PAGE_W - BLEED) * px, (PAGE_H - BLEED) * px]
    safe = [
        (BLEED + SAFE) * px,
        (BLEED + SAFE) * px,
        (PAGE_W - BLEED - SAFE) * px,
        (PAGE_H - BLEED - SAFE) * px,
    ]
    d.rectangle(trim, outline=(0, 90, 200, 255), width=2)
    d.rectangle(safe, outline=(200, 40, 40, 255), width=2)
    im.convert("RGB").save(dest, "PNG")


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    front = ROOT / "vizitka-andreenko-front.pdf"
    back = ROOT / "vizitka-andreenko-back.pdf"
    write_pdf(front, draw_front)
    write_pdf(back, draw_back)
    raster_preview(front, ROOT / "vizitka-andreenko-front.png")
    raster_preview(back, ROOT / "vizitka-andreenko-back.png")
    overlay_guides(ROOT / "vizitka-andreenko-front.png", ROOT / "vizitka-andreenko-front-guides.png")
    overlay_guides(ROOT / "vizitka-andreenko-back.png", ROOT / "vizitka-andreenko-back-guides.png")
    shutil.copy2(front, ART / "vizitka_andreenko_licevaya.pdf")
    shutil.copy2(back, ART / "vizitka_andreenko_oborot.pdf")
    shutil.copy2(ROOT / "vizitka-andreenko-front.png", ART / "vizitka_andreenko_front_preview.png")
    shutil.copy2(ROOT / "vizitka-andreenko-back.png", ART / "vizitka_andreenko_back_preview.png")
    print("front", front)
    print("back", back)


if __name__ == "__main__":
    main()
