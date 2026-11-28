"""Đóng gói file ZIP nộp bài (bỏ ảnh gốc, cache, .git).

Chạy:  python make_submission.py
Kết quả: dist/CS232_uit-place-retrieval.zip
"""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {"__pycache__", ".ipynb_checkpoints", ".git", "dist", "raw", ".cache"}
SKIP_FILES = {".gitkeep", ".DS_Store"}


def main() -> None:
    if not (ROOT / "results" / "summary.md").exists():
        print("[cảnh báo] Chưa có results/summary.md — nhớ chạy run_eval.py trước khi nộp.")
    out = ROOT / "dist" / f"CS232_{ROOT.name}.zip"
    out.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if p.is_file() and not (set(rel.parts) & SKIP_DIRS) and p.name not in SKIP_FILES:
                z.write(p, (Path(ROOT.name) / rel).as_posix())
                n += 1
    print(f"Đã tạo {out.relative_to(ROOT)} ({n} file, {out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
