"""Bước 3: giao diện demo (Gradio) — chọn/tải ảnh, xem top-5 của SIFT và DINOv2 cạnh nhau.

Chạy:  python app.py            # mở http://127.0.0.1:7860
       python app.py --share    # trên Colab/Kaggle: tạo link public
"""
from __future__ import annotations

import argparse

import gradio as gr

from retrieval.evaluate import top_k
from retrieval.io_utils import is_same_image, thumbnail_signature

from retrieval import config as C
from retrieval.data import PlaceDataset
from retrieval.methods import build_method

SEP = " — "


def build_demo(ds: PlaceDataset, methods: list) -> gr.Blocks:
    gallery_set = set(ds.gallery_ids)
    # chữ ký của mọi ảnh đã biết (tập tìm kiếm + truy vấn) để nhận ra ảnh tải lên là ảnh nào
    all_ids = ds.gallery_ids + ds.query_ids
    sigs = {i: thumbnail_signature(p) for i, p in zip(all_ids, ds.gallery_paths + ds.query_paths)}
    choices = [f"{i}{SEP}{ds.location_name(i)}" for i in ds.query_ids + ds.gallery_ids]

    def find_duplicate(path: str) -> str | None:
        """Ảnh tải lên có trùng một ảnh đã biết không? (trùng ảnh trong tập => sẽ bị loại)"""
        s = thumbnail_signature(path)
        return next((g for g, sg in sigs.items() if is_same_image(s, sg)), None)

    def search(choice: str | None, upload: str | None):
        if upload:
            qpath, qid = upload, find_duplicate(upload)
        elif choice:
            qid = choice.split(SEP)[0]
            qpath = str(ds.path_of(qid))
        else:
            raise gr.Error("Chọn một ảnh có sẵn hoặc tải ảnh lên.")

        exclude = [qid] if qid in gallery_set else []
        true_loc = ds.location.get(qid) if qid else None
        outs, notes, sift_top1 = [], [], None
        for m in methods:
            ids, scores = top_k(ds.gallery_ids, m.scores(qpath), k=C.TOP_K, exclude=exclude)
            items, n_ok = [], 0
            for rank, (gid, sc) in enumerate(zip(ids, scores), start=1):
                mark = ""
                if true_loc:
                    ok = ds.location[gid] == true_loc
                    n_ok += ok
                    mark = " ✓" if ok else " ✗"
                items.append((str(ds.path_of(gid)), f"{rank}. {gid} · {ds.location_name(gid)} · {m.format_score(sc)}{mark}"))
            outs.append(items)
            if true_loc:
                notes.append(f"- **{m.name}**: {n_ok}/{C.TOP_K} ảnh đúng → Hit@{C.TOP_K} = {'✓' if n_ok else '✗'}")
            if m.name == "SIFT" and ids:
                sift_top1 = m.draw_matches(qpath, ds.path_of(ids[0]))

        head = []
        if qid:
            head.append(f"**Truy vấn:** `{qid}` — địa điểm thật: **{ds.location_name(qid)}**")
        else:
            head.append("**Truy vấn:** ảnh mới tải lên (chưa có nhãn địa điểm)")
        if exclude:
            head.append(f"Ảnh truy vấn `{qid}` có trong tập tìm kiếm nên đã được **loại khỏi kết quả**.")
        md = "\n\n".join(head + (["\n".join(notes)] if notes else []))
        return (qpath, md, *outs, sift_top1)

    with gr.Blocks(title="CS232 — Truy hồi ảnh địa điểm UIT") as demo:
        gr.Markdown(
            "# Nhận diện vị trí trong khuôn viên UIT bằng truy hồi ảnh tương tự\n"
            "So sánh **đặc trưng cục bộ SIFT** (điểm = số cặp keypoint khớp sau RANSAC) và "
            "**đặc trưng học sâu DINOv2** (điểm = cosine similarity)."
        )
        with gr.Row():
            with gr.Column(scale=1):
                choice = gr.Dropdown(choices=choices, label="Chọn ảnh có sẵn (q_ = truy vấn, img_ = trong tập)")
                upload = gr.Image(type="filepath", label="…hoặc tải ảnh mới lên (ưu tiên nếu có)")
                btn = gr.Button("Tìm ảnh tương tự", variant="primary")
            with gr.Column(scale=1):
                q_view = gr.Image(label="Ảnh truy vấn", interactive=False)
                info = gr.Markdown()
        galleries = [
            gr.Gallery(label=f"{m.name} — top {C.TOP_K}", columns=C.TOP_K, height=260, object_fit="contain")
            for m in methods
        ]
        match_view = gr.Image(label="SIFT: các cặp keypoint khớp (inlier) với kết quả top-1", interactive=False)
        btn.click(search, [choice, upload], [q_view, info, *galleries, match_view])
    return demo


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--share", action="store_true", help="Tạo link public (dùng trên Colab/Kaggle)")
    ap.add_argument("--dino-model", default=C.DINO_MODEL)
    ap.add_argument("--port", type=int, default=7860)
    a = ap.parse_args()

    ds = PlaceDataset.load()
    print("Đang xử lý tập tìm kiếm...")
    methods = [
        build_method("sift").fit(ds.gallery_ids, ds.gallery_paths),
        build_method("dinov2", model_name=a.dino_model).fit(ds.gallery_ids, ds.gallery_paths),
    ]
    build_demo(ds, methods).launch(share=a.share, server_port=a.port)


if __name__ == "__main__":
    main()
