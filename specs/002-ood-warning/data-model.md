# Mô hình dữ liệu: Cảnh báo ảnh lạ

## Thống kê tham chiếu (`<mô hình>.ood.npz`)

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `version` | int | phiên bản định dạng, hiện là 1 |
| `feature` | str | `"bott_mean_std_enc_mean"` – trung bình và độ lệch chuẩn theo không gian ở tầng đáy, nối với trung bình ở khối mã hóa sâu nhất |
| `dim` | int | số chiều đặc trưng (320 với base = 8: 128 + 128 + 64) |
| `mu` | float32[dim] | vector trung bình của tập tham chiếu |
| `precision` | float32[dim, dim] | nghịch đảo ma trận hiệp phương sai co rút Ledoit–Wolf |
| `shrinkage` | float | hệ số co rút đã dùng (0–1) |
| `cv_scores` | float32[n] | điểm Mahalanobis kiểm chéo 5 phần của từng ảnh tham chiếu, đã sắp tăng dần |
| `t95`, `t99` | float | ngưỡng `borderline` và `out` (phân vị 95 và 99 của `cv_scores`) |
| `n` | int | số ảnh tham chiếu |
| `source` | str | mô tả nguồn ảnh tham chiếu |

Quy tắc: nếu tệp thiếu trường, `dim` khác số chiều đặc trưng thực tế, hoặc `t99 < t95` thì coi như không có thống kê (`unknown`, FR-34).

## Kết quả khác lạ (trường `ood` của một ảnh)

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `level` | `"in"` \| `"borderline"` \| `"out"` \| `"unknown"` | mức khác lạ |
| `reason` | `"features"` \| `"color"` \| `"flat"` \| `"no_reference"` \| `null` | vì sao ra mức đó |
| `score` | float \| null | khoảng cách Mahalanobis |
| `percentile` | float \| null | phần trăm ảnh tham chiếu có điểm ≤ `score` (0–100) |
| `t95`, `t99` | float \| null | hai ngưỡng của mô hình |
| `color_frac` | float | tỉ lệ điểm ảnh bão hòa màu của ảnh gốc |
| `message` | str \| null | câu cảnh báo tiếng Việt khi `level` là `borderline` hoặc `out` |

Chuyển mức:

```text
color_frac > 0.20                → out (color)
độ lệch chuẩn mức xám < 4        → out (flat)
chưa có thống kê                 → unknown (no_reference)
score > t99                      → out (features)
t95 < score ≤ t99                → borderline (features)
còn lại                          → in
```
