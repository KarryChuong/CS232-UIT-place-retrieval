"""Đọc và xử lý ảnh dùng chung."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

# Cho phép đọc ảnh HEIC của iPhone nếu đã cài pillow-heif.
try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:  # pragma: no cover
    pass

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".heic", ".heif"}


def load_rgb(path: str | Path) -> Image.Image:
    """Mở ảnh, xoay đúng chiều theo EXIF (ảnh điện thoại) và chuyển sang RGB."""
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


def resize_max_side(img: Image.Image, max_side: int) -> Image.Image:
    """Thu nhỏ để cạnh dài nhất <= max_side, giữ nguyên tỉ lệ. Không phóng to."""
    w, h = img.size
    scale = max_side / max(w, h)
    if scale >= 1:
        return img
    return img.resize((round(w * scale), round(h * scale)), Image.LANCZOS)


def thumbnail_signature(path: str | Path, size: int = 32) -> np.ndarray:
    """Ảnh xám 32x32 dùng để phát hiện cùng một ảnh (kể cả khi bị nén/lưu lại)."""
    img = load_rgb(path).convert("L").resize((size, size), Image.BILINEAR)
    return np.asarray(img, dtype=np.float32)


def is_same_image(sig_a: np.ndarray, sig_b: np.ndarray, tol: float = 3.0) -> bool:
    """Hai chữ ký gần như trùng nhau => cùng một ảnh.

    Hai ảnh chụp khác nhau của cùng một chỗ thường lệch > 20 (thang 0-255),
    còn cùng một ảnh bị lưu lại/nén lại chỉ lệch < 1.
    """
    return float(np.mean(np.abs(sig_a - sig_b))) < tol
