# Bắt đầu nhanh: Mô hình 3D

```bash
# dựng dữ liệu bản đồ ảnh lạ (cần thống kê tham chiếu của đặc tả 002 và ảnh thật trong data/)
python viz3d.py build --synthetic M1 M2 M3 M4 --real M4-MIX
# in lại bảng so sánh phép chiếu trong research.md
python viz3d.py research
# kiểm thử của tính năng
python -m pytest -q tests/test_viz3d.py
```

Kiểm tra tay:
1. Mở trang Mô hình & phương pháp, xoay kiến trúc M4, trỏ vào một cổng chú ý; chọn M1 trong hộp chọn – các cổng biến mất.
2. Trang Bên trong M4 → Chạy qua mô hình → bấm "Xem 3D": các khối mang bản đồ của ảnh.
3. Trang Phân đoạn → ảnh mẫu → Phân đoạn → mục "Bản đồ ảnh lạ" dưới kết quả: điểm vàng nằm trong mặt cầu.
4. Bật giảm chuyển động của hệ điều hành rồi tải lại: các khung 3D đứng yên.
