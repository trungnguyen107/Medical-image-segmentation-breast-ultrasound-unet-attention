# Ma trận truy vết yêu cầu ↔ kiểm thử

Tệp này do `python tools/spec_check.py --write` sinh ra; không sửa tay.

36 yêu cầu: 26 có ca kiểm thử tự động, 5 kiểm tra thủ công, 5 chưa có. Lỗi: 5. Cảnh báo: 0.

| Yêu cầu | Đặc tả | Ưu tiên | Ca kiểm thử | Nhiệm vụ |
| --- | --- | --- | --- | --- |
| FR-01 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_segment_upload_rgb_and_errors` |  |
| FR-02 | 001-sonoseg-core | Cao | `test_api.py::test_health_models_stats` |  |
| FR-03 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_segment_upload_rgb_and_errors` |  |
| FR-04 | 001-sonoseg-core | TB | `test_api.py::test_postprocess_keeps_one_region` |  |
| FR-05 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case` |  |
| FR-06 | 001-sonoseg-core | Cao | `test_metrics.py::test_identical_masks`<br>`test_metrics.py::test_disjoint_masks`<br>`test_metrics.py::test_hd95_shift` |  |
| FR-07 | 001-sonoseg-core | TB | `test_api.py::test_segment_db_image_saves_case` |  |
| FR-08 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case` |  |
| FR-09 | 001-sonoseg-core | TB | thủ công: bấm "Phiếu kết quả", in thử ra PDF khổ A4, xem dòng cảnh báo ở chân phiếu. |  |
| FR-10 | 001-sonoseg-core | TB | `test_api.py::test_compare_robustness_batch` |  |
| FR-11 | 001-sonoseg-core | TB | `test_api.py::test_anatomy_m4_and_baseline` |  |
| FR-12 | 001-sonoseg-core | TB | `test_api.py::test_ablation_matrix_and_image` |  |
| FR-13 | 001-sonoseg-core | TB | `test_api.py::test_compare_robustness_batch` |  |
| FR-14 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case` |  |
| FR-15 | 001-sonoseg-core | Cao | `test_api.py::test_health_models_stats` |  |
| FR-16 | 001-sonoseg-core | Cao | `test_api.py::test_images_and_detail` |  |
| FR-17 | 001-sonoseg-core | TB | `test_api.py::test_upload_to_db_and_delete` |  |
| FR-18 | 001-sonoseg-core | Cao | `test_api.py::test_import_stu_real_split`<br>`test_real_data.py::test_import_folders_dedup_and_progress`<br>`test_real_data.py::test_cross_dataset_duplicates_skipped`<br>`test_real_data.py::test_patient_level_split_and_holdout`<br>`test_real_data.py::test_load_split_real_excludes_synthetic_and_stu`<br>`test_real_data.py::test_label_normalisation_and_errors` |  |
| FR-19 | 001-sonoseg-core | Cao | `test_real_data.py::test_split_map_follows_experiment` |  |
| FR-20 | 001-sonoseg-core | TB | `test_api.py::test_real_progress_and_origin_filter`<br>`test_real_data.py::test_import_folders_dedup_and_progress` |  |
| FR-21 | 001-sonoseg-core | Cao | `test_api.py::test_train_short_run` |  |
| FR-22 | 001-sonoseg-core | Cao | `test_api.py::test_train_short_run` |  |
| FR-23 | 001-sonoseg-core | TB | `test_api.py::test_train_short_run` |  |
| FR-24 | 001-sonoseg-core | Cao | `test_api.py::test_evaluate` |  |
| FR-25 | 001-sonoseg-core | Cao | `test_api.py::test_stu_finetuned_model_not_scored_on_stu` |  |
| FR-26 | 001-sonoseg-core | TB | thủ công: mở trang Đánh giá, xem bảng xếp hạng có M1–M4 và M4-MIX, bốn loại biểu đồ hiển thị đủ ở chế độ sáng và tối. |  |
| FR-27 | 001-sonoseg-core | TB | `test_api.py::test_experiment_results_served` |  |
| FR-28 | 001-sonoseg-core | TB | `test_api.py::test_related_work_page_data` |  |
| FR-29 | 001-sonoseg-core | Thấp | thủ công: mở trang Mô hình & phương pháp, xem đủ bốn mô hình và sơ đồ luồng xử lý. |  |
| FR-30 | 001-sonoseg-core | TB | thủ công: chụp màn hình Playwright ở 390 và 1600 điểm ảnh, sáng và tối; không có thanh cuộn ngang. |  |
| FR-31 | 002-ood-warning | Cao | **thiếu** | T006, T007, T011, T012, T018 |
| FR-32 | 002-ood-warning | Cao | thủ công: phân đoạn một ảnh chụp màu trên trang Phân đoạn, thấy khung cảnh báo màu hổ phách cạnh mức tin cậy và trên phiếu kết quả. | T006, T013 |
| FR-33 | 002-ood-warning | Cao | **thiếu** | T005, T008, T011 |
| FR-34 | 002-ood-warning | TB | **thiếu** | T004, T009, T011 |
| FR-35 | 002-ood-warning | TB | **thiếu** | T003, T004, T011, T015 |
| FR-36 | 002-ood-warning | TB | **thiếu** | T010, T014, T018 |

## Nhiệm vụ

| Đặc tả | Trạng thái | Xong / tổng |
| --- | --- | --- |
| 001-sonoseg-core | Đã triển khai, giữ làm nguồn sự thật | 0 / 0 |
| 002-ood-warning | Bản nháp | 0 / 19 |

## Lỗi và cảnh báo

- Lỗi: FR-31 (002-ood-warning) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công
- Lỗi: FR-33 (002-ood-warning) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công
- Lỗi: FR-34 (002-ood-warning) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công
- Lỗi: FR-35 (002-ood-warning) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công
- Lỗi: FR-36 (002-ood-warning) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công
