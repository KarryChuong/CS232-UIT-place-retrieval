"""Truy hồi ảnh địa điểm trong khuôn viên UIT: SIFT + RANSAC và DINOv2.

- config:       đường dẫn, mã địa điểm, tham số
- data:         đọc metadata.csv, danh sách ảnh tập tìm kiếm / truy vấn
- io_utils:     đọc ảnh (xoay đúng chiều theo EXIF), resize, nhận diện ảnh trùng
- ground_truth: đọc/ghi bảng ID ảnh phù hợp của từng truy vấn
- evaluate:     xếp hạng top-k, loại ảnh truy vấn, tính Hit@k, xuất bảng kết quả
- visualize:    ghép ảnh truy vấn + top-k của từng phương pháp thành một hình
- methods/:     hai phương pháp được so sánh
"""
