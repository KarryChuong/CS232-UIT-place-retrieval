"""Đọc metadata.csv và cung cấp danh sách ảnh tập tìm kiếm / ảnh truy vấn."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from . import config as C

REQUIRED_COLUMNS = ["id", "file", "location", "time", "note"]


def load_metadata(path: Path = C.METADATA_CSV) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy {path}")
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"metadata.csv thiếu cột: {missing}")
    for c in df.columns:
        df[c] = df[c].str.strip()
    return df


def image_path(image_id: str) -> Path:
    folder = C.QUERY_DIR if image_id.startswith(C.QUERY_PREFIX) else C.GALLERY_DIR
    return folder / f"{image_id}.jpg"


@dataclass
class PlaceDataset:
    gallery_ids: list[str]
    gallery_paths: list[Path]
    query_ids: list[str]
    query_paths: list[Path]
    location: dict[str, str]   # id -> mã địa điểm

    @classmethod
    def load(cls) -> "PlaceDataset":
        df = load_metadata()
        gal = df[df["id"].str.startswith(C.GALLERY_PREFIX)].sort_values("id")
        qry = df[df["id"].str.startswith(C.QUERY_PREFIX)].sort_values("id")
        ds = cls(
            gallery_ids=gal["id"].tolist(),
            gallery_paths=[image_path(i) for i in gal["id"]],
            query_ids=qry["id"].tolist(),
            query_paths=[image_path(i) for i in qry["id"]],
            location=dict(zip(df["id"], df["location"])),
        )
        missing = [p for p in ds.gallery_paths + ds.query_paths if not p.exists()]
        if missing:
            raise FileNotFoundError(
                f"Thiếu {len(missing)} ảnh đã xử lý (vd: {missing[0].name}). "
                "Hãy chạy: python prepare_data.py"
            )
        return ds

    def path_of(self, image_id: str) -> Path:
        return image_path(image_id)

    def location_name(self, image_id: str) -> str:
        code = self.location.get(image_id, "")
        return C.LOCATIONS.get(code, code)
