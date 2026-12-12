# Đặc tả tính năng: Cảnh báo ảnh lạ (ngoài phân bố dữ liệu huấn luyện)

**Mã**: `002-ood-warning` | **Ngày**: 2026-12-12 | **Trạng thái**: Đã triển khai

**Đầu vào**: "Mô hình đạt Dice 0,83–0,89 trên ảnh giống dữ liệu đã học nhưng có thể sai nặng trên ảnh khác hẳn (Dice 0,07 khi đảo sáng tối), trong khi phần mềm vẫn trả kết quả trông rất tự tin. Cần phần mềm tự nói ra khi ảnh đầu vào lạ, để người dùng không tin nhầm." – rút ra từ câu hỏi hội đồng "Có dùng được trong bệnh viện không?" và nguyên tắc V của hiến chương.

## Làm rõ

### Phiên 2026-12-12

- H: Cảnh báo áp dụng cho mô hình nào? → Đ: M4-MIX (mô hình mặc định cho ảnh thật) và M1–M4 (ảnh mô phỏng). Mô hình khác trả mức `unknown` và vẫn phân đoạn bình thường.
- H: Lấy tập tham chiếu ở đâu khi gói phần mềm không còn tập huấn luyện? → Đ: Với M4-MIX, dùng một nửa số bệnh nhân của tập kiểm tra BUS-BRA và BrEaST (cùng nguồn thiết bị với tập huấn luyện), chọn bằng băm mã bệnh nhân. Nửa còn lại cùng 42 ảnh STU (bệnh viện khác) chỉ dùng để đánh giá. Với M1–M4, dùng 200 ảnh mô phỏng miền A sinh bằng hạt riêng, không trùng tập huấn luyện.
- H: Ngưỡng "hơi lạ" và "lạ" đặt thế nào? → Đ: Phân vị 95 và 99 của điểm khác lạ trên tập tham chiếu, tính bằng kiểm chéo 5 phần để ngưỡng không lạc quan.
- H: Ảnh lạ thì có chặn phân đoạn không? → Đ: Không chặn. Phần mềm vẫn trả kết quả và hiện cảnh báo; người dùng quyết định.
- H: Ảnh màu thế nào thì coi là "không phải ảnh siêu âm"? → Đ: Hơn 20% điểm ảnh có độ bão hòa cao (S > 64 và V > 40 trong HSV). Ảnh siêu âm có vài vạch đánh dấu màu hoặc ô Doppler nhỏ vẫn qua được ngưỡng này.

## Câu chuyện người dùng và kiểm thử

### Câu chuyện 1 – Biết khi nào không nên tin kết quả (ưu tiên P1)

Người dùng đưa một ảnh vào. Nếu ảnh khác xa dữ liệu mô hình đã học (ảnh chụp thường, ảnh xoay ngang, ảnh từ loại máy chưa gặp), phần mềm hiện cảnh báo rõ ràng ngay cạnh kết quả.

**Vì sao P1**: kết quả sai mà trông tự tin là rủi ro lớn nhất khi đưa công cụ ra dùng thử.

**Kiểm thử độc lập**: gửi một ảnh nhiễu và một ảnh siêu âm thật tới `/api/segment`; ảnh nhiễu có `ood.level = "out"`, ảnh thật có `ood.level` khác `"out"`.

**Tiêu chí chấp nhận**:
1. **Cho** mô hình M4, **khi** gửi ảnh nhiễu ngẫu nhiên, **thì** `ood.level = "out"` và `ood.message` giải thích bằng tiếng Việt.
2. **Cho** mô hình M4, **khi** gửi ảnh mô phỏng miền A chưa dùng để hiệu chỉnh, **thì** `ood.level` là `"in"` hoặc `"borderline"`.
3. **Cho** ảnh chụp màu, **khi** phân đoạn, **thì** `ood.level = "out"` với lý do `color`, kể cả khi mô hình chưa có thống kê tham chiếu.
4. **Cho** mô hình chưa có thống kê tham chiếu, **khi** phân đoạn ảnh xám, **thì** `ood.level = "unknown"` và phân đoạn vẫn thành công.

### Câu chuyện 2 – Lọc ảnh lạ khi phân đoạn hàng loạt (P2)

Khi phân đoạn cả trăm ảnh, người dùng muốn biết ảnh nào cần xem lại bằng mắt.

**Kiểm thử độc lập**: gửi lô 2 ảnh tới `/api/batch`, mở `ket_qua.csv`, thấy cột `muc_khac_la` và `diem_khac_la`.

**Tiêu chí chấp nhận**:
1. **Cho** lô gồm một ảnh nhiễu, **khi** phân đoạn hàng loạt, **thì** dòng của ảnh đó trong `ket_qua.csv` có `muc_khac_la = out`.

### Câu chuyện 3 – Dựng lại thống kê tham chiếu (P3)

Người bảo trì huấn luyện mô hình mới và cần dựng lại thống kê tham chiếu bằng một lệnh.

**Kiểm thử độc lập**: chạy hàm dựng thống kê trên 60 ảnh, đọc lại tệp, ngưỡng p99 ≥ p95 > 0.

### Trường hợp biên

- Ảnh đồng màu (mọi điểm ảnh gần như bằng nhau): mức `out`, lý do `flat`, không cần đến mô hình.
- Ảnh siêu âm có ô Doppler màu nhỏ: không bị coi là ảnh màu (dưới ngưỡng 20%).
- Ảnh rất nhỏ (< 16×16): vẫn bị từ chối bởi FR-01 trước khi tới bước này.
- Tệp thống kê hỏng hoặc khác số chiều đặc trưng: coi như chưa có thống kê (`unknown`), ghi lý do, không làm hỏng phân đoạn.

## Yêu cầu

### Yêu cầu chức năng

- **FR-31** (Cao): KHI phân đoạn bằng mô hình có thống kê tham chiếu, hệ thống PHẢI trả trường `ood` gồm điểm khác lạ, phân vị so với tập tham chiếu và mức `in` / `borderline` / `out` theo ngưỡng p95 / p99.
- **FR-32** (Cao): NẾU mức là `out` hoặc `borderline` THÌ hệ thống PHẢI kèm câu cảnh báo tiếng Việt nói rõ ảnh khác dữ liệu đã học và kết quả có thể sai; giao diện PHẢI hiện câu này cạnh kết quả và trên phiếu kết quả.
    Kiểm tra thủ công: phân đoạn một ảnh chụp màu trên trang Phân đoạn, thấy khung cảnh báo màu hổ phách cạnh mức tin cậy và trên phiếu kết quả.
- **FR-33** (Cao): KHI ảnh đầu vào có hơn 20% điểm ảnh bão hòa màu, hoặc độ lệch chuẩn mức xám dưới 4, hệ thống PHẢI gắn mức `out` với lý do `color` hoặc `flat`, bất kể mô hình nào.
- **FR-34** (TB): NẾU mô hình chưa có thống kê tham chiếu hoặc tệp thống kê không dùng được THÌ hệ thống PHẢI trả mức `unknown` và vẫn phân đoạn bình thường.
- **FR-35** (TB): Hệ thống PHẢI dựng thống kê tham chiếu bằng một lệnh và lưu cạnh tệp trọng số (`<mô hình>.ood.npz`); ngưỡng PHẢI lấy từ điểm kiểm chéo 5 phần.
- **FR-36** (TB): KHI phân đoạn hàng loạt, hệ thống PHẢI ghi mức và điểm khác lạ của từng ảnh vào `ket_qua.csv`.

### Thực thể chính

- **Thống kê tham chiếu**: của một mô hình – vector trung bình và ma trận nghịch đảo hiệp phương sai của đặc trưng tầng đáy, điểm kiểm chéo của tập tham chiếu, ngưỡng p95 và p99, số ảnh và nguồn ảnh tham chiếu.
- **Kết quả khác lạ**: của một ảnh – mức, điểm, phân vị, lý do, câu cảnh báo.

## Tiêu chí thành công

- **SC-01**: Trên ảnh siêu âm thật chưa dùng để hiệu chỉnh, tỉ lệ bị gắn `out` ≤ 5%. Đo bằng: `python ood_eval.py` → `results/ood_results.json` (`heldout.out_rate`).
- **SC-02**: ≥ 95% ảnh không phải siêu âm (ảnh tự nhiên, nhiễu, ảnh đồng màu) bị gắn `out`. Đo bằng: như trên (`non_ultrasound.out_rate`).
- **SC-03**: Bước kiểm tra thêm ≤ 5 ms mỗi ảnh trên CPU 2 nhân. Đo bằng: như trên (`overhead_ms`).
- **SC-04**: Dice trung bình của ảnh bị gắn cờ thấp hơn ảnh không bị gắn cờ, tức cảnh báo chỉ đúng chỗ mô hình yếu. Đo bằng: như trên (`dice_flagged`, `dice_unflagged`).

## Giả định

- Tập kiểm tra BUS-BRA và BrEaST đại diện cho miền ảnh M4-MIX đã học; mô hình không thay đổi trọng số nên dùng một nửa tập này để hiệu chỉnh không làm sai các con số Dice đã báo cáo.
- Cảnh báo là tín hiệu hỗ trợ, không thay thế việc bác sĩ xem ảnh.
- Ngoài phạm vi: tự sửa ảnh lạ (xoay lại, đảo sáng tối), chặn phân đoạn, cảnh báo cho mô hình huấn luyện trên web.
