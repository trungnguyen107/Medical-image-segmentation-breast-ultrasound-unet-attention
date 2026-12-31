# Checklist chất lượng đặc tả: Mô hình 3D và hoàn thiện giao diện

**Mục đích**: Kiểm tra đặc tả đủ và đúng trước khi lập kế hoạch
**Tạo**: 2027-01-01
**Đặc tả**: [spec.md](../spec.md)

`[x]` nghĩa là người rà soát đã xác nhận tiêu chí về chất lượng đặc tả, không có nghĩa là mã đã xong.

## Chất lượng nội dung

- [x] CHK001 Không có chi tiết cài đặt (ngôn ngữ, thư viện, API, tên tệp) trong câu chuyện, yêu cầu và tiêu chí thành công
- [x] CHK002 Tập trung vào giá trị cho người dùng: mỗi khung 3D trả lời một câu hỏi cụ thể (bảng đầu đặc tả)
- [x] CHK003 Người không chuyên đọc hiểu được; thuật ngữ có bảng giải thích
- [x] CHK004 Có đủ các mục bắt buộc: câu chuyện, trường hợp biên, yêu cầu, thực thể, tiêu chí thành công, giả định

## Độ đầy đủ của yêu cầu

- [x] CHK005 Không còn dấu [CẦN LÀM RÕ]
- [x] CHK006 Mỗi yêu cầu kiểm thử được (tổng tham số bằng nhau, trong/ngoài mặt cầu ⇔ mức lạ, 1280 điểm ảnh, 1 ms)
- [x] CHK007 Tiêu chí thành công đo được (100%, 3 giây, 1 ms)
- [x] CHK008 Tiêu chí thành công không phụ thuộc công nghệ
- [x] CHK009 Mỗi câu chuyện có tiêu chí chấp nhận
- [x] CHK010 Trường hợp biên đã nêu: không vẽ được 3D, mô hình huấn luyện trên web, ảnh bị loại theo quy tắc, dữ liệu bản đồ lệch
- [x] CHK011 Phạm vi rõ ràng: mục Giả định nêu những gì nằm ngoài phạm vi (thể tích 3D, xuất tệp 3D)
- [x] CHK012 Phụ thuộc đã nêu: thống kê tham chiếu của đặc tả 002, thư viện 3D đã đóng gói

## Sẵn sàng của tính năng

- [x] CHK013 Mọi yêu cầu chức năng có ca kiểm thử tương ứng (xem specs/traceability.md)
- [x] CHK014 Câu chuyện người dùng bao phủ ba khung 3D và phần sửa giao diện
- [x] CHK015 Tính năng đạt các tiêu chí thành công (kiểm bằng tests/test_viz3d.py)
- [x] CHK016 Không còn chi tiết cài đặt rò vào đặc tả (spec_check không cảnh báo)
