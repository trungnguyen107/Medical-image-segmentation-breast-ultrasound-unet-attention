# Nghiên cứu (giai đoạn 0): chọn cách đo "ảnh lạ"

**Tính năng**: [spec.md](./spec.md) | **Ngày**: 2026-12-12

Mục tiêu là chọn một điểm khác lạ tính được trong cùng lượt suy luận, không cần dữ liệu huấn luyện và không thêm thư viện. Thử nhanh trên M4-MIX với 456 ảnh thật đang có trên máy (363 BUS-BRA, 51 BrEaST, 42 STU).

## Dữ liệu thử

| Nhóm | Số ảnh | Vai trò |
| --- | --- | --- |
| Tham chiếu: BUS-BRA + BrEaST, nửa bệnh nhân theo băm MD5 | 223 | ước lượng phân bố đặc trưng và ngưỡng |
| Đánh giá trong miền: nửa còn lại + 42 ảnh STU | 233 | đo tỉ lệ báo nhầm |
| Ảnh tự nhiên (scikit-image: camera, coffee, …) và mảnh cắt | 46 | không phải siêu âm |
| Nhiễu đều, nhiễu Gauss, ảnh đồng màu | 15 | không phải siêu âm |
| Ảnh siêu âm mô phỏng miền A và B | 40 | siêu âm nhưng khác miền |
| Ảnh đánh giá bị biến đổi: đảo sáng tối, xoay 90°, lật dọc, làm mờ, làm tối | 5 × 233 | ảnh "hơi lạ" để xem cảnh báo có trùng chỗ mô hình sai không |

Dice của M4-MIX trên ảnh biến đổi: đảo sáng tối 0,069; xoay 90° 0,457; lật dọc 0,756; làm tối 0,785; làm mờ 0,812 (ảnh gốc 0,843).

## Phương án đã thử

Đặc trưng lấy ở tầng đáy (sau CBAM), 256 kênh: trung bình theo không gian (256 chiều) hoặc trung bình + độ lệch chuẩn (512 chiều). Hai cách đo khoảng cách: Mahalanobis với ma trận hiệp phương sai co rút Ledoit–Wolf, và khoảng cách cosin trung bình tới 5 láng giềng gần nhất (kNN). Ngưỡng p95/p99 tính trên điểm kiểm chéo 5 phần của tập tham chiếu.

| Phương án | Báo nhầm ở p95 | Báo nhầm ở p99 | Ảnh tự nhiên bị gắn "lạ" | Nhiễu | Mô phỏng | Đảo sáng tối | Xoay 90° |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Trung bình, Mahalanobis | 7,7% | 2,6% | 98% | 100% | 85% | 29% | 71% |
| Trung bình, kNN | 3,9% | 0,4% | 67% | 100% | 50% | 10% | 45% |
| **Trung bình + độ lệch chuẩn, Mahalanobis** | 9,4% | 3,0% | **100%** | **100%** | **100%** | **55%** | **97%** |
| Trung bình + độ lệch chuẩn, kNN | 4,3% | 0,9% | 98% | 100% | 100% | 34% | 94% |

Phát hiện phụ: nếu tính ngưỡng ngay trên các điểm đã dùng để ước lượng hiệp phương sai (không kiểm chéo), tỉ lệ báo nhầm trên ảnh mới lên tới 36–68%. Vì vậy FR-35 bắt buộc kiểm chéo.

## Quyết định

- **Chọn**: đặc trưng trung bình + độ lệch chuẩn ở tầng đáy (512 chiều), khoảng cách Mahalanobis co rút Ledoit–Wolf, ngưỡng p95 → `borderline`, p99 → `out` trên điểm kiểm chéo 5 phần.
- **Lý do**: phát hiện ảnh không phải siêu âm tốt nhất (100%) và bắt được nhiều nhất các ảnh làm mô hình sai nặng (xoay 90°, đảo sáng tối), trong khi báo nhầm mức `out` vẫn dưới 5%.
- **Không chọn kNN**: báo nhầm thấp hơn nhưng bỏ sót một phần ba ảnh tự nhiên khi chỉ dùng trung bình, và phải mang theo toàn bộ đặc trưng tham chiếu.
- **Ledoit–Wolf tự viết bằng NumPy** (khoảng 15 dòng) thay vì thêm scikit-learn, theo nguyên tắc VI của hiến chương; kết quả được kiểm thử khớp với scikit-learn khi máy có sẵn thư viện này.
- **Thêm kiểm tra đầu vào theo quy tắc** cho ảnh màu và ảnh đồng màu (FR-33): rẻ, xác định, và đúng cả với mô hình chưa có thống kê. Cả 456 ảnh siêu âm thật đều có 0% điểm ảnh bão hòa màu; ảnh chụp màu của scikit-image có 39–86%.

## Hạn chế đã biết

- Ảnh đảo sáng tối chỉ bị gắn `out` ở khoảng một nửa số trường hợp, dù mô hình sai gần như hoàn toàn trên loại ảnh này.
- Ảnh bị làm mờ hoặc làm tối ít khi bị gắn cờ; mô hình cũng vẫn làm tốt trên các ảnh này (Dice 0,79–0,81), nên đây không phải lỗi bỏ sót nghiêm trọng.
- Tập tham chiếu chỉ có 223 ảnh cho 512 chiều; co rút Ledoit–Wolf là bắt buộc. Khi có thêm dữ liệu, dựng lại bằng một lệnh (FR-35).
