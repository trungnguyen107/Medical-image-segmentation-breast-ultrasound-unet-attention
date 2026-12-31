# Nhiệm vụ: Mô hình 3D và hoàn thiện giao diện

**Đầu vào**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/api-3d.md](./contracts/api-3d.md)

Ký hiệu: `[P]` làm song song được; `[US1]` … câu chuyện người dùng trong spec. Kiểm thử đứng trước mã và phải chạy **đỏ** trước.

## Giai đoạn 1: Chuẩn bị

- [x] T001 Tạo nhánh `003-giao-dien-3d` (nguyên tắc quy trình 7 của hiến chương 1.1.0)
- [x] T002 Thử nghiệm chọn phép chiếu bản đồ và thang bán kính, ghi `research.md` và `results/ood_map_research.json` (`python viz3d.py research`) (FR-41, FR-43)
- [x] T003 Ghi dữ liệu ảnh thật BUS-BRA, BrEaST vào `.gitignore` như STU (không đưa ảnh vào kho)

## Giai đoạn 2: Kiểm thử (viết trước, phải đỏ)

- [x] T004 [P] [US1] Test `arch()`: khối khớp `models.trace`, tổng tham số khớp, đủ 7 mô hình (FR-37, SC-01@003)
- [x] T005 [P] [US1] Test `arch()` theo thành phần: M1 không có cổng, CBAM, đầu ra phụ; M4 có 4 cổng, CBAM, 3 đầu ra phụ đánh dấu chỉ khi huấn luyện (FR-39)
- [x] T006 [P] [US1] Test API mô tả kiến trúc: M4, M1, mô hình không có → 404 (FR-37, FR-39)
- [x] T007 [P] [US3] Test thang bán kính: đồng biến, bằng 1 tại ngưỡng lạ, chặn ở rìa (FR-41)
- [x] T008 [P] [US3] Test dựng – lưu – đọc dữ liệu bản đồ; bỏ qua khi lệch thống kê (FR-43)
- [x] T009 [P] [US3] Test dữ liệu bản đồ của M1–M4, M4-MIX đọc được và mọi điểm đánh giá nằm đúng phía mặt cầu lạ (FR-41, FR-43, SC-02@003)
- [x] T010 [P] [US3] Test vị trí ảnh: nhiễu ngoài mặt cầu lạ, ảnh mô phỏng trong; chi phí dưới 1 ms (FR-41, NFR-12, SC-04@003)
- [x] T011 [P] [US3] Test API bản đồ và trường vị trí trong kết quả phân đoạn; M4-STU không có bản đồ (FR-41, FR-42)
- [x] T012 [P] [US4] Test API danh sách mô hình có Dice ảnh thật của M4-MIX khớp tệp kết quả (FR-44)
- [x] T013 [US1–US4] Test giao diện qua Playwright: khung kiến trúc hiện ≤ 3 s, trỏ vào khối thấy nhãn, bàn phím xoay và đặt lại, đổi sang M1; trang Bên trong M4 dán bản đồ; bản đồ ảnh lạ có chú thích; thanh công cụ một dòng ở 1280 điểm ảnh; giảm chuyển động tắt tự xoay; không WebGL thì có thay thế tĩnh (FR-38, FR-39, FR-40, FR-42, FR-45, FR-46, NFR-13, SC-03@003)
- [x] T014 Test hồi quy: hai tiến trình khởi tạo CSDL cùng lúc không lỗi (đặc tả 001, NFR-08)

## Giai đoạn 3: Mã

- [x] T015 [US1] `viz3d.arch()` đọc kiến trúc bằng móc forward (FR-37, FR-39)
- [x] T016 [US3] `viz3d.radial`, `basis`, `place`, `build_map`, `save_map`, `read_map`, `locate`, `payload`; CLI `build` (FR-41, FR-42, FR-43)
- [x] T017 Dựng `weights/final/M1–M4.oodmap.npz`, `weights/real/M4-MIX.oodmap.npz` (FR-43)
- [x] T018 `app.py`: `/api/arch`, `/api/ood_map`, `ood.map` trong `/api/segment`, `real_eval` trong `/api/models` (FR-37, FR-41, FR-44)
- [x] T019 [US1] `static/arch3d.js`: khối, cạnh, nhãn khi trỏ, bàn phím, thay thế bảng; trang Mô hình có hộp chọn mô hình (FR-37, FR-38, FR-39, FR-46, NFR-13)
- [x] T020 [US2] Dán bản đồ đặc trưng lên khối ở trang Bên trong M4 (FR-40)
- [x] T021 [US3] `static/oodmap3d.js`: mặt cầu ngưỡng, nhóm điểm, ảnh hiện tại, chú thích, thay thế một chiều (FR-41, FR-42, FR-46)
- [x] T022 [US4] Thẻ chọn nguồn và thanh chọn lớp một dòng; thẻ mô hình hiện Dice ảnh thật; bỏ hình kiến trúc tĩnh bị tràn chữ (FR-44, FR-45)
- [x] T022b Sửa hai lỗi lộ ra khi chạy T013 trên CSDL nhỏ: dải ảnh trang Bên trong M4 và nút "Dùng ảnh mẫu" chọn trang ngẫu nhiên có thể rỗng nên không làm gì (FR-40)
- [x] T023 `db.init` chịu được hai tiến trình chạy cùng lúc (NFR-08)

## Giai đoạn 4: Hoàn thiện

- [x] T024 `python tools/spec_check.py --write`: 0 lỗi, 0 cảnh báo
- [x] T025 Chụp lại các trang ở chế độ sáng và tối, 390 và 1440 điểm ảnh; sửa lỗi bố cục thấy được
- [x] T026 Cập nhật README, SRS, báo cáo, slide theo số ca kiểm thử và yêu cầu mới

## Giai đoạn 5: Sửa đổi FR-47 – biểu tượng thông tin (nhánh `004-thong-tin-gon`)

- [x] T027 [US5] Test Playwright: chú thích kiến trúc 3D ẩn khỏi trang, trỏ chuột / Tab vào biểu tượng thông tin thì hiện, Esc đóng; mọi trang không còn đoạn chú thích nào hiện trực tiếp; cảnh báo ảnh lạ vẫn hiện (FR-47)
- [x] T028 [US5] Biểu tượng thông tin dùng chung và một khung thông tin nổi trong `static/app.js`, `static/style.css`; tự thu chú thích sau mỗi lần vẽ trang (FR-47)
- [x] T029 Bản đồ ảnh lạ: chuyển câu "chỉ khoảng cách tới tâm có ý nghĩa" vào biểu tượng thông tin; chỉnh ca kiểm thử FR-42 đọc câu này từ khung thông tin (FR-42, FR-47)

- [x] T030 [US5] Test Playwright: trường ít dùng ẩn khi tải trang, mở "Tùy chọn nâng cao" thì chỉnh được và phân đoạn dùng giá trị mới; lần đầu mở phần mềm là giao diện tối galaxy, chữ đạt tương phản 4,5 : 1 (FR-48, FR-49)
- [x] T031 [US5] Gom trường ít dùng vào mục "Tùy chọn nâng cao" ở trang Phân đoạn và Huấn luyện (FR-48)
- [x] T032 [US5] Nền galaxy và thẻ trong mờ; giao diện tối là mặc định (FR-49)

## Ghi chú thực hiện

- Sau khi T013 chạy đỏ, ca kiểm thử được chỉnh hai chỗ về cách thao tác, không đổi điều được khẳng định: cuộn khung kiến trúc vào màn hình trước khi trỏ chuột (khung nằm dưới mép màn hình), và so góc nhìn sau phím Home với góc nhìn ban đầu do khung ghi lại (vì khung tự xoay trước khi ca kiểm thử bấm phím). Kiểm tra dán bản đồ đổi từ "đúng 9 khối" sang "có đủ 4 khối mã hóa, 4 cổng và đầu ra", vì bản cài đặt dán thêm ảnh đầu vào, tầng đáy, CBAM và đầu ra phụ.
- T014 (hồi quy CSDL) đỏ trên mã cũ khi tám tiến trình cùng xuất phát; không đồng bộ xuất phát thì lỗi chỉ thỉnh thoảng xảy ra.
- FR-47: ca kiểm thử FR-42 được chỉnh để đọc câu "chỉ khoảng cách tới tâm có ý nghĩa" từ khung thông tin thay vì trên trang, vì sửa đổi FR-47 chuyển câu này vào biểu tượng thông tin; điều được khẳng định không đổi.
- Lần chạy đầu của cổng tự động trên nhánh 003 bắt thêm một dạng thứ hai của cùng lỗi: trên máy Ubuntu của CI, nhiều tiến trình cùng chuyển CSDL sang chế độ WAL thì một tiến trình nhận "database is locked" (SQLite không chờ khóa cho lệnh này). Đã sửa bằng cách thử lại tối đa 5 giây; ca T014 được chỉnh để các tiến trình cùng xuất phát trước khi mở CSDL. Lỗi này không tái hiện được trên máy phát triển.
