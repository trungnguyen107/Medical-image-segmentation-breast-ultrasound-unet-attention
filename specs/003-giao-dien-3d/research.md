# Nghiên cứu: Mô hình 3D và hoàn thiện giao diện

**Mã**: `003-giao-dien-3d` | **Ngày**: 2027-01-01 | **Đặc tả**: [spec.md](./spec.md)

Mọi số trong tệp này in ra bằng `python viz3d.py research` (ghi `results/ood_map_research.json`) hoặc bằng các ca kiểm thử nêu tên. Mã thử nghiệm nằm trong kho (`viz3d.research`), theo nguyên tắc VII.

## Quyết định 1 – Thư viện 3D

- **Chọn**: dùng lại three.js đã đóng gói trong `static/vendor/` (đang dùng cho bề mặt xác suất).
- **Lý do**: không thêm thư viện (nguyên tắc VI), đã chạy offline, đã có bộ điều khiển xoay.
- **Đã cân nhắc**: tự viết bằng Canvas 2D chiếu phối cảnh (không có đổ bóng, chọn khối bằng chuột phải tự viết); WebGL thuần (quá nhiều mã cho cùng kết quả).

## Quyết định 2 – Kích thước khối trong kiến trúc 3D

- **Chọn**: đọc kích thước đầu ra và số tham số của từng tầng bằng móc forward trong một lượt chạy thử trên ảnh rỗng (`viz3d.arch`). Cạnh mặt trước của khối = 0,32 + 0,6·log₂(cạnh ảnh)/7, chiều sâu = 0,05 + 0,075·log₂(số kênh) (đơn vị cảnh 3D).
- **Lý do**: hình kiến trúc tĩnh cũ vẽ số kênh của cấu hình 256×256 (64…1024), trong khi trọng số đi kèm dùng 96×96 với 8…128 kênh. Đọc từ mô hình thì không thể lệch. Thang logarit giữ được thứ tự kích thước, và khối nhỏ nhất (6×6×128) vẫn nhìn thấy cạnh khối lớn nhất (96×96×8).
- **Kiểm chứng**: với M4, tổng tham số 23 tầng = 499 335 = số tham số mô hình; với M1 = 486 409. Kích thước khối mã hóa khớp `models.trace` (ca `test_arch_matches_trace`).

## Quyết định 3 – Phép chiếu của bản đồ ảnh lạ

Bán kính luôn là điểm khác lạ (đổi thang đơn điệu), nên chỉ cần chọn cách lấy **hướng**. Hai phương án, đo trên M4-MIX với 223 ảnh tham chiếu và 233 ảnh đánh giá:

| Phép chiếu hướng | Phương sai giữ ở 3 thành phần | Độ tụ hướng: tham chiếu | BUS-BRA | BrEaST | STU |
| --- | --- | --- | --- | --- | --- |
| PCA trên đặc trưng đã làm trắng (nhân Cholesky của ma trận chính xác) | 3,4% | 0,079 | 0,135 | 0,408 | 0,385 |
| **PCA trên đặc trưng chuẩn hóa từng chiều (chọn)** | **63,0%** | 0,171 | 0,204 | 0,254 | **0,418** |

Độ tụ hướng là độ dài véc-tơ trung bình của các hướng đơn vị trong một nhóm: 0 là rải đều mọi hướng, 1 là cùng một hướng.

- **Chọn**: PCA trên đặc trưng chuẩn hóa từng chiều.
- **Lý do**: sau khi làm trắng, mọi hướng gần như ngang nhau (3 thành phần chỉ giữ 3,4% phương sai) nên các điểm rải như quả cầu ngẫu nhiên và hướng không nói gì. Chuẩn hóa từng chiều giữ 63% phương sai, và ảnh của bệnh viện khác (STU) tụ về một phía rõ nhất (0,418), đúng thứ người xem cần thấy: ảnh khác nguồn lệch về một hướng chung.
- **Hạn chế**: khoảng cách thật là Mahalanobis trong 320 chiều; hai điểm gần nhau trên màn hình không chắc gần nhau trong không gian đặc trưng. Giao diện ghi rõ "chỉ khoảng cách tới tâm có ý nghĩa" (FR-42).
- **Tái lập**: đặc trưng trích lại cho ra đúng các điểm kiểm chéo đã lưu trong thống kê của đặc tả 002 (`reproduces_reference: true`).

## Quyết định 4 – Thang bán kính

- **Chọn**: r = s/t99 khi s ≤ t99; r = 1 + ln(s/t99) khi s > t99; dừng ở r = 2,6 (s ≈ 5·t99) và ghi "vượt rìa".
- **Lý do**: ảnh nhiễu có điểm khác lạ gấp hàng chục lần ngưỡng; thang tuyến tính sẽ dồn mọi ảnh siêu âm vào một chấm ở tâm. Hàm đồng biến chặt và có r = 1 đúng tại ngưỡng lạ, nên trong/ngoài mặt cầu lạ tương đương với mức lạ (FR-41, SC-02@003).

## Quyết định 5 – Điểm của ảnh tham chiếu

- **Chọn**: điểm kiểm chéo 5 phần (cùng điểm dùng để đặt ngưỡng ở đặc tả 002), giữ thứ tự ảnh.
- **Lý do**: điểm tính bằng thống kê đầy đủ luôn nhỏ hơn vì ảnh đã góp phần vào chính thống kê đó; vẽ bằng điểm ấy thì gần như mọi ảnh tham chiếu nằm sát tâm, trông lạc quan hơn thực tế.

## Quyết định 6 – Ảnh đánh giá đưa lên bản đồ

- M4-MIX: 191 ảnh cùng nguồn chưa dùng hiệu chỉnh (BUS-BRA + BrEaST, nửa bệnh nhân còn lại) và 42 ảnh STU, đúng tập đánh giá của đặc tả 002.
- M1–M4: 60 ảnh đầu của tập kiểm tra mô phỏng miền A (hạt 90 000…) và 60 ảnh đầu của tập thiết bị khác miền B (hạt 130 000…), không trùng 200 ảnh tham chiếu (hạt 900 000…).
- Dữ liệu bản đồ chỉ lưu tọa độ và điểm số, không lưu ảnh.
