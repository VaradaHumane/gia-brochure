#!/usr/bin/env python3
"""Generate plain and poster QR codes pointing to the live GitHub Pages URL."""

from __future__ import annotations

import math
from pathlib import Path

import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont

# Live GitHub Pages URL confirmed in Step 2
URL = "https://varadahumane.github.io/gia-brochure/"

BRAND_BLUE = "#2E6DA4"
WHITE = "#FFFFFF"
BLACK = "#000000"

# A4 at 300 DPI (210 mm x 297 mm); scales proportionally to A5 (148 mm x 210 mm)
POSTER_DPI = 300
POSTER_WIDTH_PX = 2480
POSTER_HEIGHT_PX = 3508

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
    "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSansNarrow-Bold.ttf",
    "/usr/share/fonts/liberation-sans/LiberationSansNarrow-Bold.ttf",
    "/Library/Fonts/Arial Narrow Bold.ttf",
]


def build_qr_object() -> qrcode.QRCode:
    """Create and populate the QRCode instance with error correction Q and 4-module border."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_Q,
        box_size=1,
        border=4,
    )
    qr.add_data(URL)
    qr.make(fit=True)
    return qr


def generate_plain_png(qr: qrcode.QRCode, out_path: Path, min_size_px: int = 2000) -> Path:
    """Save a crisp black-on-white PNG at least min_size_px square."""
    total_modules = len(qr.modules) + 8  # includes 4-module quiet zone on both sides
    box_size = math.ceil(min_size_px / total_modules)
    qr.box_size = box_size
    img = qr.make_image(fill_color=BLACK, back_color=WHITE).convert("RGB")
    img.save(out_path, format="PNG", optimize=True)
    return out_path


def generate_plain_svg(out_path: Path) -> Path:
    """Save a vector SVG with explicit white background and black QR modules."""
    qr_svg = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_Q,
        box_size=10,
        border=4,
    )
    qr_svg.add_data(URL)
    qr_svg.make(fit=True)

    img = qr_svg.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    svg_text = img.to_string().decode("utf-8")

    # Ensure explicit white background rect and pure black path fill
    if "<rect" not in svg_text:
        svg_text = svg_text.replace(
            "><path ",
            '><rect width="100%" height="100%" fill="#FFFFFF"/><path fill="#000000" ',
            1,
        )

    out_path.write_text(svg_text, encoding="utf-8")
    return out_path


def load_condensed_bold_font(size_px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load an available condensed bold sans-serif font, or fall back cleanly."""
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.is_file():
            return ImageFont.truetype(str(path), size=size_px)

    avenir_ttc = Path("/System/Library/Fonts/Avenir Next Condensed.ttc")
    if avenir_ttc.is_file():
        return ImageFont.truetype(str(avenir_ttc), size=size_px, index=0)

    return ImageFont.load_default()


def draw_poster_shapes(width: int, height: int) -> tuple[Image.Image, tuple[int, int, int]]:
    """Draw the supersampled speech-bubble poster background and return (image, inner_panel_box)."""
    scale = 2
    sw, sh = width * scale, height * scale
    canvas = Image.new("RGB", (sw, sh), WHITE)
    draw = ImageDraw.Draw(canvas)

    cx = sw // 2

    # Outer blue speech bubble
    bubble_size = 1820 * scale
    bubble_left = cx - bubble_size // 2
    bubble_top = 340 * scale
    bubble_right = bubble_left + bubble_size
    bubble_bottom = bubble_top + bubble_size
    draw.rounded_rectangle(
        [bubble_left, bubble_top, bubble_right, bubble_bottom],
        radius=150 * scale,
        fill=BRAND_BLUE,
    )

    # Downward-pointing speech-bubble tail
    pointer_half_w = 150 * scale
    pointer_base_y = bubble_bottom - 12 * scale
    pointer_tip_y = bubble_bottom + 185 * scale
    draw.polygon(
        [
            (cx - pointer_half_w, pointer_base_y),
            (cx + pointer_half_w, pointer_base_y),
            (cx, pointer_tip_y),
        ],
        fill=BRAND_BLUE,
    )

    # Inner white rounded panel
    inset = 92 * scale
    inner_left = bubble_left + inset
    inner_top = bubble_top + inset
    inner_right = bubble_right - inset
    inner_bottom = bubble_bottom - inset
    draw.rounded_rectangle(
        [inner_left, inner_top, inner_right, inner_bottom],
        radius=96 * scale,
        fill=WHITE,
    )

    # Bottom rounded blue label rectangle
    pill_w = 1820 * scale
    pill_h = 460 * scale
    pill_left = cx - pill_w // 2
    pill_top = pointer_tip_y + 125 * scale
    pill_right = pill_left + pill_w
    pill_bottom = pill_top + pill_h
    draw.rounded_rectangle(
        [pill_left, pill_top, pill_right, pill_bottom],
        radius=96 * scale,
        fill=BRAND_BLUE,
    )

    # Fit "Scan Me for product catalogue" cleanly on two balanced lines inside the pill
    line1 = "Scan Me"
    line2 = "for product catalogue"
    max_text_w = pill_w - 180 * scale

    font1_size = 195 * scale
    font1 = load_condensed_bold_font(font1_size)
    while font1_size > 40:
        bbox1 = draw.textbbox((0, 0), line1, font=font1)
        if (bbox1[2] - bbox1[0]) <= max_text_w:
            break
        font1_size -= 6 * scale
        font1 = load_condensed_bold_font(font1_size)

    font2_size = 135 * scale
    font2 = load_condensed_bold_font(font2_size)
    while font2_size > 40:
        bbox2 = draw.textbbox((0, 0), line2, font=font2)
        if (bbox2[2] - bbox2[0]) <= max_text_w:
            break
        font2_size -= 6 * scale
        font2 = load_condensed_bold_font(font2_size)

    pill_cy = (pill_top + pill_bottom) // 2
    draw.text((cx, pill_cy - 88 * scale), line1, font=font1, fill=WHITE, anchor="mm")
    draw.text((cx, pill_cy + 92 * scale), line2, font=font2, fill=WHITE, anchor="mm")

    poster = canvas.resize((width, height), resample=Image.Resampling.LANCZOS)
    inner_center_x = width // 2
    inner_center_y = ((inner_top + inner_bottom) // 2) // scale
    inner_available_px = (inner_right - inner_left) // scale
    return poster, (inner_center_x, inner_center_y, inner_available_px)


def generate_poster(qr: qrcode.QRCode, png_path: Path, pdf_path: Path) -> None:
    """Compose the A4/A5-printable poster PNG and PDF with a sharp integer-scaled QR."""
    poster, (panel_cx, panel_cy, panel_size) = draw_poster_shapes(
        POSTER_WIDTH_PX, POSTER_HEIGHT_PX
    )

    total_modules = len(qr.modules) + 8
    max_qr_target = panel_size - 110  # keep generous white margin around the 4-module quiet zone
    box_size = max(1, max_qr_target // total_modules)
    qr.box_size = box_size
    qr_img = qr.make_image(fill_color=BLACK, back_color=WHITE).convert("RGB")

    paste_x = panel_cx - qr_img.width // 2
    paste_y = panel_cy - qr_img.height // 2
    poster.paste(qr_img, (paste_x, paste_y))

    poster.save(png_path, format="PNG", dpi=(POSTER_DPI, POSTER_DPI), optimize=True)
    poster.save(pdf_path, format="PDF", resolution=float(POSTER_DPI))


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    qr = build_qr_object()

    plain_png = generate_plain_png(qr, base_dir / "qr_plain.png", min_size_px=2000)
    plain_svg = generate_plain_svg(base_dir / "qr_plain.svg")
    poster_png = base_dir / "qr_poster.png"
    poster_pdf = base_dir / "qr_poster.pdf"
    generate_poster(qr, poster_png, poster_pdf)

    print(f"Encoded URL : {URL}")
    print(f"Generated   : {plain_png.name}, {plain_svg.name}, {poster_png.name}, {poster_pdf.name}")


if __name__ == "__main__":
    main()
