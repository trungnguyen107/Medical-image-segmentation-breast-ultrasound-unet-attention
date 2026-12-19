# Nghiên cứu (giai đoạn 0): chọn cách đo "ảnh lạ"

**Tính năng**: [spec.md](./spec.md) | **Ngày**: 2026-12-12

Mục tiêu là chọn một điểm khác lạ tính được trong cùng lượt suy luận, không cần dữ liệu huấn luyện và không thêm thư viện. Thử trên M4-MIX với 456 ảnh thật có trong gói phần mềm (363 BUS-BRA, 51 BrEaST, 42 STU). Tái lập: `python ood_eval.py --compare`.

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

Ba bộ đặc trưng (M4-MIX dùng base = 8): trung bình theo không gian ở tầng đáy (128 chiều); thêm độ lệch chuẩn (256 chiều); thêm trung bình của khối mã hóa sâu nhất (320 chiều). Bảng dưới do `python ood_eval.py --compare` sinh ra (`results/ood_compare.json`), trên đúng tập tham chiếu và tập đánh giá của bản cuối (223 và 233 ảnh). Hai cách đo khoảng cách: Mahalanobis với ma trận hiệp phương sai co rút Ledoit–Wolf, và khoảng cách cosin trung bình tới 5 láng giềng gần nhất (kNN). Ngưỡng p95/p99 tính trên điểm kiểm chéo 5 phần của tập tham chiếu. Các cột ảnh lạ là tỉ lệ bị gắn mức "lạ" (vượt p99).

| Đặc trưng | Số chiều | Khoảng cách | Báo nhầm p95 | Báo nhầm p99 | Ảnh tự nhiên | Nhiễu | Mô phỏng | Đảo sáng tối | Xoay 90° | Dice ảnh bị gắn cờ / không |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Đáy: trung bình | 128 | Mahalanobis | 6,0% | 1,3% | 93% | 100% | 78% | 23% | 67% | 0,730 / 0,850 |
| Đáy: trung bình | 128 | kNN | 4,7% | 0,9% | 87% | 100% | 70% | 21% | 70% | 0,624 / 0,854 |
| Đáy: trung bình + độ lệch chuẩn | 256 | Mahalanobis | 8,6% | 2,6% | 98% | 100% | 78% | 27% | 70% | 0,771 / 0,850 |
| Đáy: trung bình + độ lệch chuẩn | 256 | kNN | 4,3% | 0,4% | 78% | 100% | 68% | 20% | 64% | 0,599 / 0,854 |
| **Đáy + khối mã hóa sâu nhất** | 320 | **Mahalanobis** | 10,3% | 2,1% | 100% | 100% | 100% | 41% | 94% | 0,801 / 0,848 |
| Đáy + khối mã hóa sâu nhất | 320 | kNN | 6,0% | 0,9% | 98% | 100% | 100% | 29% | 93% | 0,760 / 0,848 |

Phát hiện phụ: nếu tính ngưỡng p99 ngay trên các điểm đã dùng để ước lượng hiệp phương sai (không kiểm chéo), tỉ lệ báo nhầm trên ảnh mới lên 12–68% tùy bộ đặc trưng (68% với bộ 320 chiều đã chọn), thay vì 1–3%. Vì vậy FR-35 bắt buộc kiểm chéo.

Ghi chú quy trình: bản nháp đầu của bảng này chạy bằng một tệp thử nghiệm nằm ngoài kho mã và gán nhầm nhãn bộ đặc trưng (cắt vector theo chỉ số 256/512 trong khi số kênh tầng đáy là 128). Lỗi lộ ra khi bước dựng thống kê in `dim=256`. Lần rà soát quy trình ngày 2026-12-19 (xem `specs/audit-2026-12-19.md`) chuyển phép so sánh vào `ood_eval.py --compare`, thêm kiểm tra số chiều bằng `assert`, và thay bảng bằng số liệu tái lập được. Kết luận chọn phương án không đổi.

## Quyết định

- **Chọn**: trung bình + độ lệch chuẩn ở tầng đáy nối với trung bình của khối mã hóa sâu nhất (320 chiều), khoảng cách Mahalanobis co rút Ledoit–Wolf, ngưỡng p95 → `borderline`, p99 → `out` trên điểm kiểm chéo 5 phần.
- **Lý do**: phát hiện ảnh không phải siêu âm tốt nhất (100%) và bắt được nhiều nhất các ảnh làm mô hình sai nặng (xoay 90° 94%, đảo sáng tối 41%), trong khi báo nhầm mức `out` vẫn dưới 5%.
- **Đánh đổi chấp nhận**: trên ảnh trong miền, cờ của phương án này ít phân biệt ảnh khó hơn (Dice 0,801 so với 0,848) so với phương án chỉ dùng tầng đáy (0,771 so với 0,850), và báo nhầm ở p95 cao hơn (10,3%). Ưu tiên bắt ảnh làm mô hình hỏng hẳn, vì đó là rủi ro lớn nhất.
- **Không chọn kNN**: báo nhầm thấp hơn nhưng bỏ sót nhiều ảnh lạ hơn (đảo sáng tối 29% so với 41%) và phải mang theo toàn bộ đặc trưng tham chiếu.
- **Ledoit–Wolf tự viết bằng NumPy** (khoảng 15 dòng) thay vì thêm scikit-learn, theo nguyên tắc VI của hiến chương; kết quả được kiểm thử khớp với scikit-learn khi máy có sẵn thư viện này.
- **Thêm kiểm tra đầu vào theo quy tắc** cho ảnh màu và ảnh đồng màu (FR-33): rẻ, xác định, và đúng cả với mô hình chưa có thống kê. Cả 456 ảnh siêu âm thật đều có 0% điểm ảnh bão hòa màu; ảnh chụp màu của scikit-image có 39–86%.

## Hạn chế đã biết

- Ảnh đảo sáng tối chỉ bị gắn `out` ở 41% số trường hợp (82% nếu tính cả mức hơi lạ), dù mô hình sai gần như hoàn toàn trên loại ảnh này.
- Ảnh bị làm mờ hoặc làm tối ít khi bị gắn cờ; mô hình cũng vẫn làm tốt trên các ảnh này (Dice 0,79–0,81), nên đây không phải lỗi bỏ sót nghiêm trọng.
- Tập tham chiếu chỉ có 223 ảnh cho 320 chiều; co rút Ledoit–Wolf là bắt buộc. Khi có thêm dữ liệu, dựng lại bằng một lệnh (FR-35).
