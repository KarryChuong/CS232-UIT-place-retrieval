"""Ghép ảnh truy vấn và top-k của từng phương pháp thành một hình (dùng cho báo cáo/video)."""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

from .io_utils import load_rgb

GREEN = (46, 160, 67)
RED = (215, 58, 73)
GRAY = (150, 150, 150)

_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def _font(size: int) -> ImageFont.ImageFont:
    for p in _FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow cũ
        return ImageFont.load_default()


def _fit(img: Image.Image, w: int, h: int) -> Image.Image:
    """Thu ảnh vào khung w x h, giữ tỉ lệ, nền trắng."""
    img = img.copy()
    img.thumbnail((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), "white")
    canvas.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    return canvas


def contact_sheet(
    query_path: str | Path,
    query_label: str,
    rows: Sequence[tuple[str, Sequence[tuple[str | Path, str, bool | None]]]],
    out_path: str | Path,
    thumb_w: int = 240,
    thumb_h: int = 180,
) -> Path:
    """rows = [(tên phương pháp, [(đường dẫn ảnh, chú thích, đúng/sai/None), ...]), ...]"""
    pad, label_w, cap_h, border = 10, 110, 26, 5
    k = max((len(items) for _, items in rows), default=1)
    cell_w, cell_h = thumb_w + pad, thumb_h + cap_h + pad
    width = label_w + k * cell_w + pad
    height = (len(rows) + 1) * cell_h + pad
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    f_big, f_small = _font(18), _font(15)

    # Hàng 0: ảnh truy vấn
    draw.text((pad, pad + thumb_h // 2 - 10), "QUERY", fill="black", font=f_big)
    sheet.paste(_fit(load_rgb(query_path), thumb_w, thumb_h), (label_w, pad))
    draw.text((label_w, pad + thumb_h + 4), query_label, fill="black", font=f_small)

    # Các hàng kết quả
    for r, (name, items) in enumerate(rows, start=1):
        y = pad + r * cell_h
        draw.text((pad, y + thumb_h // 2 - 10), name, fill="black", font=f_big)
        for c, (path, caption, ok) in enumerate(items):
            x = label_w + c * cell_w
            color = GRAY if ok is None else (GREEN if ok else RED)
            draw.rectangle([x - 1, y - 1, x + thumb_w, y + thumb_h], outline=color, width=border)
            thumb = _fit(load_rgb(path), thumb_w - 2 * border, thumb_h - 2 * border)
            sheet.paste(thumb, (x + border - 1, y + border - 1))
            draw.text((x, y + thumb_h + 4), caption, fill=color, font=f_small)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)
    return out_path
