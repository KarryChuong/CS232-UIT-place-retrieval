"""Hai cách biểu diễn ảnh được so sánh."""
from .sift_matcher import SiftMatcher


def build_method(name: str, **kwargs):
    name = name.lower()
    if name == "sift":
        return SiftMatcher(**kwargs)
    if name == "dinov2":
        from .dinov2_embedder import DinoV2Embedder  # import muộn: torch nặng

        return DinoV2Embedder(**kwargs)
    raise ValueError(f"Phương pháp không hỗ trợ: {name}")


__all__ = ["SiftMatcher", "build_method"]
