"""Phương pháp B — Đặc trưng học sâu DINOv2 (embedding toàn cục).

Ý tưởng:
1. DINOv2 là Vision Transformer được huấn luyện tự giám sát trên ~142 triệu ảnh,
   không cần nhãn. Ảnh được cắt thành các ô 14x14 pixel, mô hình học quan hệ giữa các ô.
2. Lấy vector token [CLS] (384 chiều với bản small) làm biểu diễn của cả ảnh,
   chuẩn hóa về độ dài 1.
3. Điểm tương tự = cosine similarity giữa hai vector (từ -1 đến 1, càng gần 1 càng giống).

Khác SIFT: DINOv2 nhìn bố cục và ngữ nghĩa của cả cảnh, không cần các điểm
chi tiết khớp chính xác, nên chịu được tường trơn / góc chụp thay đổi; nhưng dễ
nhầm hai chỗ khác nhau mà "trông cùng loại" (vd hai phòng học).
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np
import torch
from PIL import Image

from ..io_utils import load_rgb

from .. import config as C

IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
PATCH = 14


class DinoV2Embedder:
    name = "DINOv2"
    score_unit = "cosine"

    def __init__(
        self,
        model_name: str = C.DINO_MODEL,
        short_side: int = C.DINO_SHORT_SIDE,
        device: str | None = None,
        model: torch.nn.Module | None = None,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        if model is None:
            from transformers import AutoModel

            model = AutoModel.from_pretrained(model_name)
        self.model = model.eval().to(self.device)
        self.short_side = short_side
        self.gallery_ids: list[str] = []
        self.gallery_emb: np.ndarray | None = None

    def preprocess(self, path: str | Path) -> torch.Tensor:
        """Resize cạnh ngắn = 224 (giữ tỉ lệ, KHÔNG cắt mất hai bên ảnh ngang),
        cắt giữa cho chiều dài/rộng chia hết cho 14, chuẩn hóa theo ImageNet."""
        img = load_rgb(path)
        w, h = img.size
        s = self.short_side / min(w, h)
        nw, nh = max(PATCH, round(w * s)), max(PATCH, round(h * s))
        img = img.resize((nw, nh), Image.BICUBIC)
        cw, ch = nw - nw % PATCH, nh - nh % PATCH
        left, top = (nw - cw) // 2, (nh - ch) // 2
        img = img.crop((left, top, left + cw, top + ch))
        arr = (np.asarray(img, dtype=np.float32) / 255.0 - IMAGENET_MEAN) / IMAGENET_STD
        return torch.from_numpy(arr.transpose(2, 0, 1)).unsqueeze(0)

    @torch.no_grad()
    def embed(self, paths: Sequence[str | Path]) -> np.ndarray:
        vecs = []
        for p in paths:  # từng ảnh một vì ảnh có thể khác tỉ lệ
            out = self.model(pixel_values=self.preprocess(p).to(self.device))
            v = out.pooler_output if getattr(out, "pooler_output", None) is not None else out.last_hidden_state[:, 0]
            vecs.append(torch.nn.functional.normalize(v.float(), dim=-1).cpu().numpy()[0])
        return np.stack(vecs)

    def fit(self, gallery_ids: Sequence[str], gallery_paths: Sequence[str | Path]) -> "DinoV2Embedder":
        self.gallery_ids = list(gallery_ids)
        self.gallery_emb = self.embed(gallery_paths)
        return self

    def scores(self, query_path: str | Path) -> np.ndarray:
        if self.gallery_emb is None:
            raise RuntimeError("Chưa gọi fit()")
        q = self.embed([query_path])[0]
        return self.gallery_emb @ q

    @staticmethod
    def format_score(score: float) -> str:
        return f"cos {score:.3f}"
