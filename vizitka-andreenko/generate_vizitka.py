#!/usr/bin/env python3
"""Lasmart business card, 90×50 mm trim + 2 mm bleed. Front and back PDFs."""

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

# Tech spec: 90×50 trim, 94×54 bleed, 7 mm from bleed edge = 5 mm from trim.
TRIM_W, TRIM_H = 90.0, 50.0
BLEED = 2.0
SAFE = 5.0  # inside trim
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED  # 94×54

NAVY = Color(45 / 255, 45 / 255, 110 / 255)
NAVY_BAR = Color(46 / 255, 44 / 255, 98 / 255)
MAGENTA = Color(132 / 255, 44 / 255, 116 / 255)
WHITE = Color(1, 1, 1)
LIME = Color(142 / 255, 184 / 255, 72 / 255)
CYAN = Color(76 / 255, 144 / 255, 202 / 255)
YELLOW = Color(240 / 255, 196 / 255, 73 / 255)
MAGENTA_TILE = Color(132 / 255, 44 / 255, 116 / 255)

pdfmetrics.registerFont(TTFont("Inter", "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Medium", "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Bold", "/usr/share/fonts/truetype/macos/Inter-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Inter-Semi", "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf"))

PERSON = {
    "name": "Андреенко Анастасия",
    "title": "Менеджер по работе с клиентами",
    "email": "andreenko@lasmart.ru",
    "phone": "+7 (962) 715-48",
    "tg": "@andreenkoanastasiya",
    "web": "lasmart.ru",
    "slogan": "СТРОИМ АНАЛИТИКУ ДЛЯ УВЕРЕННЫХ РЕШЕНИЙ",
    "qr": "https://lasmart.ru/",
}


def draw_logo(c: canvas.Canvas, x: float, y: float, width: float) -> float:
    """Official lockup from the template geometry. Returns height."""
    uw, uh = 349.62, 132.88
    s = width / uw
    h = uh * s

    def box(lx, ly, lw, lh):
        # local origin is top-left of lockup; reportlab y is bottom-left
        return x + lx * s, y + h - (ly + lh) * s, lw * s, lh * s

    def rect(color, lx, ly, lw, lh):
        rx, ry, rw, rh = box(lx, ly, lw, lh)
        c.setFillColor(color)
        c.rect(rx, ry, rw, rh, stroke=0, fill=1)

    rect(YELLOW, 165.56, 0, 33.83, 33.89)
    rect(CYAN, 199.39, 0, 33.84, 33.89)
    rect(MAGENTA_TILE, 233.23, 0, 116.39, 33.89)
    rect(LIME, 0, 34.65, 34.06, 64.69)
    rect(CYAN, 0, 99.34, 34.06, 33.54)
    rect(NAVY_BAR, 34.02, 33.89, 315.60, 98.99)

    # Condensed Inter so the wordmark fills the navy bar like the template.
    c.saveState()
    c.translate(x + 31.5 * s, y + 39.0 * s)
    c.scale(0.90, 1)
    c.setFillColor(WHITE)
    c.setFont("Inter-Bold", 88 * s)
    c.drawString(0, 0, "Lasmart")
    c.restoreState()
    return h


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


def contact_row(c, icon_name, text, x, y, icon_s, font, size, color):
    c.drawImage(
        icon_reader(icon_name),
        x,
        y - 0.35 * mm,
        width=icon_s,
        height=icon_s,
        mask="auto",
        preserveAspectRatio=True,
        anchor="sw",
    )
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x + icon_s + 1.5 * mm, y, text)


def draw_front(c: canvas.Canvas) -> None:
    c.setFillColor(WHITE)
    c.rect(0, 0, PAGE_W * mm, PAGE_H * mm, stroke=0, fill=1)

    logo_w = 32 * mm
    draw_logo(c, (PAGE_W * mm - logo_w) / 2, (BLEED + 31.4) * mm, logo_w)

    cx = PAGE_W * mm / 2
    c.setFillColor(NAVY)
    c.setFont("Inter-Bold", 9.2)
    c.drawCentredString(cx, (BLEED + 26.2) * mm, PERSON["name"])

    c.setFillColor(MAGENTA)
    c.setFont("Inter", 6.3)
    c.drawCentredString(cx, (BLEED + 21.6) * mm, PERSON["title"])

    # Two-column contacts fully inside the 5 mm safe area.
    col1 = (BLEED + SAFE + 0.6) * mm
    col2 = (BLEED + 47.0) * mm
    icon = 2.7 * mm
    y1 = (BLEED + 14.5) * mm
    y2 = (BLEED + 10.1) * mm
    contact_row(c, "email", PERSON["email"], col1, y1, icon, "Inter", 6.0, MAGENTA)
    contact_row(c, "phone", PERSON["phone"], col2, y1, icon, "Inter", 6.0, MAGENTA)
    contact_row(c, "tg", PERSON["tg"], col1, y2, icon, "Inter", 6.0, MAGENTA)
    contact_row(c, "web", PERSON["web"].upper(), col2, y2, icon, "Inter-Semi", 6.0, MAGENTA)

    c.setFillColor(MAGENTA)
    c.setFont("Inter-Semi", 5.1)
    c.drawCentredString(cx, (BLEED + 5.6) * mm, PERSON["slogan"])


def draw_back(c: canvas.Canvas) -> None:
    c.setFillColor(NAVY)
    c.rect(0, 0, PAGE_W * mm, PAGE_H * mm, stroke=0, fill=1)

    logo_w = 30 * mm
    draw_logo(c, (PAGE_W * mm - logo_w) / 2, (BLEED + 33.0) * mm, logo_w)

    qr_s = 18.8 * mm
    qx = (PAGE_W * mm - qr_s) / 2
    qy = (BLEED + 9.4) * mm
    pad = 1.2 * mm
    c.setFillColor(WHITE)
    c.roundRect(qx - pad, qy - pad, qr_s + 2 * pad, qr_s + 2 * pad, 1.1 * mm, stroke=0, fill=1)
    c.drawImage(qr_reader(PERSON["qr"]), qx, qy, width=qr_s, height=qr_s, mask="auto")

    c.setFillColor(WHITE)
    c.setFont("Inter-Medium", 5.8)
    c.drawCentredString(PAGE_W * mm / 2, (BLEED + 5.5) * mm, "lasmart.ru")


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
    """Debug overlay: trim (blue) and safe (red)."""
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
