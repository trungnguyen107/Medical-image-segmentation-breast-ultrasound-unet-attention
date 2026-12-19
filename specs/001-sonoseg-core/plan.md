# Kế hoạch (đặc tả ngược): SonoSeg – đặc tả nền

**Mã**: `001-sonoseg-core` | **Ngày**: 2026-12-19 | **Đặc tả**: [spec.md](./spec.md)

Phần mềm đã có trước đặc tả, nên tệp này không lập kế hoạch làm mới mà ghi lại cách hiện thực và cách kiểm chứng để đặc tả nối được với mã. Thiết kế chi tiết nằm trong SRS (`docs/SRS_SonoSeg.docx`, mục 5).

## Bối cảnh kỹ thuật

- Python 3.10+, Flask, SQLite, PyTorch CPU; giao diện JavaScript thuần, three.js và phông chữ đóng gói cục bộ.
- Mô-đun: `models.py` (M1–M4), `trainer.py` (huấn luyện, đánh giá), `dataset_tools.py` và `real_data.py` (dữ liệu), `app.py` (máy chủ và API), `static/` (giao diện).
- Kiểm thử: pytest với CSDL tạm (`tests/test_api.py`), kiểm thử đơn vị (`test_metrics.py`, `test_real_data.py`), kiểm thử tiêu chí thành công (`test_success_criteria.py`).

## Kiểm tra hiến chương

| Nguyên tắc | Kết quả | Ghi chú |
| --- | --- | --- |
| I. Đặc tả là nguồn sự thật | Đạt | spec.md là bản EARS của SRS; sửa hành vi phải sửa spec trước |
| II. Kiểm thử trước | Ngoại lệ có ghi | Mã có trước đặc tả nên các ca không qua bước đỏ; bù bằng đọc lại từng ca (checklist CHK009) |
| III. Trung thực khoa học | Đạt sau rà soát | Số liệu M4-MIX trước đây chép tay trong README; nay sinh từ `results/web_model_eval.json` |
| IV. Offline và riêng tư | Đạt | NFR-02…NFR-04 có ca kiểm thử |
| V. An toàn khi dùng | Đạt sau rà soát | Phiếu kết quả từng ghi sai "mô hình huấn luyện trên ảnh mô phỏng" cho cả M4-MIX; đã sửa theo mô hình |
| VI. Nhẹ và đơn giản | Đạt | 0,5 triệu tham số, ~15 ms/ảnh trên CPU |
| VII. Tái lập | Đạt | mỗi thí nghiệm có một lệnh trong README |

## Kiểm chứng tiêu chí thành công và yêu cầu phi chức năng

| Mục | Lệnh đo | Tệp kết quả, trường | Ca kiểm thử |
| --- | --- | --- | --- |
| SC-01, NFR-06 | `python evaluate_web_model.py` | `results/web_model_eval.json`: `test.busbra+breast.dice`, `test.stu.dice` ≥ 0,80 | `test_success_criteria.py::test_sc01_001_web_model_accuracy` |
| SC-02, NFR-01 | đo trực tiếp trong ca kiểm thử | thời gian một lần phân đoạn ≤ 2 s; `inference_ms` ≤ 100 | `test_api.py::test_morphology_and_metrics_fields` |
| SC-03, NFR-02 | quét `templates/`, `static/` | không có URL ngoài | `test_sc03_001_no_external_resources` |
| NFR-03 | đọc `app.py` | host mặc định 127.0.0.1, giới hạn 64 MB | `test_nfr03_local_only_and_size_limit` |
| NFR-04 | lược đồ CSDL | bảng `cases` không có cột định danh; xóa được tất cả | `test_api.py::test_cases_filter_delete_clear` |
| NFR-05 | đọc giao diện | dòng "không dùng chẩn đoán" trên trang và phiếu | `test_nfr05_research_only_notice` |
| NFR-08 | gửi tệp hỏng | báo lỗi 400, máy chủ chạy tiếp | `test_api.py::test_segment_upload_rgb_and_errors` |
| NFR-11 | `git ls-files` | không có ảnh BUSI trong kho | `test_nfr11_no_unlicensed_dataset_in_repo` |
