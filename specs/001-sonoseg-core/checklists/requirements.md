# Checklist chất lượng đặc tả: SonoSeg – đặc tả nền

**Mục đích**: Kiểm tra đặc tả ngược đủ và đúng so với SRS và mã nguồn
**Tạo**: 2026-12-19 (lần rà soát quy trình)
**Đặc tả**: [spec.md](../spec.md)

`[x]` nghĩa là người rà soát đã xác nhận tiêu chí về chất lượng đặc tả, không có nghĩa là mã đã xong.

## Chất lượng nội dung

- [x] CHK001 Yêu cầu không nêu đường dẫn API, mã HTTP hay tên tệp
    Lần rà soát bỏ `/api/...`, mã 400/409, `results/mix_split.json`, `ket_qua.csv`, "dHash" khỏi đặc tả; các chi tiết này nằm ở plan.md và SRS mục 5.
- [x] CHK002 Thuật ngữ chuyên môn (Dice, HD95, Attention Gate) là của người dùng nghiên cứu, được SRS mục 1.3 định nghĩa
- [x] CHK003 Có đủ các mục bắt buộc

## Độ đầy đủ của yêu cầu

- [x] CHK004 Đủ 30 yêu cầu chức năng và 11 yêu cầu phi chức năng của SRS (NFR được thêm khi rà soát; bản đầu chỉ có FR)
- [x] CHK005 Mỗi yêu cầu kiểm thử được hoặc có dòng "Kiểm tra thủ công"
- [x] CHK006 Tiêu chí thành công đo được và không phụ thuộc công nghệ (viết lại khi rà soát; bản đầu nêu lệnh và tên trường)
- [x] CHK007 Trường hợp biên đã nêu
- [x] CHK008 Không còn dấu [CẦN LÀM RÕ]

## Sẵn sàng

- [x] CHK009 Mỗi ca kiểm thử gắn mã yêu cầu thật sự kiểm chứng nội dung yêu cầu đó
    Lần rà soát đọc lại từng ca: FR-02, FR-04, FR-05, FR-07, FR-14, FR-21, FR-24 trước đây được gắn vào ca chỉ kiểm một phần (FR-04 thậm chí đạt "suông"); đã bổ sung ca kiểm thử.
- [x] CHK010 Mọi tiêu chí thành công có ca kiểm thử đọc số đo đã lưu
