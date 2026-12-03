# Nhận diện vị trí trong khuôn viên UIT bằng truy hồi ảnh tương tự: So sánh đặc trưng cục bộ SIFT và đặc trưng học sâu DINOv2

**Môn học:** CS232 — Tính toán đa phương tiện
<br>**Lớp:** CS232.R11
<br>**Thành viên:** Bùi Huy Chương - **MSSV**: 24520230

## Bài toán

Một người chụp một góc bất kỳ trong trường và muốn biết đó là chỗ nào. Hệ thống nhận
**một ảnh đầu vào** và trả về 5 ảnh giống nhất trong tập 50 ảnh đã biết vị trí.

- **Tiêu chí tương tự:** hai ảnh được xem là phù hợp nếu **chụp cùng một địa điểm**
  (dù khác góc chụp, khoảng cách, thời điểm trong ngày, có người hay không).
- **Tập tìm kiếm:** 10 địa điểm × 5 ảnh = 50 ảnh (`data/gallery/`).
- **Truy vấn:** 10 ảnh chụp riêng, mỗi địa điểm 1 ảnh, không nằm trong tập tìm kiếm
  (`data/queries/`). Nếu dùng một ảnh trong tập làm truy vấn, chính ảnh đó bị loại khỏi kết quả.
- **Đánh giá:** Hit@5 = số truy vấn có ít nhất 1 ảnh đúng trong top-5 / 10.

| Mã | Địa điểm |
|---|---|
| `cong_a` | Cổng A |
| `cong_b` | Cổng B |
| `nha_xe` | Nhà xe |
| `thu_vien` | Thư viện |
| `phong_lab` | Phòng lab |
| `san_bong_ro` | Sân bóng rổ |
| `phong_hoc_b` | Phòng học tòa B |
| `hanh_lang_e` | Hành lang tòa E |
| `bang_thanh_tich_a` | Bảng thành tích tòa A |
| `khu_nghi_ngoi` | Khu nghỉ ngơi ngoài trời |

## Hai phương pháp

| | A. SIFT + RANSAC | B. DINOv2 |
|---|---|---|
| Loại đặc trưng | Cục bộ, thiết kế thủ công | Toàn cục, học sâu (ViT tự giám sát) |
| Biểu diễn | ~2000 keypoint/ảnh, mỗi điểm 128 chiều | 1 vector 384 chiều/ảnh (`dinov2-small`) |
| Điểm tương tự | Số cặp keypoint khớp còn lại sau RANSAC (inlier) | Cosine similarity |
| Kỳ vọng cao | Chi tiết riêng: biển tên, logo, bảng chữ; bền với đổi môi trường có ánh sáng khác | Bố cục chung của cảnh; tường trơn, đổi góc |
| Kỳ vọng thấp | Tường trơn ít keypoint; góc chụp đổi mạnh | Hai chỗ khác nhau nhưng cùng loại (2 cổng, phòng lab và phòng học) |

Chi tiết từng bước nằm trong docstring của `retrieval/methods/sift_matcher.py` và
`retrieval/methods/dinov2_embedder.py`.

> Repo đã có sẵn ảnh đã xử lý, `ground_truth.csv` và kết quả — có thể bỏ qua bước 1 và chạy thẳng `run_eval.py` / `app.py`.

## Cách chạy

Chạy các lệnh từ thư mục gốc của repo.

```bash
pip install -r requirements.txt

# 1. Chuẩn bị dữ liệu (chỉ làm 1 lần, chạy trên máy cá nhân được, không cần GPU)
#    - chép ảnh gốc từ điện thoại vào data/raw/ toàn bộ 60 ảnh bao gồm 50 ảnh tập tìm kiếm và 10 ảnh truy vấn
#    - điền cột `file` trong data/metadata.csv = tên file gốc tương ứng
python prepare_data.py
#    -> tạo data/gallery/, data/queries/ và data/ground_truth.csv (ID ảnh phù hợp)

# 2. Chạy so sánh hai phương pháp, lưu top-5 + Hit@5
python run_eval.py
python run_eval.py --leave-one-out   # (tùy chọn) thêm đánh giá với 50 truy vấn

# 3. Demo
python app.py            # máy cá nhân: http://127.0.0.1:7860
python app.py --share    # Colab/Kaggle: in ra link public

# 4. Đóng gói bài nộp
python make_submission.py   # -> dist/CS232-UIT-place-retrieval.zip
```

### Trên Google Colab

```python
!git clone https://github.com/KarryChuong/CS232-UIT-place-retrieval
%cd CS232-UIT-place-retrieval
!pip install -q -r requirements.txt
!python run_eval.py
!python app.py --share
```

## Kết quả

Sau khi chạy `run_eval.py`, thư mục `results/` có:

- `summary.md` — bảng 10 truy vấn: ID ảnh phù hợp, top-5 của từng phương pháp (✓/✗), Hit@5
- `sift_top5.csv`, `dinov2_top5.csv` — top-5 kèm điểm số
- `figures/q_XX.jpg` — ảnh truy vấn + top-5 của hai phương pháp (viền xanh = đúng, đỏ = sai)

| Phương pháp | Hit@5 | Ảnh đúng trong top-5 |
|---|---|---|
| SIFT + RANSAC | 9/10 | 18/50 (36%) |
| DINOv2 | 10/10 | 46/50 (92%) |

## Nhận xét một trường hợp hệ thống xử lý chưa tốt

**Truy vấn q_06 — Sân bóng rổ: SIFT 0/5 (trượt Hit@5), DINOv2 5/5.**

Top-5 của SIFT toàn ảnh sai: 3 ảnh hành lang tòa E (img_36, img_38, img_39), 1 phòng lab (img_25),
1 phòng học (img_32), mỗi ảnh chỉ 9–10 inliers. Mức này nằm trong "mức nhiễu" 8–23 inliers mà cả
các cặp ảnh không liên quan cũng đạt được (vài cặp khớp sai vẫn lọt qua RANSAC), trong khi khi hai
ảnh thật sự cùng chỗ thì số inliers thường lên hàng trăm (vd q_09 với img_41: 146; q_07 với img_33: 130). Nghĩa là SIFT **không tìm
được ảnh nào khớp thật**, thứ tự top-5 gần như ngẫu nhiên. Nguyên nhân:

- Mặt sân là mảng sơn xanh/cam trơn, gần như không có keypoint.
- Keypoint chủ yếu nằm ở tán lá cây — hình dạng lặp lại và thay đổi theo gió, ánh sáng nên khó khớp
  ổn định giữa hai lần chụp.
- Ảnh truy vấn chụp từ góc khác các ảnh trong tập.
- Các ảnh sai đều có nhiều hoa văn lặp (gạch lát caro, dãy đèn trần) nên sinh nhiều cặp khớp ngẫu
  nhiên và hay lọt vào top-5 của các truy vấn khác.

DINOv2 vẫn đúng cả 5 (cosine 0.65–0.83, kể cả ảnh sân ban đêm img_29) vì nó nhận ra bố cục chung
của cảnh — mặt sân xanh, vạch kẻ, cột rổ, hàng cây — thay vì cần từng điểm chi tiết khớp chính xác.

*Quan sát thêm:* ở q_02 (Cổng B), cả hai phương pháp đều nhầm ảnh Cổng A chụp ban đêm (img_04)
thành ảnh đúng — ban đêm hai cổng chỉ còn bố cục giống nhau, điều kiện ánh sáng lấn át đặc trưng
riêng của địa điểm.

## Kết luận

- DINOv2 ổn định hơn hẳn: 46/50 ảnh đúng trong top-5, so với 18/50 của SIFT (Hit@5 chỉ chênh
  1 truy vấn vì mỗi truy vấn có tới 5 ảnh đúng nên chỉ số này dễ đạt tối đa).
- SIFT chỉ mạnh khi cảnh có chi tiết riêng (chữ, logo) và góc chụp gần giống nhau (q_09, q_07:
  hàng chục đến hàng trăm inliers). Gặp mặt phẳng trơn, tán lá hoặc góc chụp khác nhiều thì
  điểm rơi về mức nhiễu 8–23 inliers và thứ hạng gần như ngẫu nhiên.
- Giả thuyết ban đầu "SIFT bền với đổi ánh sáng" không đúng với ảnh đêm thật: ảnh chụp đêm chỉ
  đạt 10–22 inliers, vì chụp đêm không chỉ tối hơn mà còn đổi nguồn sáng, bóng đổ và nhiễu.
- Kết quả SIFT có thể đổi chỗ vài ảnh cùng ~9–10 inliers khi chạy trên máy hoặc phiên bản OpenCV
  khác; Hit@5 và số ảnh đúng không đổi.

## Cấu trúc

```
CS232-UIT-place-retrieval/
├── prepare_data.py      # bước 1: xử lý ảnh + tạo ground truth
├── run_eval.py          # bước 2: chạy 2 phương pháp, Hit@5, hình minh họa
├── app.py               # bước 3: demo Gradio
├── make_submission.py   # đóng gói ZIP nộp bài
├── retrieval/
│   ├── config.py        # đường dẫn, mã địa điểm, tham số SIFT/DINOv2
│   ├── data.py          # đọc metadata.csv
│   ├── io_utils.py      # đọc ảnh, xoay đúng chiều, nhận diện ảnh trùng
│   ├── ground_truth.py
│   ├── evaluate.py      # top-k, loại ảnh truy vấn, Hit@5, bảng kết quả
│   ├── visualize.py     # hình truy vấn + top-5
│   └── methods/
│       ├── sift_matcher.py
│       └── dinov2_embedder.py
├── data/
│   ├── metadata.csv     # id, file gốc, địa điểm, thời điểm, ghi chú
│   ├── ground_truth.csv # ID ảnh phù hợp của từng truy vấn (tạo trước khi chạy so sánh)
│   ├── SOURCES.md       # nguồn ảnh
│   ├── raw/             # ảnh gốc (không đưa lên git)
│   ├── gallery/         # img_01.jpg … img_50.jpg
│   └── queries/         # q_01.jpg … q_10.jpg
├── results/
├── README.md
└── requirements.txt
```
