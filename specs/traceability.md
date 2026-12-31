# Ma trận truy vết yêu cầu ↔ kiểm thử

Tệp này do `python tools/spec_check.py --write` sinh ra; không sửa tay.

73 mục (FR, NFR, SC): 67 có ca kiểm thử tự động, 6 kiểm tra thủ công, 0 chưa có. Lỗi: 0. Cảnh báo: 0.

| Mã | Đặc tả | Ưu tiên | Ca kiểm thử | Nhiệm vụ |
| --- | --- | --- | --- | --- |
| FR-01 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_segment_upload_rgb_and_errors` |  |
| FR-02 | 001-sonoseg-core | Cao | `test_api.py::test_health_models_stats`<br>`test_api.py::test_threshold_is_clamped` |  |
| FR-03 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_segment_upload_rgb_and_errors` |  |
| FR-04 | 001-sonoseg-core | TB | `test_api.py::test_postprocess_keeps_one_region` |  |
| FR-05 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_morphology_and_metrics_fields` |  |
| FR-06 | 001-sonoseg-core | Cao | `test_api.py::test_morphology_and_metrics_fields`<br>`test_metrics.py::test_identical_masks`<br>`test_metrics.py::test_disjoint_masks`<br>`test_metrics.py::test_hd95_shift` |  |
| FR-07 | 001-sonoseg-core | TB | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_no_tumour_reported` |  |
| FR-08 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case` |  |
| FR-09 | 001-sonoseg-core | TB | thủ công: bấm "Phiếu kết quả", in thử ra PDF khổ A4, xem dòng cảnh báo ở chân phiếu. |  |
| FR-10 | 001-sonoseg-core | TB | `test_api.py::test_compare_robustness_batch` |  |
| FR-11 | 001-sonoseg-core | TB | `test_api.py::test_anatomy_m4_and_baseline` |  |
| FR-12 | 001-sonoseg-core | TB | `test_api.py::test_ablation_matrix_and_image` |  |
| FR-13 | 001-sonoseg-core | TB | `test_api.py::test_compare_robustness_batch` |  |
| FR-14 | 001-sonoseg-core | Cao | `test_api.py::test_segment_db_image_saves_case`<br>`test_api.py::test_cases_filter_delete_clear` |  |
| FR-15 | 001-sonoseg-core | Cao | `test_api.py::test_health_models_stats` |  |
| FR-16 | 001-sonoseg-core | Cao | `test_api.py::test_images_and_detail` |  |
| FR-17 | 001-sonoseg-core | TB | `test_api.py::test_upload_to_db_and_delete` |  |
| FR-18 | 001-sonoseg-core | Cao | `test_api.py::test_import_stu_real_split`<br>`test_real_data.py::test_import_folders_dedup_and_progress`<br>`test_real_data.py::test_cross_dataset_duplicates_skipped`<br>`test_real_data.py::test_patient_level_split_and_holdout`<br>`test_real_data.py::test_load_split_real_excludes_synthetic_and_stu`<br>`test_real_data.py::test_label_normalisation_and_errors`<br>`test_real_data.py::test_manifest_same_name_in_image_and_mask_folders` |  |
| FR-19 | 001-sonoseg-core | Cao | `test_real_data.py::test_split_map_follows_experiment` |  |
| FR-20 | 001-sonoseg-core | TB | `test_api.py::test_real_progress_and_origin_filter`<br>`test_real_data.py::test_import_folders_dedup_and_progress` |  |
| FR-21 | 001-sonoseg-core | Cao | `test_api.py::test_train_short_run`<br>`test_api.py::test_train_can_stop_and_eval_reports_time_hd95` |  |
| FR-22 | 001-sonoseg-core | Cao | `test_api.py::test_train_short_run` |  |
| FR-23 | 001-sonoseg-core | TB | `test_api.py::test_train_short_run` |  |
| FR-24 | 001-sonoseg-core | Cao | `test_api.py::test_evaluate`<br>`test_api.py::test_train_can_stop_and_eval_reports_time_hd95` |  |
| FR-25 | 001-sonoseg-core | Cao | `test_api.py::test_stu_finetuned_model_not_scored_on_stu` |  |
| FR-26 | 001-sonoseg-core | TB | thủ công: mở trang Đánh giá, xem bảng xếp hạng có M1–M4 và M4-MIX, bốn loại biểu đồ hiển thị đủ ở chế độ sáng và tối. |  |
| FR-27 | 001-sonoseg-core | TB | `test_api.py::test_experiment_results_served` |  |
| FR-28 | 001-sonoseg-core | TB | `test_api.py::test_related_work_page_data` |  |
| FR-29 | 001-sonoseg-core | Thấp | thủ công: mở trang Mô hình & phương pháp, xem đủ bốn mô hình và sơ đồ luồng xử lý. |  |
| FR-30 | 001-sonoseg-core | TB | thủ công: chụp màn hình Playwright ở 390 và 1600 điểm ảnh, sáng và tối; không có thanh cuộn ngang. |  |
| FR-31 | 002-ood-warning | Cao | `test_api.py::test_ood_noise_is_out`<br>`test_api.py::test_ood_unseen_synthetic_is_not_out` | T006, T007, T011, T012, T018, T025 |
| FR-32 | 002-ood-warning | Cao | `test_api.py::test_ood_noise_is_out`<br>`test_api.py::test_ood_warning_shown_in_ui_and_report` | T006, T013, T021, T023 |
| FR-33 | 002-ood-warning | Cao | `test_api.py::test_ood_color_photo_without_reference`<br>`test_ood.py::test_input_check_rules`<br>`test_ood.py::test_color_fraction_of_bgr_images` | T005, T008, T011 |
| FR-34 | 002-ood-warning | TB | `test_api.py::test_ood_unknown_without_reference_still_segments`<br>`test_ood.py::test_fit_save_read_reference` | T004, T009, T011 |
| FR-35 | 002-ood-warning | TB | `test_ood.py::test_ledoit_wolf_matches_sklearn_and_is_positive_definite`<br>`test_ood.py::test_fit_save_read_reference`<br>`test_success_criteria.py::test_research_table_matches_results` | T003, T004, T011, T015, T022 |
| FR-36 | 002-ood-warning | TB | `test_api.py::test_ood_columns_in_batch_csv` | T010, T014, T018 |
| FR-37 | 003-giao-dien-3d | Cao | `test_api.py::test_arch_endpoint`<br>`test_viz3d.py::test_arch_matches_trace`<br>`test_viz3d.py::test_arch_all_models_match_real_layers` | T004, T006, T015, T018, T019 |
| FR-38 | 003-giao-dien-3d | Cao | `test_api.py::test_3d_views_in_browser` | T013, T019 |
| FR-39 | 003-giao-dien-3d | TB | `test_api.py::test_arch_endpoint`<br>`test_api.py::test_3d_views_in_browser`<br>`test_viz3d.py::test_arch_reflects_components` | T005, T006, T013, T015, T019 |
| FR-40 | 003-giao-dien-3d | Cao | `test_api.py::test_3d_views_in_browser` | T013, T020 |
| FR-41 | 003-giao-dien-3d | Cao | `test_api.py::test_ood_map_endpoint_and_segment_position`<br>`test_viz3d.py::test_radial_is_monotonic_with_shell_at_t99`<br>`test_viz3d.py::test_map_shell_matches_level_for_all_eval_points`<br>`test_viz3d.py::test_locate_noise_outside_and_ultrasound_inside` | T002, T007, T009, T010, T011, T016, T018, T021 |
| FR-42 | 003-giao-dien-3d | TB | `test_api.py::test_ood_map_endpoint_and_segment_position`<br>`test_api.py::test_3d_views_in_browser` | T011, T013, T016, T021, T029, T029 |
| FR-43 | 003-giao-dien-3d | TB | `test_viz3d.py::test_build_save_read_map_and_reject_mismatch`<br>`test_viz3d.py::test_map_shell_matches_level_for_all_eval_points` | T002, T008, T009, T016, T017 |
| FR-44 | 003-giao-dien-3d | TB | `test_api.py::test_models_report_real_image_dice` | T012, T018, T022 |
| FR-45 | 003-giao-dien-3d | TB | `test_api.py::test_3d_views_in_browser` | T013, T022 |
| FR-46 | 003-giao-dien-3d | TB | `test_api.py::test_3d_views_in_browser` | T013, T019, T021 |
| FR-47 | 003-giao-dien-3d | TB | `test_api.py::test_info_icons_advanced_options_and_galaxy_theme` | T027, T028, T029 |
| FR-48 | 003-giao-dien-3d | TB | `test_api.py::test_info_icons_advanced_options_and_galaxy_theme` | T030, T031 |
| FR-49 | 003-giao-dien-3d | TB | `test_api.py::test_info_icons_advanced_options_and_galaxy_theme` | T030, T032 |
| NFR-01 | 001-sonoseg-core | Cao | `test_api.py::test_morphology_and_metrics_fields` |  |
| NFR-02 | 001-sonoseg-core | Cao | `test_success_criteria.py::test_sc03_001_no_external_resources` |  |
| NFR-03 | 001-sonoseg-core | Cao | `test_success_criteria.py::test_nfr03_local_only_and_size_limit` |  |
| NFR-04 | 001-sonoseg-core | Cao | `test_api.py::test_cases_filter_delete_clear` |  |
| NFR-05 | 001-sonoseg-core | Cao | `test_success_criteria.py::test_nfr05_research_only_notice` |  |
| NFR-06 | 001-sonoseg-core | Cao | `test_success_criteria.py::test_sc01_001_web_model_accuracy` |  |
| NFR-07 | 001-sonoseg-core | TB | thủ công: chạy Playwright qua 11 trang ở 390 và 1600 điểm ảnh, sáng và tối; đếm số lần nhấp từ Tổng quan tới Phân đoạn, Hàng loạt, Phiếu kết quả. |  |
| NFR-08 | 001-sonoseg-core | Cao | `test_api.py::test_segment_upload_rgb_and_errors`<br>`test_api.py::test_db_init_survives_two_processes_at_once` | T014, T023 |
| NFR-09 | 001-sonoseg-core | TB | `test_real_data.py::test_relpath_across_windows_drives` |  |
| NFR-10 | 001-sonoseg-core | TB | thủ công: đặt một tệp trọng số mới vào thư mục mô hình thật, khởi động lại, thấy mô hình trong danh sách; đối chiếu lệnh tái lập trong README. |  |
| NFR-11 | 001-sonoseg-core | Cao | `test_success_criteria.py::test_nfr11_no_unlicensed_dataset_in_repo` |  |
| NFR-12 | 003-giao-dien-3d | Cao | `test_viz3d.py::test_locate_is_cheap` | T010 |
| NFR-13 | 003-giao-dien-3d | TB | `test_api.py::test_3d_views_in_browser` | T013, T019 |
| SC-01@001 | 001-sonoseg-core |  | `test_success_criteria.py::test_sc01_001_web_model_accuracy` |  |
| SC-02@001 | 001-sonoseg-core |  | `test_api.py::test_morphology_and_metrics_fields` |  |
| SC-03@001 | 001-sonoseg-core |  | `test_success_criteria.py::test_sc03_001_no_external_resources` |  |
| SC-01@002 | 002-ood-warning |  | `test_success_criteria.py::test_sc01_002_false_alarm` |  |
| SC-02@002 | 002-ood-warning |  | `test_success_criteria.py::test_sc02_002_non_ultrasound` |  |
| SC-03@002 | 002-ood-warning |  | `test_success_criteria.py::test_sc03_002_overhead` |  |
| SC-04@002 | 002-ood-warning |  | `test_success_criteria.py::test_sc04_002_flags_weak_cases` |  |
| SC-01@003 | 003-giao-dien-3d |  | `test_viz3d.py::test_arch_all_models_match_real_layers` |  |
| SC-02@003 | 003-giao-dien-3d |  | `test_viz3d.py::test_map_shell_matches_level_for_all_eval_points` |  |
| SC-03@003 | 003-giao-dien-3d |  | `test_api.py::test_3d_views_in_browser` |  |
| SC-04@003 | 003-giao-dien-3d |  | `test_viz3d.py::test_locate_is_cheap` |  |

## Nhiệm vụ và checklist

| Đặc tả | Trạng thái | Nhiệm vụ xong / tổng | Checklist đạt / tổng |
| --- | --- | --- | --- |
| 001-sonoseg-core | Đã triển khai, giữ làm nguồn sự thật | 0 / 0 | 10 / 10 |
| 002-ood-warning | Đã triển khai | 29 / 29 | 16 / 16 |
| 003-giao-dien-3d | Đã triển khai | 32 / 32 | 16 / 16 |
