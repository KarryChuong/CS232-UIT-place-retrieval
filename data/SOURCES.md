# Nguồn ảnh

Toàn bộ 60 ảnh (50 ảnh tập tìm kiếm `gallery/` + 10 ảnh truy vấn `queries/`) do **Bùi Huy Chương - 24520230** tự chụp trong khuôn viên Trường Đại học Công nghệ Thông tin (UIT),
ĐHQG-HCM.

- Thời gian chụp: 28/11/2026 và 2/12/2026
- Thiết bị: iphone 16 pro max
- Xử lý: xoay đúng chiều, thu nhỏ cạnh dài còn 1024 px, lưu JPEG, **đã xóa EXIF/GPS**
  (script `prepare_data.py`).
- Không chụp cận mặt người; ảnh có người chỉ thấy từ xa hoặc từ phía sau.

Thông tin từng ảnh (địa điểm, thời điểm, góc chụp): xem `metadata.csv`.

## Ảnh đã qua chỉnh sửa hoặc chụp trong điều kiện đặc biệt

- **img_44** (`uit_night_trungbay.jpg`) **không phải ảnh chụp ban đêm**: đây là ảnh chụp ban ngày khu
  bảng thành tích tòa A, được chỉnh tối để mô phỏng ban đêm (các bảng có đèn nền nên ban đêm vẫn sáng
  tương tự). Vì vậy điểm số của img_44 (vd SIFT 195 inliers với q_09) không dùng để đánh giá khả năng
  xử lý ảnh đêm.
- **img_24, img_34, img_39**: chụp thật ban ngày khi **tắt đèn** trong phòng / hành lang.
- Ảnh chụp ban đêm thật (02/12/2026, 17:38–17:47): img_04, img_09, img_14, img_29, img_49.
