# Đặc tả tính năng: Cảnh báo ảnh lạ (ngoài phân bố dữ liệu huấn luyện)

**Mã**: `002-ood-warning` | **Ngày**: 2026-12-12 | **Rà soát**: 2026-12-19 | **Trạng thái**: Đã triển khai

**Đầu vào**: "Mô hình đạt Dice 0,83–0,89 trên ảnh giống dữ liệu đã học nhưng có thể sai nặng trên ảnh khác hẳn (Dice 0,07 khi đảo sáng tối), trong khi phần mềm vẫn trả kết quả trông rất tự tin. Cần phần mềm tự nói ra khi ảnh đầu vào lạ, để người dùng không tin nhầm." – rút ra từ câu hỏi hội đồng "Có dùng được trong bệnh viện không?" và nguyên tắc V của hiến chương.

## Thuật ngữ

| Thuật ngữ | Nghĩa | Mã dùng trong `data-model.md` và hợp đồng |
| --- | --- | --- |
| Điểm khác lạ | Mức độ đặc trưng của ảnh khác với tập ảnh tham chiếu; càng lớn càng lạ | `score` |
| Mức bình thường | Điểm khác lạ không vượt phân vị 95 của tập tham chiếu | `in` |
| Mức hơi lạ | Điểm khác lạ nằm giữa phân vị 95 và 99 | `borderline` |
| Mức lạ | Điểm khác lạ vượt phân vị 99, hoặc ảnh màu, hoặc ảnh đồng màu | `out` |
| Mức chưa xác định | Mô hình chưa có thống kê tham chiếu dùng được | `unknown` |
| Tập tham chiếu | Tập ảnh dùng để ước lượng phân bố đặc trưng và hai ngưỡng | – |

Giao diện hiển thị mức lạ là "Ảnh lạ – kết quả có thể sai", mức hơi lạ là "Ảnh hơi khác dữ liệu đã học".

## Làm rõ

### Phiên 2026-12-12

- H: Cảnh báo áp dụng cho mô hình nào? → Đ: M4-MIX (mô hình mặc định cho ảnh thật) và M1–M4 (ảnh mô phỏng). Mô hình khác nhận mức chưa xác định và vẫn phân đoạn bình thường.
- H: Lấy tập tham chiếu ở đâu khi gói phần mềm không còn tập huấn luyện? → Đ: Với M4-MIX, dùng một nửa số bệnh nhân của tập kiểm tra BUS-BRA và BrEaST (cùng nguồn thiết bị với tập huấn luyện), chọn ngẫu nhiên cố định theo mã bệnh nhân. Nửa còn lại cùng 42 ảnh STU (bệnh viện khác) chỉ dùng để đánh giá. Với M1–M4, dùng 200 ảnh mô phỏng miền A không trùng tập huấn luyện.
- H: Ngưỡng hơi lạ và lạ đặt thế nào? → Đ: Phân vị 95 và 99 của điểm khác lạ trên tập tham chiếu, tính bằng kiểm chéo 5 phần để ngưỡng không lạc quan.
- H: Ảnh lạ thì có chặn phân đoạn không? → Đ: Không chặn. Phần mềm vẫn trả kết quả và hiện cảnh báo; người dùng quyết định.
- H: Ảnh màu thế nào thì coi là không phải ảnh siêu âm? → Đ: Hơn 20% điểm ảnh có màu rõ (độ bão hòa cao, không quá tối). Ảnh siêu âm có vài vạch đánh dấu màu hoặc ô Doppler nhỏ vẫn qua được ngưỡng này. Định nghĩa định lượng nằm trong `data-model.md`.

### Phiên 2026-12-19 (rà soát quy trình)

- H: Đặc tả có lẫn chi tiết cài đặt không? → Đ: Có (tên trường API, tên tệp, lệnh). Đã chuyển sang `plan.md`, `data-model.md` và `contracts/`; đặc tả chỉ còn hành vi người dùng thấy được.
- H: Tiêu chí thành công được kiểm chứng thế nào? → Đ: Mỗi tiêu chí có một ca kiểm thử tự động đọc kết quả đo đã lưu và so với ngưỡng; bảng đối chiếu nằm trong `plan.md`.

## Câu chuyện người dùng và kiểm thử

### Câu chuyện 1 – Biết khi nào không nên tin kết quả (ưu tiên P1)

Người dùng đưa một ảnh vào. Nếu ảnh khác xa dữ liệu mô hình đã học (ảnh chụp thường, ảnh xoay ngang, ảnh từ loại máy chưa gặp), phần mềm hiện cảnh báo rõ ràng ngay cạnh kết quả.

**Vì sao P1**: kết quả sai mà trông tự tin là rủi ro lớn nhất khi đưa công cụ ra dùng thử.

**Kiểm thử độc lập**: phân đoạn một ảnh nhiễu và một ảnh siêu âm; ảnh nhiễu ở mức lạ, ảnh siêu âm không ở mức lạ.

**Tiêu chí chấp nhận**:
1. **Cho** mô hình M4, **khi** phân đoạn ảnh nhiễu ngẫu nhiên, **thì** ảnh ở mức lạ và có câu cảnh báo tiếng Việt.
2. **Cho** mô hình M4, **khi** phân đoạn ảnh mô phỏng miền A chưa dùng để hiệu chỉnh, **thì** ảnh ở mức bình thường hoặc hơi lạ.
3. **Cho** ảnh chụp màu, **khi** phân đoạn, **thì** ảnh ở mức lạ với lý do "ảnh màu", kể cả khi mô hình chưa có thống kê tham chiếu.
4. **Cho** mô hình chưa có thống kê tham chiếu, **khi** phân đoạn ảnh xám, **thì** mức là chưa xác định và phân đoạn vẫn thành công.
5. **Cho** một ảnh ở mức lạ, **khi** xem kết quả và mở phiếu kết quả, **thì** cả hai nơi đều hiện câu cảnh báo.

### Câu chuyện 2 – Lọc ảnh lạ khi phân đoạn hàng loạt (P2)

Khi phân đoạn cả trăm ảnh, người dùng muốn biết ảnh nào cần xem lại bằng mắt.

**Kiểm thử độc lập**: phân đoạn hàng loạt 2 ảnh, mở bảng kết quả tải về, thấy cột mức và điểm khác lạ.

**Tiêu chí chấp nhận**:
1. **Cho** lô gồm một ảnh nhiễu, **khi** phân đoạn hàng loạt, **thì** dòng của ảnh đó trong bảng kết quả ghi mức lạ và tổng kết đếm được ít nhất 1 ảnh lạ.

### Câu chuyện 3 – Dựng lại thống kê tham chiếu (P3)

Người bảo trì huấn luyện mô hình mới và cần dựng lại thống kê tham chiếu bằng một lệnh.

**Kiểm thử độc lập**: dựng thống kê từ 60 ảnh, đọc lại được, ngưỡng lạ không nhỏ hơn ngưỡng hơi lạ.

### Trường hợp biên

- Ảnh đồng màu (mọi điểm ảnh gần như bằng nhau): mức lạ, lý do "ảnh đồng màu", không cần đến mô hình.
- Ảnh siêu âm có ô Doppler màu nhỏ: không bị coi là ảnh màu (dưới ngưỡng 20%).
- Ảnh rất nhỏ (< 16×16): vẫn bị từ chối bởi FR-01 trước khi tới bước này.
- Thống kê tham chiếu hỏng hoặc không khớp mô hình: coi như chưa có thống kê (mức chưa xác định), không làm hỏng phân đoạn.

## Yêu cầu

### Yêu cầu chức năng

- **FR-31** (Cao): KHI phân đoạn bằng mô hình có thống kê tham chiếu, hệ thống PHẢI kèm theo kết quả điểm khác lạ, phân vị của điểm đó trong tập tham chiếu và mức bình thường / hơi lạ / lạ theo ngưỡng phân vị 95 / 99.
- **FR-32** (Cao): NẾU mức là hơi lạ hoặc lạ THÌ hệ thống PHẢI kèm câu cảnh báo tiếng Việt nói rõ ảnh khác dữ liệu đã học và kết quả có thể sai, và PHẢI hiện câu này cạnh kết quả và trên phiếu kết quả.
- **FR-33** (Cao): KHI ảnh đầu vào có hơn 20% điểm ảnh có màu rõ, hoặc độ lệch chuẩn mức xám dưới 4 (trên thang 0–255), hệ thống PHẢI xếp ảnh ở mức lạ với lý do "ảnh màu" hoặc "ảnh đồng màu", bất kể mô hình nào.
- **FR-34** (TB): NẾU mô hình chưa có thống kê tham chiếu hoặc thống kê không dùng được THÌ hệ thống PHẢI báo mức chưa xác định và vẫn phân đoạn bình thường.
- **FR-35** (TB): Hệ thống PHẢI dựng thống kê tham chiếu của một mô hình bằng một lệnh và lưu kèm mô hình; hai ngưỡng PHẢI lấy từ điểm kiểm chéo 5 phần.
- **FR-36** (TB): KHI phân đoạn hàng loạt, hệ thống PHẢI ghi mức và điểm khác lạ của từng ảnh vào bảng kết quả tải về và đếm số ảnh lạ trong tổng kết.

### Thực thể chính

- **Thống kê tham chiếu** (của một mô hình): phân bố đặc trưng của tập tham chiếu, hai ngưỡng, số ảnh và nguồn ảnh.
- **Đánh giá khác lạ** (của một ảnh): mức, điểm, phân vị, lý do, câu cảnh báo.

## Tiêu chí thành công

- **SC-01**: Trên ảnh siêu âm thật chưa dùng để hiệu chỉnh, không quá 5% bị xếp ở mức lạ.
- **SC-02**: Ít nhất 95% ảnh không phải siêu âm (ảnh tự nhiên, nhiễu, ảnh đồng màu) bị xếp ở mức lạ.
- **SC-03**: Người dùng không thấy chậm hơn: thời gian xử lý mỗi ảnh tăng không quá 5 ms trên máy tính phổ thông không có GPU.
- **SC-04**: Dice trung bình của ảnh bị gắn cờ (hơi lạ hoặc lạ) thấp hơn ảnh không bị gắn cờ, tức cảnh báo rơi đúng chỗ mô hình yếu.

## Giả định

- Tập kiểm tra BUS-BRA và BrEaST đại diện cho miền ảnh M4-MIX đã học; mô hình không thay đổi trọng số nên dùng một nửa tập này để hiệu chỉnh không làm sai các con số Dice đã báo cáo.
- Cảnh báo là tín hiệu hỗ trợ, không thay thế việc bác sĩ xem ảnh.
- Ngoài phạm vi: tự sửa ảnh lạ (xoay lại, đảo sáng tối), chặn phân đoạn, cảnh báo cho mô hình huấn luyện trên web.
