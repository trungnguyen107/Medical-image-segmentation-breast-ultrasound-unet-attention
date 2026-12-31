# Mô hình dữ liệu: Mô hình 3D

## Mô tả kiến trúc (`viz3d.arch`)

| Trường | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `size`, `depth`, `params` | int | cạnh ảnh đầu vào, số mức, tổng tham số |
| `has` | {gate, cbam, se, deep_sup: bool} | thành phần mô hình có |
| `nodes[]` | {id, kind, level, label, h, w, c, params, train_only?} | một tầng; `kind` ∈ input, enc, bott, cbam, se, up, gate, dec, head, aux; `level` 0 là độ phân giải cao nhất |
| `edges[]` | [từ, tới, loại] | loại ∈ main, pool, skip, gating, aux |

Bất biến: Σ `nodes[].params` = `params`; `enc{i}` có h = w = size/2ⁱ và c = base·2ⁱ.

## Dữ liệu bản đồ ảnh lạ (`<mô hình>.oodmap.npz`)

| Khóa | Hình | Ý nghĩa |
| --- | --- | --- |
| `version` | – | 1 |
| `dim` | – | số chiều đặc trưng (320) |
| `W` | dim × 3 | phép chiếu: hướng = chuẩn hóa((f − μ)·W) |
| `t95`, `t99` | – | sao từ thống kê tham chiếu; dùng để kiểm tra khớp |
| `ref_score`, `ref_pos` | n, n × 3 | điểm kiểm chéo và vị trí của ảnh tham chiếu, theo thứ tự ảnh |
| `ref_full` | n | điểm với thống kê đầy đủ (để đối chiếu, không vẽ) |
| `group_keys`, `group_labels` | k | nhóm ảnh đánh giá |
| `g{i}_score`, `g{i}_pos` | mᵢ, mᵢ × 3 | điểm và vị trí ảnh của nhóm i |

Vị trí = hướng × radial(điểm), với radial(s) = s/t99 nếu s ≤ t99, 1 + ln(s/t99) nếu lớn hơn, tối đa 2,6.

Tệp bị bỏ qua (coi như không có) khi: khác phiên bản, khác số chiều, `t95`/`t99` lệch thống kê tham chiếu quá 10⁻³, hoặc tập `ref_score` không trùng điểm kiểm chéo đã lưu.
