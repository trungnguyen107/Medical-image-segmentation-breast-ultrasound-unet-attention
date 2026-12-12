# Kế hoạch triển khai: Cảnh báo ảnh lạ

**Mã**: `002-ood-warning` | **Ngày**: 2026-12-12 | **Đặc tả**: [spec.md](./spec.md)

## Tóm tắt

Trong cùng lượt suy luận, lấy đặc trưng tầng đáy (trung bình + độ lệch chuẩn) và khối mã hóa sâu nhất (trung bình), 320 chiều, đo khoảng cách Mahalanobis tới thống kê của một tập ảnh tham chiếu và so với hai ngưỡng p95/p99 lấy bằng kiểm chéo. Trước đó, một bước kiểm tra theo quy tắc loại ngay ảnh màu và ảnh đồng màu. Kết quả trả trong trường `ood` của `/api/segment`, ghi vào `ket_qua.csv` khi chạy hàng loạt, và hiện thành khung cảnh báo trên giao diện. Cơ sở chọn phương án: [research.md](./research.md).

## Bối cảnh kỹ thuật

- **Ngôn ngữ**: Python 3.10+, JavaScript thuần
- **Thư viện**: PyTorch (đã có), NumPy, OpenCV; không thêm thư viện chạy. scikit-image chỉ dùng trong `ood_eval.py` để lấy ảnh tự nhiên, nhập có điều kiện.
- **Lưu trữ**: tệp `weights/<thư mục>/<mô hình>.ood.npz` cạnh tệp trọng số; danh sách ảnh tham chiếu trong `results/ood_split.json`.
- **Kiểm thử**: pytest; `tests/test_ood.py` (đơn vị) và ca API trong cùng tệp, dùng CSDL tạm như `tests/test_api.py`.
- **Nền tảng**: Windows / Linux / macOS, CPU 2 nhân, offline.
- **Hiệu năng**: thêm ≤ 5 ms mỗi ảnh (SC-03).
- **Phạm vi**: 5 tệp thống kê (M1–M4, M4-MIX), khoảng 1 MB mỗi tệp.

## Kiểm tra hiến chương

| Nguyên tắc | Kết quả | Ghi chú |
| --- | --- | --- |
| I. Đặc tả là nguồn sự thật | Đạt | spec.md viết trước, mục Làm rõ đã đóng hết |
| II. Kiểm thử trước | Đạt | tasks.md xếp T005–T010 (viết test) trước T011–T018 (viết mã) |
| III. Trung thực khoa học | Đạt | tập tham chiếu và tập đánh giá tách theo bệnh nhân; trọng số mô hình không đổi nên Dice đã báo cáo giữ nguyên; hạn chế ghi trong research.md |
| IV. Offline và riêng tư | Đạt | không gọi mạng; không lưu ảnh mới |
| V. An toàn khi dùng | Đạt | đây chính là mục đích của tính năng |
| VI. Nhẹ và đơn giản | Đạt | Ledoit–Wolf tự viết, không thêm scikit-learn; không cần lượt suy luận thứ hai |
| VII. Tái lập | Đạt | `python ood.py build` và `python ood_eval.py` với hạt cố định |

## Cấu trúc

### Tài liệu

```text
specs/002-ood-warning/
├── spec.md          # cái gì và vì sao
├── research.md      # so sánh 4 phương án
├── plan.md          # tệp này
├── data-model.md    # thống kê tham chiếu, kết quả khác lạ
├── contracts/
│   └── segment-ood.md   # trường mới của /api/segment và cột mới của ket_qua.csv
├── quickstart.md    # lệnh dựng thống kê, chạy đánh giá, kiểm tra tay
└── tasks.md         # danh sách việc
```

### Mã nguồn

```text
ood.py              # mới: kiểm tra đầu vào, Ledoit–Wolf, dựng/đọc thống kê, đánh giá một ảnh; CLI build
ood_eval.py         # mới: đo SC-01…SC-04, ghi results/ood_results.json
app.py              # sửa: decode_upload ghi tỉ lệ điểm ảnh màu; infer lấy đặc trưng; /api/segment, /api/batch trả ood
static/app.js       # sửa: khung cảnh báo cạnh mức tin cậy và trên phiếu kết quả
static/style.css    # sửa: kiểu .ood-warn
weights/final/M1–M4.ood.npz, weights/real/M4-MIX.ood.npz   # mới
results/ood_split.json, results/ood_results.json             # mới
tests/test_ood.py   # mới
```

**Quyết định cấu trúc**: một mô-đun `ood.py` có hàm thuần (nhận mảng, trả dict) để kiểm thử không cần Flask; `app.py` chỉ nối dây.

## Luồng xử lý một ảnh

1. `decode_upload` đọc ảnh gốc (giữ kênh màu), tính tỉ lệ điểm ảnh bão hòa màu rồi chuyển sang xám.
2. `ood.input_check` → `color` / `flat` / không có gì.
3. `infer` chạy mô hình như cũ; móc (hook) ở tầng đáy và khối mã hóa sâu nhất giữ đặc trưng của lượt suy luận đầu (không phải lượt lật ngang của TTA).
4. `ood.assess(model_id, đặc trưng, kết quả bước 2)` → dict `ood`.
5. `/api/segment` trả `ood`; `/api/batch` ghi `muc_khac_la`, `diem_khac_la`.

## Theo dõi độ phức tạp

Không có vi phạm hiến chương.
