"""Bước 1: chuẩn bị dữ liệu.

- Đọc data/metadata.csv (cột `file` = tên file gốc trong data/raw/)
- Kiểm tra dữ liệu (ID trùng, thiếu ảnh, địa điểm lạ, số ảnh mỗi địa điểm)
- Xoay đúng chiều, resize cạnh dài <= 1024px, lưu JPEG KHÔNG kèm EXIF (xóa GPS)
  vào data/gallery/img_XX.jpg và data/queries/q_XX.jpg
- Tạo data/ground_truth.csv: ảnh phù hợp = các ảnh tập tìm kiếm cùng địa điểm

Chạy:  python prepare_data.py
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter

from retrieval.ground_truth import save_ground_truth
from retrieval.io_utils import load_rgb, resize_max_side

from retrieval import config as C
from retrieval.data import image_path, load_metadata

ID_PATTERN = re.compile(rf"^({C.GALLERY_PREFIX}|{C.QUERY_PREFIX})\d+$")


def validate(df) -> list[str]:
    """Trả về danh sách lỗi nghiêm trọng; in cảnh báo cho các vấn đề nhẹ."""
    errors: list[str] = []
    dup = df["id"][df["id"].duplicated()].tolist()
    if dup:
        errors.append(f"ID bị trùng: {dup}")
    bad_ids = [i for i in df["id"] if not ID_PATTERN.match(i)]
    if bad_ids:
        errors.append(f"ID sai định dạng (cần img_XX hoặc q_XX): {bad_ids}")
    bad_loc = sorted(set(df["location"]) - set(C.LOCATIONS))
    if bad_loc:
        errors.append(f"Mã địa điểm không có trong config.LOCATIONS: {bad_loc}")

    gal = df[df["id"].str.startswith(C.GALLERY_PREFIX)]
    qry = df[df["id"].str.startswith(C.QUERY_PREFIX)]
    if len(gal) != C.EXPECTED_GALLERY:
        print(f"[cảnh báo] Tập tìm kiếm có {len(gal)} ảnh (đề yêu cầu {C.EXPECTED_GALLERY}).")
    if len(qry) != C.EXPECTED_QUERIES:
        print(f"[cảnh báo] Có {len(qry)} truy vấn (đề yêu cầu {C.EXPECTED_QUERIES}).")
    counts = Counter(gal["location"])
    for loc in C.LOCATIONS:
        if counts.get(loc, 0) == 0:
            print(f"[cảnh báo] Địa điểm '{loc}' chưa có ảnh nào trong tập tìm kiếm.")
    no_gt = [q for q, loc in zip(qry["id"], qry["location"]) if counts.get(loc, 0) == 0]
    if no_gt:
        errors.append(f"Truy vấn không có ảnh phù hợp nào trong tập tìm kiếm: {no_gt}")
    return errors


def process_images(df, overwrite: bool) -> int:
    """Copy + resize ảnh gốc. Trả về số lỗi."""
    n_err = 0
    for row in df.itertuples():
        dst = image_path(row.id)
        if not row.file:
            # Cho phép tự đặt tên sẵn ảnh trong gallery/ hoặc queries/
            if not dst.exists():
                print(f"[lỗi] {row.id}: cột `file` trống và chưa có {dst.relative_to(C.ROOT_DIR)}")
                n_err += 1
            continue
        src = C.RAW_DIR / row.file
        if not src.exists():
            print(f"[lỗi] {row.id}: không thấy ảnh gốc data/raw/{row.file}")
            n_err += 1
            continue
        if dst.exists() and not overwrite:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        img = resize_max_side(load_rgb(src), C.STORE_MAX_SIDE)
        img.save(dst, "JPEG", quality=90)  # không truyền exif => đã xóa GPS
        print(f"  {row.file} -> {dst.relative_to(C.ROOT_DIR)}  {img.size[0]}x{img.size[1]}")
    return n_err


def build_ground_truth(df) -> dict[str, list[str]]:
    gal = df[df["id"].str.startswith(C.GALLERY_PREFIX)]
    qry = df[df["id"].str.startswith(C.QUERY_PREFIX)]
    return {
        q: sorted(gal.loc[gal["location"] == loc, "id"])
        for q, loc in zip(qry["id"], qry["location"])
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--overwrite", action="store_true", help="Xử lý lại cả ảnh đã có")
    args = ap.parse_args()

    df = load_metadata()
    print(f"Đọc {len(df)} dòng từ {C.METADATA_CSV.relative_to(C.ROOT_DIR)}")
    errors = validate(df)
    if errors:
        print("\n".join(f"[lỗi] {e}" for e in errors))
        sys.exit(1)

    print("Xử lý ảnh...")
    if process_images(df, args.overwrite):
        print("Có ảnh bị lỗi, sửa metadata.csv hoặc data/raw/ rồi chạy lại.")
        sys.exit(1)

    gt = build_ground_truth(df)
    save_ground_truth(C.GROUND_TRUTH_CSV, gt)
    print(f"Đã ghi {C.GROUND_TRUTH_CSV.relative_to(C.ROOT_DIR)} ({len(gt)} truy vấn).")
    print("Xong. Bước tiếp theo: python run_eval.py")


if __name__ == "__main__":
    main()
