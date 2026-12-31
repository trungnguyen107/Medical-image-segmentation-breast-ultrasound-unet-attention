# Đặc tả tính năng: Mô hình 3D và hoàn thiện giao diện

**Mã**: `003-giao-dien-3d` | **Ngày**: 2027-01-01 | **Nhánh**: `003-giao-dien-3d` | **Trạng thái**: Đã triển khai | **Sửa đổi**: 2027-01-01 (FR-47 – FR-49, nhánh `004-thong-tin-gon`)

**Đầu vào**: "Làm các phần của dự án chỉn chu hơn, UI/UX đẹp hơn, có nhiều mô hình 3D hơn." – yêu cầu của học viên ngày 2027-01-01, cộng các lỗi giao diện thấy được khi chụp lại các trang: thẻ chọn nguồn ảnh và thanh chọn lớp hiển thị bị gãy thành hai dòng, thẻ mô hình ảnh thật để trống Dice dù đã đo, hình kiến trúc tĩnh bị chữ tràn khung.

Hiện phần mềm có một khung 3D duy nhất (bề mặt xác suất). Tính năng này thêm ba khung 3D mới. Mỗi khung trả lời một câu hỏi mà hội đồng hay hỏi, và đều dựng từ số liệu thật của mô hình, không vẽ minh họa:

| Khung 3D | Câu hỏi được trả lời |
| --- | --- |
| Kiến trúc 3D | Mô hình đề xuất khác U-Net gốc ở đâu, mỗi tầng lớn bao nhiêu? |
| Ảnh đi qua mô hình | Ảnh này được mô hình biến đổi thế nào qua từng tầng? |
| Bản đồ ảnh lạ | Vì sao phần mềm cảnh báo ảnh này là ảnh lạ? |

## Thuật ngữ

| Thuật ngữ | Nghĩa |
| --- | --- |
| Khối | Hình hộp 3D đại diện cho đầu ra của một tầng; cạnh đáy theo kích thước không gian, chiều dày theo số kênh |
| Bản đồ ảnh lạ | Không gian 3D trong đó khoảng cách từ tâm thể hiện điểm khác lạ (đặc tả 002) |
| Mặt cầu ngưỡng | Hai mặt cầu trong suốt đánh dấu ngưỡng hơi lạ và ngưỡng lạ |
| Thay thế tĩnh | Nội dung hiện thay cho khung 3D khi máy không vẽ được 3D |

## Làm rõ

### Phiên 2027-01-01

- H: Kích thước khối lấy từ đâu? → Đ: Từ chính mô hình đã tải, bằng một lượt chạy thử trên ảnh rỗng đúng kích thước đầu vào; không ghi tay số kênh. Cạnh và chiều dày được nén theo thang logarit để tầng 96×96×8 và tầng 6×6×128 cùng nhìn thấy được; số thật hiện khi trỏ vào khối.
- H: Đầu ra phụ của giám sát sâu chỉ dùng khi huấn luyện, có vẽ không? → Đ: Có, vẽ nét đứt và ghi "chỉ khi huấn luyện" để không gây hiểu nhầm là chúng tham gia suy luận.
- H: Hướng của các điểm trên bản đồ ảnh lạ có ý nghĩa không? → Đ: Chỉ khoảng cách tới tâm có ý nghĩa (bằng điểm khác lạ, đổi thang đơn điệu). Hướng lấy từ ba thành phần chính của đặc trưng để các nhóm ảnh tách nhau, và giao diện phải nói rõ điều này.
- H: Điểm khác lạ của ảnh nhiễu có thể lớn gấp hàng trăm lần ngưỡng; vẽ thế nào? → Đ: Thang tuyến tính từ tâm đến ngưỡng lạ, nén logarit bên ngoài, và dừng ở rìa bản đồ kèm nhãn "vượt rìa".
- H: Các điểm tham chiếu dùng điểm khác lạ nào? → Đ: Điểm kiểm chéo đã lưu (cùng điểm dùng để đặt ngưỡng), để vị trí so với mặt cầu ngưỡng khớp với cách đặt ngưỡng.
- H: Có cần chạy lại tập ảnh thật khi mở trang không? → Đ: Không. Dữ liệu bản đồ được dựng một lần bằng lệnh và lưu cạnh mô hình; phần mềm chỉ chiếu ảnh hiện tại.

### Phiên 2027-01-01 (sửa đổi sau khi xem bản chạy thật)

- Phản hồi của học viên: "Nhìn hơi rườm rà, thêm một chữ i nhỏ mỗi phần, trỏ vào sẽ ra thông tin phần ấy."
- H: Đoạn nào được thu vào biểu tượng thông tin? → Đ: Chú thích giải thích cách đọc một phần: dòng phụ đề dưới tiêu đề, đoạn chú thích dưới biểu đồ, đoạn mô tả và chi tiết kỹ thuật ở đầu mỗi mục trang Bên trong M4, chú giải dài của dải ảnh.
- H: Đoạn nào không được thu lại? → Đ: Cảnh báo an toàn (ảnh lạ, công cụ nghiên cứu, ảnh mô hình đã học), số liệu kết quả, dòng trạng thái thay đổi theo thao tác (ví dụ "đã lưu ca #12", "Chưa chọn tệp") và nhận xét về độ chắc chắn của kết quả phân đoạn.
- H: Trên điện thoại không có trỏ chuột thì sao? → Đ: Chạm vào biểu tượng để mở, chạm ra ngoài hoặc bấm Esc để đóng; bàn phím dùng Tab để tới biểu tượng.
- Phản hồi tiếp: "Loại cái trường không cần thiết đi; màu nền đang xấu, làm sao cho galaxy hơn, y tế hơn." Học viên chọn: để nhóm phát triển tự rà trường thừa; nền tối galaxy cho cả web.
- H: Trường "không cần thiết" là trường nào? → Đ: Trường ít dùng khi demo và đã có giá trị mặc định hợp lý: kích thước điểm ảnh (mm/px), chỉ giữ vùng liên thông lớn nhất, lưu ca vào lịch sử (trang Phân đoạn); tốc độ học, batch, kích thước ảnh, kênh cơ sở, tên lần chạy (trang Huấn luyện). Chúng được gom vào mục "Tùy chọn nâng cao" thu gọn chứ không bỏ hẳn, để các yêu cầu FR-03 (đổi ngưỡng, hậu xử lý), FR-05 (quy đổi mm) và FR-21 (cấu hình huấn luyện) vẫn đáp ứng được.
- H: Nền "galaxy, y tế" nghĩa là gì? → Đ: Nền tối xanh đen sâu, có các chấm sao mờ và vầng sáng xanh ngọc, xanh lam như màn hình máy siêu âm; thẻ nội dung nền tối trong mờ. Đây là giao diện mặc định khi chưa chọn; chế độ sáng vẫn chọn được. Nền tĩnh, không chuyển động, vẽ bằng CSS nên không tải gì từ Internet.

## Câu chuyện người dùng và kiểm thử

### Câu chuyện 1 – Xem kiến trúc mô hình dưới dạng 3D (ưu tiên P1)

Học viên trình bày trước hội đồng: mở trang Mô hình & phương pháp, xoay mô hình 3D của M4, chỉ vào cổng chú ý và khối CBAM, rồi chuyển sang M1 để thấy hai khối này biến mất.

**Vì sao P1**: kiến trúc là đóng góp chính của đề tài. Hình tĩnh hiện tại bị chữ tràn khung và dùng số kênh của cấu hình 256×256, không phải mô hình đang chạy.

**Kiểm thử độc lập**: lấy mô tả kiến trúc của M4 và M1, so kích thước từng khối với một lượt chạy thật của mô hình.

**Tiêu chí chấp nhận**:
1. **Cho** mô hình M4, **khi** mở trang Mô hình & phương pháp, **thì** thấy mô hình 3D có 4 khối mã hóa, tầng đáy, khối CBAM, 4 cổng chú ý, 4 khối giải mã, đầu ra và 3 đầu ra phụ nét đứt.
2. **Cho** mô hình 3D đang hiện, **khi** trỏ vào một khối, **thì** thấy tên tầng, kích thước đầu ra (cao × rộng × kênh) và số tham số.
3. **Cho** mô hình 3D của M4, **khi** chọn M1, **thì** không còn cổng chú ý, khối CBAM hay đầu ra phụ.

### Câu chuyện 2 – Theo dõi một ảnh đi qua mô hình trong không gian 3D (P1)

Ở trang Bên trong M4, sau khi chạy một ảnh, người dùng xem các bản đồ đặc trưng thật của ảnh đó dán lên các khối của mô hình 3D, theo đúng thứ tự ảnh đi qua mô hình.

**Kiểm thử độc lập**: chạy một ảnh ở trang Bên trong M4, thấy khung 3D có các khối được dán bản đồ của chính ảnh đó.

**Tiêu chí chấp nhận**:
1. **Cho** đã chạy một ảnh ở trang Bên trong M4, **khi** mở khung 3D, **thì** bốn khối mã hóa mang bản đồ đặc trưng, bốn cổng chú ý mang bản đồ cổng, khối đầu ra mang kết quả phân đoạn của ảnh đó.

### Câu chuyện 3 – Hiểu vì sao ảnh bị cảnh báo là ảnh lạ (P1)

Sau khi phân đoạn, người dùng mở bản đồ ảnh lạ cạnh kết quả. Ảnh hiện tại là một điểm sáng; các ảnh tham chiếu là đám điểm quanh tâm; hai mặt cầu đánh dấu ngưỡng. Ảnh nằm ngoài mặt cầu ngoài thì bị cảnh báo. Ảnh của bệnh viện khác hiện bằng màu riêng.

**Kiểm thử độc lập**: phân đoạn ảnh nhiễu và ảnh siêu âm mô phỏng với M4; ảnh nhiễu nằm ngoài mặt cầu lạ, ảnh siêu âm nằm trong.

**Tiêu chí chấp nhận**:
1. **Cho** mô hình M4 và ảnh nhiễu, **khi** xem bản đồ, **thì** điểm của ảnh nằm ngoài mặt cầu lạ (hoặc ở rìa, có nhãn "vượt rìa").
2. **Cho** ảnh siêu âm mô phỏng miền A chưa dùng để hiệu chỉnh, **khi** xem bản đồ, **thì** điểm nằm trong mặt cầu lạ.
3. **Cho** mô hình M4-MIX, **khi** xem bản đồ, **thì** thấy thêm nhóm ảnh đánh giá cùng nguồn và nhóm ảnh bệnh viện khác (STU), mỗi nhóm một màu, kèm chú thích "chỉ khoảng cách tới tâm có ý nghĩa".
4. **Cho** mô hình chưa có dữ liệu bản đồ, **khi** phân đoạn, **thì** không hiện bản đồ và phân đoạn vẫn thành công.

### Câu chuyện 4 – Giao diện gọn, đúng số liệu (P2)

**Tiêu chí chấp nhận**:
1. **Cho** màn hình rộng 1280 điểm ảnh trở lên, **khi** mở trang Phân đoạn, **thì** thẻ chọn nguồn ảnh và thanh chọn lớp hiển thị mỗi thứ nằm trên một dòng.
2. **Cho** mô hình M4-MIX, **khi** mở trang Mô hình & phương pháp, **thì** thẻ mô hình hiện Dice trên ảnh thật cùng nguồn và trên STU.
3. **Cho** người dùng bật chế độ giảm chuyển động của hệ điều hành, **khi** mở bất kỳ khung 3D nào, **thì** khung không tự xoay và không có hiệu ứng nổi lên.

### Câu chuyện 5 – Giao diện bớt chữ, thông tin vẫn đủ khi cần (P2)

Người dùng thấy trang có quá nhiều đoạn giải thích. Mỗi phần chỉ còn tiêu đề và một biểu tượng thông tin nhỏ; ai cần thì trỏ vào để đọc.

**Tiêu chí chấp nhận**:
1. **Cho** trang Mô hình & phương pháp, **khi** trang hiện ra, **thì** đoạn giải thích thang logarit của kiến trúc 3D không hiện trên trang mà nằm sau biểu tượng thông tin cạnh tiêu đề "Kiến trúc 3D".
2. **Cho** biểu tượng thông tin, **khi** trỏ chuột, chạm, hoặc dùng Tab tới nó, **thì** khung thông tin hiện đầy đủ nội dung; bấm Esc thì khung đóng.
3. **Cho** một ảnh bị xếp ở mức lạ, **khi** xem kết quả, **thì** câu cảnh báo vẫn hiện trực tiếp, không nằm sau biểu tượng.
4. **Cho** trang Phân đoạn hoặc Huấn luyện, **khi** trang hiện ra, **thì** chỉ thấy các trường chính; các trường ít dùng nằm trong mục "Tùy chọn nâng cao" đang thu gọn, mở ra vẫn chỉnh được và kết quả thay đổi theo.
5. **Cho** người dùng mở phần mềm lần đầu (chưa chọn giao diện), **khi** trang hiện ra, **thì** giao diện là nền tối galaxy.

### Trường hợp biên

- Máy không vẽ được 3D: khung kiến trúc hiện danh sách tầng dạng bảng; bản đồ ảnh lạ hiện thanh điểm khác lạ một chiều với hai vạch ngưỡng; ảnh đi qua mô hình hiện các bản đồ phẳng như trước.
- Mô hình huấn luyện trên web (mã R…): kiến trúc 3D vẫn vẽ được (đọc từ mô hình); bản đồ ảnh lạ không có.
- Ảnh màu hoặc ảnh đồng màu bị xếp lạ do quy tắc (không qua đặc trưng): bản đồ vẫn vẽ điểm theo đặc trưng nhưng ghi lý do quy tắc.
- Dữ liệu bản đồ không khớp thống kê tham chiếu (dựng từ thống kê cũ): coi như không có bản đồ.

## Yêu cầu

### Yêu cầu chức năng

- **FR-37** (Cao): Hệ thống PHẢI hiển thị kiến trúc của mô hình được chọn dưới dạng mô hình 3D xoay được; mỗi khối ứng với một tầng thật, có kích thước không gian, số kênh và số tham số đọc từ chính mô hình đã tải, và tổng tham số các khối PHẢI bằng số tham số của mô hình.
- **FR-38** (Cao): KHI người dùng trỏ hoặc chạm vào một khối, hệ thống PHẢI hiện tên tầng, kích thước đầu ra và số tham số của tầng đó.
- **FR-39** (TB): KHI người dùng chọn mô hình khác, mô hình 3D PHẢI dựng lại theo mô hình đó; mô hình không có cổng chú ý, CBAM tầng đáy hay giám sát sâu thì không có khối tương ứng, và đầu ra phụ PHẢI được ghi là chỉ dùng khi huấn luyện.
- **FR-40** (Cao): KHI đã chạy một ảnh ở trang Bên trong M4, hệ thống PHẢI dán bản đồ đặc trưng của từng khối mã hóa, bản đồ của từng cổng chú ý và kết quả phân đoạn của chính ảnh đó lên các khối tương ứng của mô hình 3D.
- **FR-41** (Cao): KHI kết quả phân đoạn có điểm khác lạ và mô hình có dữ liệu bản đồ, hệ thống PHẢI vẽ bản đồ ảnh lạ 3D gồm tâm, các ảnh tham chiếu, ảnh hiện tại và hai mặt cầu ngưỡng; khoảng cách tới tâm PHẢI là hàm đồng biến của điểm khác lạ, và một điểm nằm ngoài mặt cầu lạ khi và chỉ khi điểm khác lạ vượt ngưỡng lạ.
- **FR-42** (TB): Bản đồ ảnh lạ PHẢI hiện các nhóm ảnh đánh giá chưa dùng để hiệu chỉnh bằng màu riêng khi dữ liệu bản đồ có, và PHẢI ghi rõ chỉ khoảng cách tới tâm có ý nghĩa.
- **FR-43** (TB): Hệ thống PHẢI dựng dữ liệu bản đồ của một mô hình bằng một lệnh và lưu cạnh mô hình; điểm khác lạ tính lại từ dữ liệu bản đồ PHẢI khớp thống kê tham chiếu đã lưu, nếu không khớp thì bỏ dữ liệu bản đồ.
- **FR-44** (TB): Thẻ mô hình ảnh thật trên trang Mô hình & phương pháp PHẢI hiện Dice trên ảnh thật đã đo trong các tệp kết quả tái lập được, thay vì để trống.
- **FR-45** (TB): Ở bề rộng từ 1280 điểm ảnh, thẻ chọn nguồn ảnh và thanh chọn lớp hiển thị của trang Phân đoạn PHẢI nằm trên một dòng.
- **FR-46** (TB): KHI người dùng bật giảm chuyển động, mọi khung 3D KHÔNG ĐƯỢC tự xoay hay chạy hiệu ứng mở; KHI máy không vẽ được 3D, mọi khung 3D PHẢI hiện thay thế tĩnh mang cùng thông tin.

- **FR-47** (TB): Đoạn chú thích giải thích của mỗi phần PHẢI được thu vào một biểu tượng thông tin nhỏ cạnh tiêu đề phần đó; KHI người dùng trỏ chuột, chạm hoặc chuyển tiêu điểm bàn phím vào biểu tượng, hệ thống PHẢI hiện đầy đủ nội dung đó. Cảnh báo an toàn, số liệu kết quả và dòng trạng thái KHÔNG ĐƯỢC thu vào biểu tượng.

- **FR-48** (TB): Các trường ít dùng có giá trị mặc định (kích thước điểm ảnh, chỉ giữ vùng liên thông lớn nhất, lưu ca; tốc độ học, batch, kích thước ảnh, kênh cơ sở, tên lần chạy) PHẢI nằm trong mục "Tùy chọn nâng cao" thu gọn mặc định và vẫn chỉnh được khi mở.
- **FR-49** (TB): KHI người dùng chưa chọn giao diện, hệ thống PHẢI dùng giao diện tối nền galaxy (nền xanh đen có sao mờ và vầng sáng xanh ngọc) mà không tải tài nguyên từ Internet; chữ trên nền PHẢI đạt tỉ lệ tương phản tối thiểu 4,5 : 1.

### Yêu cầu phi chức năng

- **NFR-12** (Cao): Các khung 3D mới PHẢI chạy offline bằng thư viện đóng gói sẵn, và KHÔNG ĐƯỢC làm thời gian phân đoạn mỗi ảnh tăng quá 1 ms.
- **NFR-13** (TB): Khung 3D PHẢI dùng được bằng bàn phím (lấy được tiêu điểm, phím mũi tên xoay, phím Home đặt lại góc nhìn) và có mô tả thay thế cho trình đọc màn hình.

### Thực thể chính

- **Mô tả kiến trúc** (của một mô hình): danh sách tầng (loại, mức, cao, rộng, kênh, số tham số) và các cạnh nối.
- **Dữ liệu bản đồ ảnh lạ** (của một mô hình): phép chiếu 3D, vị trí và điểm khác lạ của từng ảnh tham chiếu và ảnh đánh giá, nhãn nhóm.

## Tiêu chí thành công

- **SC-01**: 100% khối trong mô hình 3D của bảy mô hình có sẵn khớp kích thước đầu ra của tầng thật, và tổng tham số khớp đúng từng tham số.
- **SC-02**: Trên mọi ảnh đánh giá có trong dữ liệu bản đồ, vị trí trong hoặc ngoài mặt cầu lạ khớp với mức cảnh báo ở 100% ảnh.
- **SC-03**: Khung 3D đầu tiên của trang Mô hình & phương pháp hiện ra trong vòng 3 giây sau khi mở trang trên máy không có GPU.
- **SC-04**: Thời gian xử lý mỗi ảnh không tăng quá 1 ms khi kèm vị trí trên bản đồ ảnh lạ.

## Giả định

- Thư viện 3D đã đóng gói sẵn trong phần mềm (đang dùng cho bề mặt xác suất) được dùng lại; không thêm thư viện mới.
- Dữ liệu bản đồ chỉ chứa tọa độ và điểm số của ảnh, không chứa ảnh, nên được phép lưu cả cho ảnh của bộ dữ liệu có giấy phép CC BY 4.0.
- Ngoài phạm vi: mô phỏng 3D thể tích khối u (ảnh siêu âm 2D không có độ sâu), in mô hình 3D, xuất tệp 3D.
