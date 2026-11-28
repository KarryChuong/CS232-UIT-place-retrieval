"""Bước 2: chạy hai phương pháp trên cùng 10 truy vấn, lưu top-5 và tính Hit@5.

Chạy:  python run_eval.py
       python run_eval.py --methods sift          # chỉ SIFT
       python run_eval.py --leave-one-out         # thêm: lấy từng ảnh
                                                                      # trong tập làm truy vấn

Kết quả trong results/:
  sift_top5.csv, dinov2_top5.csv   top-5 + điểm của từng truy vấn
  summary.md                       bảng tổng hợp dùng cho báo cáo + Hit@5
  figures/q_XX.jpg                 ảnh truy vấn + top-5 của hai phương pháp (viền xanh = đúng)
"""
from __future__ import annotations

import argparse
import time

from retrieval.evaluate import evaluate_method, hit_at_k, save_method_results, write_summary
from retrieval.ground_truth import load_ground_truth
from retrieval.visualize import contact_sheet

from retrieval import config as C
from retrieval.data import PlaceDataset
from retrieval.methods import build_method


def run(methods: list[str], dino_model: str, leave_one_out: bool, no_figures: bool) -> None:
    ds = PlaceDataset.load()
    gt = load_ground_truth(C.GROUND_TRUTH_CSV)
    k = C.TOP_K
    print(f"Tập tìm kiếm: {len(ds.gallery_ids)} ảnh | Truy vấn: {len(ds.query_ids)}")

    queries = list(zip(ds.query_ids, ds.query_paths))
    all_results, loo_results, fitted = {}, {}, {}
    for name in methods:
        kwargs = {"model_name": dino_model} if name == "dinov2" else {}
        method = build_method(name, **kwargs)
        t0 = time.time()
        method.fit(ds.gallery_ids, ds.gallery_paths)
        print(f"\n== {method.name}: đã xử lý tập tìm kiếm trong {time.time() - t0:.1f}s")
        res = evaluate_method(method.name, method.scores, queries, ds.gallery_ids, gt, k=k)
        save_method_results(res, C.RESULTS_DIR / f"{name}_top{k}.csv", k=k)
        all_results[method.name] = res
        fitted[method.name] = method
        n_hit, n = hit_at_k(res)
        print(f"   Hit@{k} {method.name} = {n_hit}/{n}")

        if leave_one_out:
            # Mỗi ảnh trong tập làm truy vấn; chính nó bị loại khỏi kết quả (evaluate_method tự loại)
            loo_gt = {
                g: {o for o in ds.gallery_ids if ds.location[o] == ds.location[g]}
                for g in ds.gallery_ids
            }
            loo_q = list(zip(ds.gallery_ids, ds.gallery_paths))
            loo = evaluate_method(method.name, method.scores, loo_q, ds.gallery_ids, loo_gt, k=k, verbose=False)
            loo_results[method.name] = loo
            n_hit, n = hit_at_k(loo)
            print(f"   [leave-one-out] Hit@{k} {method.name} = {n_hit}/{n}")

    info = {q: ds.location_name(q) for q in ds.query_ids}
    text = write_summary(all_results, C.RESULTS_DIR / "summary.md", k=k, query_info=info,
                         title="CS232 — Kết quả 10 truy vấn")
    if loo_results:
        info_loo = {g: ds.location_name(g) for g in ds.gallery_ids}
        write_summary(loo_results, C.RESULTS_DIR / "leave_one_out_summary.md", k=k, query_info=info_loo,
                      title="CS232 — Leave-one-out (mỗi ảnh trong tập làm truy vấn, đã loại chính nó)")

    if not no_figures:
        for qid, qpath in queries:
            rows = []
            for mname, res in all_results.items():
                r = next(x for x in res if x.query_id == qid)
                fmt = fitted[mname].format_score
                rows.append((mname, [
                    (ds.path_of(i), f"{i} | {fmt(s)}", h)
                    for i, s, h in zip(r.ranked_ids, r.scores, r.hits)
                ]))
            label = f"{qid} ({ds.location.get(qid, '')})"
            contact_sheet(qpath, label, rows, C.RESULTS_DIR / "figures" / f"{qid}.jpg")
        print(f"\nĐã lưu hình minh họa vào {(C.RESULTS_DIR / 'figures').relative_to(C.ROOT_DIR)}/")

    print("\n" + text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--methods", nargs="+", default=["sift", "dinov2"], choices=["sift", "dinov2"])
    ap.add_argument("--dino-model", default=C.DINO_MODEL)
    ap.add_argument("--leave-one-out", action="store_true")
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args()
    run(a.methods, a.dino_model, a.leave_one_out, a.no_figures)


if __name__ == "__main__":
    main()
