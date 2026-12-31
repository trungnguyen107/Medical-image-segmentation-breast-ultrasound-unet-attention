# Kế hoạch triển khai: Mô hình 3D và hoàn thiện giao diện

**Mã**: `003-giao-dien-3d` | **Ngày**: 2027-01-01 | **Đặc tả**: [spec.md](./spec.md)

## Tóm tắt

Thêm mô-đun `viz3d.py` có hàm thuần: `arch()` đọc mô tả kiến trúc từ một lượt chạy thử, `build_map()`/`locate()` dựng và dùng dữ liệu bản đồ ảnh lạ. `app.py` thêm hai điểm cuối `/api/arch` và `/api/ood_map`, và trường `ood.map` trong `/api/segment`. Giao diện thêm `static/arch3d.js` (kiến trúc 3D, có dán bản đồ đặc trưng) và `static/oodmap3d.js` (bản đồ ảnh lạ), dùng lại three.js đã đóng gói. Sửa bố cục trang Phân đoạn và thẻ mô hình. Cơ sở chọn phương án: [research.md](./research.md).

## Bối cảnh kỹ thuật

- **Ngôn ngữ**: Python 3.10+, JavaScript thuần (mô-đun ES)
- **Thư viện**: PyTorch, NumPy (đã có); three.js r1xx đã đóng gói trong `static/vendor/`. Không thêm thư viện.
- **Lưu trữ**: `weights/<thư mục>/<mô hình>.oodmap.npz` cạnh tệp `.ood.npz` (khoảng 20 KB mỗi tệp).
- **Kiểm thử**: pytest; `tests/test_viz3d.py` (đơn vị + API + giao diện qua Playwright, bỏ qua nếu máy không có trình duyệt).
- **Hiệu năng**: chiếu một ảnh lên bản đồ là một phép nhân 320×3, dưới 0,1 ms (NFR-12, SC-04@003).

## Kiểm tra hiến chương

| Nguyên tắc | Kết quả | Ghi chú |
| --- | --- | --- |
| I. Đặc tả là nguồn sự thật | Đạt | spec.md viết trước, mục Làm rõ đã đóng |
| II. Kiểm thử trước | Đạt, có ghi chú | Ca kiểm thử T005–T013 được commit và chạy đỏ trước mã T014–T022. Riêng `viz3d.py` có bản nháp từ bước research (để đo bảng trong research.md); bản nháp được tách khỏi commit kiểm thử và chỉ đưa vào sau khi các ca kiểm thử đã đỏ |
| III. Trung thực khoa học | Đạt | bản đồ dùng điểm kiểm chéo, ghi rõ ý nghĩa của hướng; không đổi trọng số nên mọi Dice giữ nguyên |
| IV. Offline và riêng tư | Đạt | three.js cục bộ; dữ liệu bản đồ không chứa ảnh |
| V. An toàn khi dùng | Đạt | bản đồ giải thích cảnh báo của đặc tả 002 |
| VI. Nhẹ và đơn giản | Đạt | không thêm thư viện; thêm < 0,1 ms mỗi ảnh |
| VII. Tái lập | Đạt | `python viz3d.py build …` và `python viz3d.py research` |

## Cấu trúc

```text
viz3d.py               # mới: arch(), radial(), build_map(), read_map(), locate(), payload(); CLI build / research
app.py                 # sửa: /api/arch, /api/ood_map, ood.map trong /api/segment; Dice ảnh thật trong /api/models
static/arch3d.js       # mới: kiến trúc 3D, chọn khối, dán bản đồ đặc trưng
static/oodmap3d.js     # mới: bản đồ ảnh lạ 3D
static/app.js          # sửa: gắn các khung 3D, thay thế tĩnh, bố cục
static/style.css       # sửa: khung 3D, thanh công cụ một dòng
templates/index.html   # sửa: nạp hai mô-đun mới, thanh chọn lớp
db.py                  # sửa: khởi tạo CSDL chịu được hai tiến trình chạy cùng lúc (lỗi thấy khi chụp màn hình)
weights/final/M1–M4.oodmap.npz, weights/real/M4-MIX.oodmap.npz
results/ood_map_research.json
tests/test_viz3d.py
```

## Bảng kiểm chứng tiêu chí thành công

| Tiêu chí | Cách đo | Ca kiểm thử |
| --- | --- | --- |
| SC-01@003 | `arch()` của 7 mô hình: kích thước khối mã hóa và giải mã khớp `models.trace`, tổng tham số khớp `count_params` | `test_arch_all_models_match_real_layers` |
| SC-02@003 | mọi điểm đánh giá trong 5 tệp bản đồ: (bán kính > 1) ⇔ (điểm > ngưỡng lạ) | `test_map_shell_matches_level_for_all_eval_points` |
| SC-03@003 | Playwright: từ lúc mở trang Mô hình đến khi khung kiến trúc báo đã vẽ | `test_arch3d_renders_quickly_and_is_interactive` |
| SC-04@003 | đo `locate()` 200 lần, trung vị | `test_locate_is_cheap` |

## Theo dõi độ phức tạp

| Điểm lệch | Vì sao cần | Phương án đơn giản hơn bị loại vì |
| --- | --- | --- |
| Thêm hai mô-đun JavaScript | mỗi khung 3D có vòng vẽ, chọn khối và dọn dẹp riêng | gộp vào `scan3d.js` làm tệp quá dài và trộn ba việc khác nhau |
