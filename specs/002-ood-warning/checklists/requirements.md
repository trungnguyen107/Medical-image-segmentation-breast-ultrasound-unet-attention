# Checklist chất lượng đặc tả: Cảnh báo ảnh lạ

**Mục đích**: Kiểm tra đặc tả đủ và đúng trước khi lập kế hoạch (bước `specify` / `clarify` của Spec Kit)
**Tạo**: 2026-12-12 (bỏ sót ở lần đầu) | **Rà soát**: 2026-12-19
**Đặc tả**: [spec.md](../spec.md)

`[x]` nghĩa là người rà soát đã xác nhận tiêu chí về chất lượng đặc tả, không có nghĩa là mã đã xong.

## Chất lượng nội dung

- [x] CHK001 Không có chi tiết cài đặt (ngôn ngữ, thư viện, API, tên tệp) trong câu chuyện, yêu cầu và tiêu chí thành công
    Lần rà soát 2026-12-19 phát hiện FR-31, FR-35, FR-36, các tiêu chí chấp nhận và SC-01…SC-04 nêu tên trường `ood`, `/api/segment`, `ket_qua.csv`, `python ood_eval.py`; đã chuyển sang plan.md, data-model.md và contracts/.
- [x] CHK002 Tập trung vào giá trị cho người dùng (không tin nhầm kết quả sai)
- [x] CHK003 Người không chuyên đọc hiểu được; thuật ngữ có bảng giải thích
    Bảng Thuật ngữ được thêm khi rà soát để thống nhất "bình thường / hơi lạ / lạ / chưa xác định" giữa đặc tả, giao diện, SRS.
- [x] CHK004 Có đủ các mục bắt buộc: câu chuyện, trường hợp biên, yêu cầu, thực thể, tiêu chí thành công, giả định

## Độ đầy đủ của yêu cầu

- [x] CHK005 Không còn dấu [CẦN LÀM RÕ]
- [x] CHK006 Mỗi yêu cầu kiểm thử được và không mơ hồ (ngưỡng 20%, độ lệch chuẩn 4, phân vị 95/99 đều có số)
- [x] CHK007 Tiêu chí thành công đo được (5%, 95%, 5 ms, so sánh Dice)
- [x] CHK008 Tiêu chí thành công không phụ thuộc công nghệ
- [x] CHK009 Mỗi câu chuyện có tiêu chí chấp nhận; FR-32 có tiêu chí chấp nhận riêng cho giao diện và phiếu kết quả (thêm khi rà soát)
- [x] CHK010 Trường hợp biên đã nêu: ảnh đồng màu, ô Doppler, ảnh quá nhỏ, thống kê hỏng
- [x] CHK011 Phạm vi rõ ràng: mục Giả định nêu những gì nằm ngoài phạm vi
- [x] CHK012 Phụ thuộc và giả định đã nêu: tập tham chiếu lấy từ tập kiểm tra, trọng số không đổi

## Sẵn sàng của tính năng

- [x] CHK013 Mọi yêu cầu chức năng có tiêu chí chấp nhận hoặc ca kiểm thử tương ứng (xem specs/traceability.md)
- [x] CHK014 Câu chuyện người dùng bao phủ luồng chính: một ảnh, hàng loạt, dựng lại thống kê
- [x] CHK015 Tính năng đạt các tiêu chí thành công (kiểm bằng tests/test_success_criteria.py)
- [x] CHK016 Không còn chi tiết cài đặt rò vào đặc tả (spec_check không cảnh báo)
