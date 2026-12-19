# Nhiệm vụ: Cảnh báo ảnh lạ

**Đầu vào**: [spec.md](./spec.md), [plan.md](./plan.md), [data-model.md](./data-model.md), [contracts/segment-ood.md](./contracts/segment-ood.md)

Ký hiệu: `[P]` làm song song được (khác tệp, không phụ thuộc nhau); `[US1]` … câu chuyện người dùng trong spec. Việc viết kiểm thử luôn đứng trước việc viết mã và phải chạy **đỏ** trước.

## Giai đoạn 1: Chuẩn bị

- [x] T001 Đăng ký dấu `req` cho pytest trong `tests/conftest.py`
- [x] T002 [P] Tạo khung `ood.py` (hằng số, chữ ký hàm, chưa có thân) để test nhập được

## Giai đoạn 2: Nền tảng

- [x] T003 Viết test Ledoit–Wolf khớp scikit-learn và ma trận nghịch đảo đối xứng xác định dương trong `tests/test_ood.py` (FR-35)
- [x] T004 Viết test dựng thống kê: ngưỡng p99 ≥ p95 > 0, đọc lại tệp được, tệp sai số chiều bị bỏ qua trong `tests/test_ood.py` (FR-35, FR-34)

## Giai đoạn 3: Câu chuyện 1 – Biết khi nào không nên tin kết quả (P1)

### Kiểm thử (viết trước, phải đỏ)

- [x] T005 [P] [US1] Test `input_check`: ảnh màu → `color`, ảnh đồng màu → `flat`, ảnh siêu âm mô phỏng → không lý do (FR-33)
- [x] T006 [P] [US1] Test API: ảnh nhiễu với M4 → `out` kèm `message` tiếng Việt (FR-31, FR-32)
- [x] T007 [P] [US1] Test API: ảnh mô phỏng miền A chưa dùng hiệu chỉnh với M4 → `in` hoặc `borderline` (FR-31)
- [x] T008 [P] [US1] Test API: ảnh màu với M4-STU (chưa có thống kê) → `out` lý do `color` (FR-33)
- [x] T009 [P] [US1] Test API: ảnh xám với M4-STU → `unknown`, phân đoạn vẫn thành công (FR-34)

### Mã

- [x] T011 [US1] `ood.input_check`, `ood.ledoit_wolf`, `ood.fit_reference`, `ood.load_reference`, `ood.assess` trong `ood.py` (FR-31, FR-33, FR-34, FR-35)
- [x] T012 [US1] `decode_upload` ghi tỉ lệ điểm ảnh màu; `infer` lấy đặc trưng tầng đáy của lượt đầu; `/api/segment` trả `ood` trong `app.py` (FR-31)
- [x] T013 [US1] Khung cảnh báo cạnh mức tin cậy và trên phiếu kết quả trong `static/app.js`, `static/style.css` (FR-32)

**Điểm dừng**: T005–T009 xanh; câu chuyện 1 dùng được độc lập.

## Giai đoạn 4: Câu chuyện 2 – Lọc ảnh lạ khi chạy hàng loạt (P2)

- [x] T010 [US2] Test: lô có ảnh nhiễu → cột `muc_khac_la = out` trong `ket_qua.csv` (FR-36)
- [x] T014 [US2] `/api/batch` trả `ood` từng ảnh, thêm hai cột CSV và `summary.ood_out` trong `app.py`; hiện số ảnh lạ trên trang Hàng loạt (FR-36)

## Giai đoạn 5: Câu chuyện 3 – Dựng lại thống kê (P3)

- [x] T015 [US3] CLI `python ood.py build --synthetic …` và `--real …`, ghi `results/ood_split.json` (FR-35)
- [x] T016 [US3] Dựng 5 tệp thống kê M1–M4, M4-MIX và đưa vào `weights/`

## Giai đoạn 6: Đánh giá và hoàn thiện

- [x] T017 `ood_eval.py` đo SC-01…SC-04, ghi `results/ood_results.json`
- [x] T018 Chạy `python tools/spec_check.py --write`, sửa mọi lỗi; cập nhật README, SRS (FR-31…FR-36), báo cáo, slide
- [x] T019 Đổi trạng thái spec sang "Đã triển khai"

## Giai đoạn 7: Rà soát quy trình (2026-12-19)

Lần rà soát đối chiếu repo với các bước của Spec Kit; chi tiết trong `specs/audit-2026-12-19.md`.

- [x] T020 Viết `checklists/requirements.md` – bước kiểm chất lượng đặc tả bị bỏ sót khi `specify`
- [x] T021 Bỏ chi tiết cài đặt khỏi spec.md, thêm bảng thuật ngữ, thêm tiêu chí chấp nhận giao diện cho FR-32
- [x] T022 Đưa phép so sánh 6 phương án vào `ood_eval.py --compare`, thêm `assert` số chiều, thay bảng research.md bằng số liệu tái lập (FR-35)
- [x] T023 [P] Ca kiểm thử Playwright cho FR-32: khung cảnh báo trên trang và trên phiếu kết quả
- [x] T024 [P] Ca kiểm thử SC-01…SC-04 đọc `results/ood_results.json` và tự so ngưỡng; SC-03 đo lại trực tiếp
- [x] T025 Bổ sung trường `ms` vào data-model.md và hợp đồng (mã đã trả trường này nhưng tài liệu thiếu) (FR-31)
- [x] T026 Mở rộng `tools/spec_check.py`: SC, NFR, FR ↔ nhiệm vụ, checklist, cảnh báo chi tiết cài đặt
- [x] T027 Quy trình tích hợp liên tục chạy kiểm thử và spec_check trên Ubuntu và Windows
- [x] T028 Sửa lỗi CI phát hiện: bảng kê nhận nhầm mặt nạ làm ảnh khi ảnh và mặt nạ trùng tên ở hai thư mục (phụ thuộc thứ tự os.walk) – ca kiểm thử đỏ trước, rồi sửa `real_data.py`
- [x] T029 Sửa lỗi CI phát hiện: đường dẫn khác ổ đĩa trên Windows làm `/api/health` và huấn luyện lỗi – ca kiểm thử đỏ trước, rồi thêm `db.relpath`

## Phụ thuộc

```text
T001 → T002 → T003, T004 → (T005…T010 song song) → T011 → T012 → T013
                                                    T011 → T014
                                                    T011 → T015 → T016 → T017 → T018 → T019
```
