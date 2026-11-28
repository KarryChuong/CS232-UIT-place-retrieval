"""Phương pháp A — Đặc trưng cục bộ SIFT + kiểm tra hình học RANSAC.

Ý tưởng:
1. Mỗi ảnh -> tối đa 2000 keypoint SIFT, mỗi keypoint có descriptor 128 chiều
   mô tả hướng gradient quanh điểm đó (bất biến với tỉ lệ, xoay, khá bền với ánh sáng).
2. Ghép keypoint giữa ảnh truy vấn và từng ảnh trong tập tìm kiếm, giữ cặp khớp
   "chắc chắn" bằng Lowe ratio test (khoảng cách tốt nhất < 0.75 x tốt nhì).
3. Chạy RANSAC ước lượng ma trận cơ bản (fundamental matrix): chỉ giữ các cặp khớp
   nhất quán với cùng một phép chiếu hình học giữa hai góc chụp (inlier).
4. Điểm tương tự = số inlier. Hai ảnh chụp cùng một chỗ sẽ có nhiều inlier.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import cv2
import numpy as np

from ..io_utils import load_rgb, resize_max_side

from .. import config as C


@dataclass
class SiftFeatures:
    keypoints: tuple          # tuple[cv2.KeyPoint]
    descriptors: np.ndarray | None


@dataclass
class MatchResult:
    num_inliers: int
    num_good: int
    good_matches: list        # list[cv2.DMatch]
    inlier_mask: np.ndarray | None


class SiftMatcher:
    name = "SIFT"
    score_unit = "inliers"

    def __init__(
        self,
        max_side: int = C.SIFT_MAX_SIDE,
        n_features: int = C.SIFT_N_FEATURES,
        ratio: float = C.SIFT_RATIO,
        ransac_thresh: float = C.SIFT_RANSAC_THRESH,
        min_matches: int = C.SIFT_MIN_MATCHES,
    ):
        self.max_side = max_side
        self.ratio = ratio
        self.ransac_thresh = ransac_thresh
        self.min_matches = max(min_matches, 8)
        self.sift = cv2.SIFT_create(nfeatures=n_features)
        self.matcher = cv2.BFMatcher(cv2.NORM_L2)
        self.gallery_ids: list[str] = []
        self.gallery_feats: list[SiftFeatures] = []

    # ---------- trích đặc trưng ----------
    def load_gray(self, path: str | Path) -> np.ndarray:
        img = resize_max_side(load_rgb(path), self.max_side)
        return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2GRAY)

    def extract(self, path: str | Path) -> SiftFeatures:
        kps, desc = self.sift.detectAndCompute(self.load_gray(path), None)
        return SiftFeatures(kps, desc)

    def fit(self, gallery_ids: Sequence[str], gallery_paths: Sequence[str | Path]) -> "SiftMatcher":
        self.gallery_ids = list(gallery_ids)
        self.gallery_feats = [self.extract(p) for p in gallery_paths]
        return self

    # ---------- so khớp ----------
    def match(self, a: SiftFeatures, b: SiftFeatures) -> MatchResult:
        if a.descriptors is None or b.descriptors is None or len(a.descriptors) < 2 or len(b.descriptors) < 2:
            return MatchResult(0, 0, [], None)
        knn = self.matcher.knnMatch(a.descriptors, b.descriptors, k=2)
        good = [m for m, n in (p for p in knn if len(p) == 2) if m.distance < self.ratio * n.distance]
        if len(good) < self.min_matches:
            return MatchResult(0, len(good), good, None)
        pts_a = np.float32([a.keypoints[m.queryIdx].pt for m in good])
        pts_b = np.float32([b.keypoints[m.trainIdx].pt for m in good])
        _, mask = cv2.findFundamentalMat(pts_a, pts_b, cv2.FM_RANSAC, self.ransac_thresh, 0.99)
        if mask is None:
            return MatchResult(0, len(good), good, None)
        mask = mask.ravel().astype(bool)
        return MatchResult(int(mask.sum()), len(good), good, mask)

    def scores_from_features(self, q: SiftFeatures) -> np.ndarray:
        out = np.zeros(len(self.gallery_feats), dtype=np.float64)
        for i, g in enumerate(self.gallery_feats):
            r = self.match(q, g)
            # điểm chính = số inlier; số cặp khớp tốt chỉ dùng để phá thế hòa
            out[i] = r.num_inliers + r.num_good / 1000.0
        return out

    def scores(self, query_path: str | Path) -> np.ndarray:
        return self.scores_from_features(self.extract(query_path))

    @staticmethod
    def format_score(score: float) -> str:
        return f"{int(score)} inliers"

    # ---------- minh họa ----------
    def draw_matches(self, query_path: str | Path, gallery_path: str | Path, max_lines: int = 80) -> np.ndarray:
        """Ảnh RGB vẽ các cặp khớp inlier giữa ảnh truy vấn và một ảnh kết quả."""
        ga, gb = self.load_gray(query_path), self.load_gray(gallery_path)
        fa = SiftFeatures(*self.sift.detectAndCompute(ga, None))
        fb = SiftFeatures(*self.sift.detectAndCompute(gb, None))
        r = self.match(fa, fb)
        if r.inlier_mask is not None:
            matches = [m for m, keep in zip(r.good_matches, r.inlier_mask) if keep]
        else:
            matches = r.good_matches
        matches = sorted(matches, key=lambda m: m.distance)[:max_lines]
        ca, cb = (cv2.cvtColor(np.asarray(load_rgb(p).resize(g.shape[::-1])), cv2.COLOR_RGB2BGR)
                  for p, g in ((query_path, ga), (gallery_path, gb)))
        vis = cv2.drawMatches(
            ca, fa.keypoints, cb, fb.keypoints, matches, None,
            matchColor=(0, 255, 0), singlePointColor=None,
            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS,
        )
        return cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)
