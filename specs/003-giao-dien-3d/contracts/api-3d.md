# Hợp đồng API: Mô hình 3D

Số trong ví dụ chỉ để minh họa.

## GET /api/arch?model=M4

200:
```json
{"model": "M4", "size": 96, "depth": 4, "params": 499335,
 "has": {"gate": true, "cbam": true, "se": false, "deep_sup": true},
 "nodes": [{"id": "enc0", "kind": "enc", "level": 0, "label": "Khối mã hóa 1", "h": 96, "w": 96, "c": 8, "params": 680}, "…"],
 "edges": [["input", "enc0", "main"], ["enc0", "gate0", "skip"], "…"]}
```
Mô hình không tồn tại → 404 kèm `error` tiếng Việt.

## GET /api/ood_map?model=M4-MIX

200 khi có dữ liệu bản đồ:
```json
{"model": "M4-MIX", "t95": 16.59, "t99": 20.37, "r95": 0.81, "r99": 1.0, "r_max": 2.6,
 "note": "Chỉ khoảng cách tới tâm có ý nghĩa …",
 "ref": {"label": "Ảnh tham chiếu (223)", "pos": [[0.31, -0.2, 0.4], "…"], "score": [12.4, "…"]},
 "groups": [{"key": "stu", "label": "Bệnh viện khác (STU) (42)", "pos": ["…"], "score": ["…"], "out": 2}]}
```
Không có dữ liệu bản đồ → 404 kèm `error`.

## POST /api/segment – trường mới

`ood.map`: `{"pos": [x, y, z], "edge": false}` khi mô hình có dữ liệu bản đồ, `null` khi không. `edge = true` nghĩa là điểm bị chặn ở rìa bản đồ.

## GET /api/models – trường mới

`real_eval`: `{"same": 0.848, "same_label": "BUS-BRA + BrEaST", "other": 0.886, "other_label": "STU", "source": "results/web_model_eval.json"}` cho mô hình có kết quả đo trên ảnh thật; không có thì `null`.
