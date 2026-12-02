# CS232 — Kết quả 10 truy vấn

| Truy vấn | Mô tả | ID ảnh phù hợp | SIFT top-5 | SIFT đúng/5 | SIFT Hit | DINOv2 top-5 | DINOv2 đúng/5 | DINOv2 Hit |
|---|---|---|---|---|---|---|---|---|
| q_01 | Cổng A | img_01 img_02 img_03 img_04 img_05 | img_35✗ img_04✓ img_37✗ img_16✗ img_06✗ | 1 | ✓ | img_05✓ img_01✓ img_08✗ img_02✓ img_10✗ | 3 | ✓ |
| q_02 | Cổng B | img_06 img_07 img_08 img_09 img_10 | img_49✗ img_08✓ img_10✓ img_06✓ img_04✗ | 3 | ✓ | img_10✓ img_08✓ img_07✓ img_06✓ img_04✗ | 4 | ✓ |
| q_03 | Nhà xe | img_11 img_12 img_13 img_14 img_15 | img_38✗ img_14✓ img_27✗ img_09✗ img_39✗ | 1 | ✓ | img_11✓ img_14✓ img_12✓ img_13✓ img_15✓ | 5 | ✓ |
| q_04 | Thư viện | img_16 img_17 img_18 img_19 img_20 | img_17✓ img_28✗ img_04✗ img_37✗ img_25✗ | 1 | ✓ | img_18✓ img_19✓ img_20✓ img_17✓ img_31✗ | 4 | ✓ |
| q_05 | Phòng lab | img_21 img_22 img_23 img_24 img_25 | img_45✗ img_28✗ img_23✓ img_09✗ img_17✗ | 1 | ✓ | img_25✓ img_23✓ img_21✓ img_24✓ img_22✓ | 5 | ✓ |
| q_06 | Sân bóng rổ | img_26 img_27 img_28 img_29 img_30 | img_36✗ img_38✗ img_39✗ img_25✗ img_32✗ | 0 | ✗ | img_28✓ img_27✓ img_26✓ img_30✓ img_29✓ | 5 | ✓ |
| q_07 | Phòng học tòa B | img_31 img_32 img_33 img_34 img_35 | img_33✓ img_34✓ img_32✓ img_21✗ img_24✗ | 3 | ✓ | img_33✓ img_34✓ img_32✓ img_31✓ img_35✓ | 5 | ✓ |
| q_08 | Hành lang tòa E | img_36 img_37 img_38 img_39 img_40 | img_40✓ img_37✓ img_34✗ img_23✗ img_25✗ | 2 | ✓ | img_37✓ img_40✓ img_36✓ img_39✓ img_38✓ | 5 | ✓ |
| q_09 | Bảng thành tích tòa A | img_41 img_42 img_43 img_44 img_45 | img_44✓ img_41✓ img_43✓ img_45✓ img_05✗ | 4 | ✓ | img_44✓ img_41✓ img_43✓ img_42✓ img_45✓ | 5 | ✓ |
| q_10 | Khu nghỉ ngơi ngoài trời | img_46 img_47 img_48 img_49 img_50 | img_50✓ img_38✗ img_28✗ img_49✓ img_36✗ | 2 | ✓ | img_48✓ img_50✓ img_47✓ img_46✓ img_49✓ | 5 | ✓ |

- **Hit@5 SIFT: 9/10** (90%)
- **Hit@5 DINOv2: 10/10** (100%)

✓ = ảnh đúng (cùng nhóm với truy vấn), ✗ = ảnh sai.
