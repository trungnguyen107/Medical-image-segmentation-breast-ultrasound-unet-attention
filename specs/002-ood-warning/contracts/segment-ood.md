# Hợp đồng giao tiếp: trường `ood`

## `POST /api/segment`

Đầu vào không đổi. Đầu ra thêm trường `ood` (luôn có mặt). Số trong ví dụ chỉ để minh họa:

```json
{
  "ood": {
    "level": "out",
    "reason": "features",
    "score": 41.7,
    "percentile": 100.0,
    "t95": 27.9,
    "t99": 31.4,
    "color_frac": 0.0,
    "message": "Ảnh này khác xa dữ liệu mô hình đã học (điểm khác lạ cao hơn 99% ảnh tham chiếu). Kết quả phân đoạn có thể sai – hãy kiểm tra bằng mắt.",
    "ms": 0.4
  }
}
```

- `level = "unknown"`: `score`, `percentile`, `t95`, `t99`, `message` là `null`.
- `level = "in"`: `message` là `null`.
- Mã lỗi không đổi: ảnh hỏng vẫn trả 400 trước khi tới bước này.

## `POST /api/batch`

- Mỗi phần tử `rows[i]` có thêm `ood` (cùng cấu trúc như trên, không có `ms`).
- `ket_qua.csv` thêm hai cột cuối: `muc_khac_la` (`in` / `borderline` / `out` / `unknown`) và `diem_khac_la` (số hoặc rỗng).
- `summary` thêm `ood_out` – số ảnh mức `out`.
