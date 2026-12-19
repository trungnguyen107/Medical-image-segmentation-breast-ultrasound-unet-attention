# Hướng dẫn nhanh: Cảnh báo ảnh lạ

## Dựng thống kê tham chiếu

```bash
# M1–M4: 200 ảnh mô phỏng miền A, hạt 900000–900199
python ood.py build --synthetic M1 M2 M3 M4

# M4-MIX: nửa số bệnh nhân của tập kiểm tra BUS-BRA và BrEaST (cần data/sources.csv và thư mục data/busbra, data/breast)
python ood.py build --real M4-MIX
```

Tệp sinh ra: `weights/final/M1.ood.npz` … `weights/real/M4-MIX.ood.npz`, `results/ood_split.json`.

## Đo tiêu chí thành công

```bash
python ood_eval.py          # ghi results/ood_results.json và in SC-01…SC-04
python ood_eval.py --compare   # tái lập bảng 6 phương án của research.md → results/ood_compare.json
```

## Kiểm thử

```bash
python -m pytest -q tests/test_ood.py tests/test_success_criteria.py
python tools/spec_check.py
```

## Kiểm tra bằng tay (FR-32; đã có ca Playwright tự động `test_ood_warning_shown_in_ui_and_report`)

1. `run_web.bat`, mở trang Phân đoạn.
2. Tải lên một ảnh chụp màu bất kỳ → khung cảnh báo màu hổ phách "Ảnh lạ" xuất hiện cạnh mức tin cậy.
3. Bấm "Phiếu kết quả" → câu cảnh báo có trên phiếu.
4. Chọn một ảnh BUS-BRA trong CSDL → không có khung cảnh báo (hoặc chỉ "hơi lạ").
