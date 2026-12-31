# Đặc tả tính năng: SonoSeg – đặc tả nền (các chức năng đã có)

**Mã**: `001-sonoseg-core` | **Ngày**: 2026-12-12 | **Rà soát**: 2026-12-19 | **Trạng thái**: Đã triển khai, giữ làm nguồn sự thật

**Đầu vào**: SRS SonoSeg v1.1 (`docs/SRS_SonoSeg.docx`, FR-01 … FR-30, NFR-01 … NFR-11) và mã nguồn tại commit `e389eec`.

Đây là đặc tả *ngược* (brownfield): viết lại các yêu cầu đã có của SRS theo cú pháp EARS để mỗi yêu cầu kiểm chứng được và nối được với ca kiểm thử. Số hiệu giữ nguyên như SRS để hai tài liệu không lệch nhau. Vì phần mềm đã có trước đặc tả, các ca kiểm thử của đặc tả này không trải qua bước "đỏ trước"; bù lại, lần rà soát 2026-12-19 đã đọc lại từng ca để chắc ca đó thật sự kiểm chứng yêu cầu được gắn (xem `specs/audit-2026-12-19.md`). Cách kiểm chứng tiêu chí thành công nằm trong `plan.md`.

## Câu chuyện người dùng và kiểm thử

### Câu chuyện 1 – Phân đoạn một ảnh siêu âm (ưu tiên P1)

Bác sĩ hoặc nghiên cứu viên đưa một ảnh siêu âm vú vào, chọn mô hình và nhận vùng khối u kèm kích thước, vị trí và mức tin cậy.

**Vì sao P1**: đây là giá trị chính của phần mềm; các trang khác chỉ hỗ trợ.

**Kiểm thử độc lập**: tải một ảnh lên, nhận mặt nạ đúng kích thước gốc và chỉ số hình thái.

**Tiêu chí chấp nhận**:
1. **Cho** ảnh trong CSDL có mặt nạ chuẩn, **khi** phân đoạn bằng M4, **thì** Dice > 0,5, có 4 bản đồ attention và ca được lưu.
2. **Cho** tệp không phải ảnh, **khi** gửi lên, **thì** nhận thông báo lỗi tiếng Việt và máy chủ vẫn chạy.

### Câu chuyện 2 – Quản lý và nhập dữ liệu ảnh (P2)

Nghiên cứu viên nhập bộ ảnh thật có giấy phép, chia tập theo bệnh nhân và theo dõi tiến độ tới 10.000 ảnh.

**Kiểm thử độc lập**: nhập một thư mục ảnh giả lập, kiểm tra loại trùng và chia tập.

### Câu chuyện 3 – Huấn luyện và đánh giá (P3)

Nghiên cứu viên huấn luyện lại mô hình trên máy, đánh giá trên các tập kiểm tra và so sánh mô hình.

**Kiểm thử độc lập**: chạy 1 epoch với ảnh 64×64, nhận mô hình mới dùng được ngay.

### Câu chuyện 4 – Giải thích và đối chiếu nghiên cứu (P4)

Hội đồng hoặc người đọc xem bên trong M4, ablation, kết quả thí nghiệm và so sánh với công trình đã công bố.

**Kiểm thử độc lập**: mở các trang Bên trong M4, Ablation, Kết quả thực nghiệm, Đối chiếu nghiên cứu và thấy đủ dữ liệu.

### Trường hợp biên

- Ảnh màu hoặc ảnh có kích thước lạ: chuyển sang thang xám, đệm viền giữ tỉ lệ, trả mặt nạ đúng kích thước gốc.
- Ảnh nhỏ hơn 16×16: từ chối kèm thông báo.
- Đang huấn luyện mà có yêu cầu thứ hai: từ chối, báo đang bận.
- Mô hình M4-STU gặp ảnh STU: không tính vào đánh giá vì mô hình đã học chính các ảnh đó.
- Hai phiên phần mềm cùng mở một CSDL mới (bấm chạy hai lần): cả hai chạy bình thường (lỗi tìm thấy ngày 2027-01-01, ca hồi quy cho NFR-08).

## Yêu cầu

### Yêu cầu chức năng

**Phân đoạn (câu chuyện 1)**

- **FR-01** (Cao): KHI người dùng gửi ảnh PNG, JPG hoặc BMP (xám hoặc màu, kích thước bất kỳ) hoặc chọn ảnh trong CSDL, hệ thống PHẢI nhận ảnh đó; KHI tệp hỏng hoặc thiếu ảnh, hệ thống PHẢI từ chối kèm thông báo rõ ràng.
- **FR-02** (Cao): Hệ thống PHẢI cho chọn mô hình (M1–M4, M4-MIX, M4-BUSI, M4-STU, mô hình huấn luyện trên web) và ngưỡng xác suất; NẾU ngưỡng nằm ngoài 0,05–0,95 THÌ hệ thống PHẢI kẹp về khoảng đó.
- **FR-03** (Cao): KHI phân đoạn xong, hệ thống PHẢI trả mặt nạ đúng kích thước gốc, lớp phủ, bản đồ xác suất và bản đồ attention của từng cổng AG1–AG4 (với mô hình có attention).
- **FR-04** (TB): KHI bật hậu xử lý, hệ thống PHẢI giữ vùng liên thông lớn nhất; với mô hình có tham số hậu xử lý, PHẢI bỏ vùng quá nhỏ hoặc có xác suất đỉnh thấp.
- **FR-05** (Cao): KHI có vùng khối u, hệ thống PHẢI tính diện tích (điểm ảnh, % ảnh, mm² khi biết mm/điểm ảnh), đường kính lớn nhất, độ tròn, độ đặc, tỉ lệ trục và vị trí.
- **FR-06** (Cao): KHI ảnh có mặt nạ chuẩn, hệ thống PHẢI tính Dice, IoU, Precision, Recall, HD95.
- **FR-07** (TB): KHI phân đoạn xong, hệ thống PHẢI ước lượng mức tin cậy (cao / trung bình / thấp); KHI không phát hiện khối u, PHẢI báo điều đó.
- **FR-08** (Cao): KHI phân đoạn với tùy chọn lưu, hệ thống PHẢI lưu một ca vào CSDL kèm ảnh thu nhỏ.
- **FR-09** (TB): Hệ thống PHẢI tạo phiếu kết quả vừa một trang A4, luôn có dòng "chỉ dùng cho nghiên cứu".
    Kiểm tra thủ công: bấm "Phiếu kết quả", in thử ra PDF khổ A4, xem dòng cảnh báo ở chân phiếu.
- **FR-10** (TB): KHI người dùng chọn so sánh, hệ thống PHẢI chạy mọi mô hình trên cùng một ảnh kèm độ đồng thuận và thử độ bền ở 5 mức nhiễu.
- **FR-13** (TB): KHI người dùng gửi tối đa 100 ảnh, hệ thống PHẢI phân đoạn tất cả, bỏ qua tệp hỏng và trả một tệp nén gồm mặt nạ, lớp phủ và bảng kết quả.
- **FR-14** (Cao): Hệ thống PHẢI liệt kê ca đã lưu theo trang, lọc theo mô hình, xóa từng ca hoặc xóa tất cả và xuất CSV.

**Giải thích mô hình (câu chuyện 4)**

- **FR-11** (TB): KHI người dùng mở trang Bên trong M4, hệ thống PHẢI trả đặc trưng mã hóa, trọng số kênh CBAM, hệ số α của bốn Attention Gate và bốn đầu ra giám sát sâu.
- **FR-12** (TB): Hệ thống PHẢI trả Dice của 8 tổ hợp bật/tắt AG, CBAM, giám sát sâu trên tập kiểm tra và trên ảnh đang chọn.

**Dữ liệu (câu chuyện 2)**

- **FR-15** (Cao): KHI chạy lần đầu, hệ thống PHẢI tự tạo CSDL và bộ ảnh mô phỏng kèm mặt nạ mà không cần Internet.
- **FR-16** (Cao): Hệ thống PHẢI cho duyệt ảnh theo nguồn, bộ dữ liệu, tập và loại tổn thương, kèm mặt nạ chuẩn.
- **FR-17** (TB): Hệ thống PHẢI cho thêm ảnh, chuyển tập, xóa ảnh người dùng thêm; NẾU người dùng xóa ảnh mẫu THÌ hệ thống PHẢI từ chối.
- **FR-18** (Cao): KHI nhập bộ ảnh thật, hệ thống PHẢI loại ảnh gần trùng (băm cảm nhận khác nhau không quá 4 bit) trong và giữa các bộ, chia 70/10/20 theo bệnh nhân, phân tầng theo loại và ghi giấy phép.
- **FR-19** (Cao): KHI có bảng chia của thí nghiệm R4, hệ thống PHẢI chia tập đúng như thí nghiệm; ảnh không có trong bảng vào tập huấn luyện.
- **FR-20** (TB): Hệ thống PHẢI theo dõi số ảnh thật có mặt nạ so với mục tiêu 10.000 ảnh và thống kê theo bộ, loại, tập.

**Huấn luyện và đánh giá (câu chuyện 3)**

- **FR-21** (Cao): KHI người dùng bắt đầu huấn luyện, hệ thống PHẢI chạy nền, báo loss và Dice theo epoch và cho dừng giữa chừng.
- **FR-22** (Cao): TRONG KHI đang huấn luyện, hệ thống PHẢI từ chối yêu cầu huấn luyện thứ hai và báo đang bận.
- **FR-23** (TB): KHI huấn luyện xong, hệ thống PHẢI lưu mô hình, cho dùng ngay và cho xóa lượt huấn luyện.
- **FR-24** (Cao): KHI người dùng đánh giá, hệ thống PHẢI trả Dice, IoU, Precision, Recall, HD95, thời gian mỗi ảnh và lưu vào CSDL.
- **FR-25** (Cao): Hệ thống KHÔNG ĐƯỢC đánh giá mô hình tinh chỉnh trên STU (M4-STU) bằng chính các ảnh STU.
- **FR-26** (TB): Hệ thống PHẢI so sánh các mô hình bằng bảng xếp hạng và biểu đồ.
    Kiểm tra thủ công: mở trang Đánh giá, xem bảng xếp hạng có M1–M4 và M4-MIX, bốn loại biểu đồ hiển thị đủ ở chế độ sáng và tối.

**Trang nghiên cứu (câu chuyện 4)**

- **FR-27** (TB): Hệ thống PHẢI hiển thị kết quả thí nghiệm R1–R4 và E1–E6 đúng như tệp kết quả đã lưu, gồm kiểm định Wilcoxon.
- **FR-28** (TB): Hệ thống PHẢI có trang Đối chiếu nghiên cứu với bối cảnh y học có nguồn, so sánh công trình, danh mục bộ dữ liệu, đề tài GitHub tương tự.
- **FR-29** (Thấp): Hệ thống PHẢI mô tả các mô hình và luồng xử lý một ảnh.
    Kiểm tra thủ công: mở trang Mô hình & phương pháp, xem đủ bốn mô hình và sơ đồ luồng xử lý.
- **FR-30** (TB): Hệ thống PHẢI có chế độ sáng/tối và dùng được ở màn hình rộng 390–1920 điểm ảnh.
    Kiểm tra thủ công: chụp màn hình Playwright ở 390 và 1600 điểm ảnh, sáng và tối; không có thanh cuộn ngang.

### Yêu cầu phi chức năng

- **NFR-01** (Cao): Hệ thống PHẢI suy luận một ảnh trong ≤ 100 ms trên CPU 2 nhân và hiển thị kết quả phân đoạn trong ≤ 2 s.
- **NFR-02** (Cao): Sau khi cài đặt, hệ thống PHẢI hoạt động đầy đủ khi ngắt mạng; giao diện KHÔNG ĐƯỢC tải tài nguyên nào từ Internet.
- **NFR-03** (Cao): Hệ thống PHẢI mặc định chỉ nhận kết nối từ chính máy đang chạy, không gửi ảnh hay kết quả ra ngoài và từ chối yêu cầu lớn hơn 64 MB.
- **NFR-04** (Cao): Hệ thống KHÔNG ĐƯỢC lưu họ tên, mã bệnh nhân hay thông tin định danh; người dùng PHẢI xóa được toàn bộ ca đã lưu.
- **NFR-05** (Cao): Mọi trang và phiếu kết quả PHẢI ghi rõ "công cụ nghiên cứu, không dùng chẩn đoán".
- **NFR-06** (Cao): Mô hình mặc định cho ảnh thật PHẢI đạt Dice ≥ 0,80 trên tập kiểm tra ảnh thật gộp có trong gói và trên STU.
- **NFR-07** (TB): Giao diện PHẢI bằng tiếng Việt, thao tác chính ≤ 3 lần nhấp từ trang Tổng quan, dùng được ở chế độ sáng và tối, rộng 390–1920 điểm ảnh, không tràn ngang.
    Kiểm tra thủ công: chạy Playwright qua 11 trang ở 390 và 1600 điểm ảnh, sáng và tối; đếm số lần nhấp từ Tổng quan tới Phân đoạn, Hàng loạt, Phiếu kết quả.
- **NFR-08** (Cao): KHI gặp tệp hỏng, hệ thống PHẢI báo lỗi dễ hiểu và tiếp tục chạy; mọi ca kiểm thử tự động và bước kiểm tra chéo đặc tả PHẢI đạt trước mỗi bản phát hành.
- **NFR-09** (TB): Hệ thống PHẢI chạy trên Windows, Linux, macOS với Python ≥ 3.10 và trên Chrome, Edge, Firefox hiện hành.
    Kiểm tra thủ công: quy trình tích hợp liên tục chạy bộ kiểm thử trên Ubuntu và Windows; macOS và ba trình duyệt kiểm tra bằng tay trước bản phát hành.
- **NFR-10** (TB): Mã nguồn PHẢI chia mô-đun; thêm mô hình bằng cách đặt tệp trọng số vào thư mục mô hình; mỗi thí nghiệm tái lập được bằng một lệnh.
    Kiểm tra thủ công: đặt một tệp trọng số mới vào thư mục mô hình thật, khởi động lại, thấy mô hình trong danh sách; đối chiếu lệnh tái lập trong README.
- **NFR-11** (Cao): Hệ thống PHẢI chỉ dùng bộ dữ liệu có giấy phép phù hợp, ghi nguồn từng ảnh, và KHÔNG ĐƯỢC phân phối lại bộ có giấy phép chưa rõ.

### Thực thể chính

- **Ảnh**: tệp ảnh, mặt nạ chuẩn (nếu có), bộ dữ liệu, tập, loại tổn thương, bệnh nhân, giấy phép.
- **Ca**: một lần phân đoạn – ảnh, mô hình, ngưỡng, chỉ số hình thái, chỉ số so với mặt nạ chuẩn, thời gian.
- **Lượt huấn luyện**: cấu hình, lịch sử loss/Dice, Dice kiểm tra, tệp trọng số.

## Tiêu chí thành công

- **SC-01**: Trên ảnh siêu âm thật chưa từng học, vùng khối u do phần mềm khoanh trùng với vùng bác sĩ vẽ ở mức Dice trung bình ≥ 0,80, cả với ảnh cùng nguồn thiết bị và với ảnh từ một bệnh viện khác.
- **SC-02**: Người dùng nhận kết quả phân đoạn một ảnh trong vòng 2 giây trên máy tính phổ thông không có GPU.
- **SC-03**: Người dùng dùng được mọi chức năng khi máy không có Internet.

## Giả định

- Người dùng là nghiên cứu viên hoặc bác sĩ dùng thử trên máy cá nhân; không phải hệ thống lâm sàng.
- Ảnh đầu vào là ảnh siêu âm B-mode vú cắt từ máy, chưa qua xử lý đặc biệt.
