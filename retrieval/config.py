"""Cấu hình chung: đường dẫn, mã địa điểm, tham số hai phương pháp."""
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent   # thư mục gốc của repo
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"            # ảnh gốc từ điện thoại (không đưa lên git)
GALLERY_DIR = DATA_DIR / "gallery"    # 50 ảnh tập tìm kiếm: img_01.jpg ... img_50.jpg
QUERY_DIR = DATA_DIR / "queries"      # 10 ảnh truy vấn: q_01.jpg ... q_10.jpg
METADATA_CSV = DATA_DIR / "metadata.csv"
GROUND_TRUTH_CSV = DATA_DIR / "ground_truth.csv"
RESULTS_DIR = ROOT_DIR / "results"

STORE_MAX_SIDE = 1024   # cạnh dài tối đa khi lưu ảnh đã xử lý
TOP_K = 5

GALLERY_PREFIX = "img_"
QUERY_PREFIX = "q_"
EXPECTED_GALLERY = 50
EXPECTED_QUERIES = 10

# Mã 10 địa điểm (cột `location` trong metadata.csv)
LOCATIONS = {
    "cong_a": "Cổng A",
    "cong_b": "Cổng B",
    "nha_xe": "Nhà xe",
    "thu_vien": "Thư viện",
    "phong_lab": "Phòng lab",
    "san_bong_ro": "Sân bóng rổ",
    "phong_hoc_b": "Phòng học tòa B",
    "hanh_lang_e": "Hành lang tòa E",
    "bang_thanh_tich_a": "Bảng thành tích tòa A",
    "khu_nghi_ngoi": "Khu nghỉ ngơi ngoài trời",
}

# Phương pháp A: SIFT
SIFT_MAX_SIDE = 800        # resize trước khi trích đặc trưng (nhanh hơn, ổn định hơn)
SIFT_N_FEATURES = 2000     # số keypoint tối đa mỗi ảnh
SIFT_RATIO = 0.75          # ngưỡng Lowe ratio test
SIFT_RANSAC_THRESH = 3.0   # ngưỡng (pixel) của RANSAC khi ước lượng ma trận cơ bản
SIFT_MIN_MATCHES = 8       # cần >= 8 cặp khớp mới chạy được RANSAC

# Phương pháp B: DINOv2
DINO_MODEL = "facebook/dinov2-small"   # có thể đổi sang facebook/dinov2-base
DINO_SHORT_SIDE = 224
