"""Bảng ground truth: mỗi truy vấn -> danh sách ID ảnh phù hợp.

Định dạng CSV (ghi TRƯỚC khi chạy so sánh, đúng yêu cầu đề):
    query_id,relevant_ids,num_relevant
    q_01,img_01 img_02 img_03 img_04 img_05,5
"""
from __future__ import annotations

import csv
from pathlib import Path


def save_ground_truth(path: str | Path, gt: dict[str, list[str]]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["query_id", "relevant_ids", "num_relevant"])
        for qid in sorted(gt):
            ids = sorted(gt[qid])
            writer.writerow([qid, " ".join(ids), len(ids)])


def load_ground_truth(path: str | Path) -> dict[str, set[str]]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy {path}. Hãy tạo ground truth trước khi chạy so sánh."
        )
    gt: dict[str, set[str]] = {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            gt[row["query_id"].strip()] = set(row["relevant_ids"].split())
    return gt
