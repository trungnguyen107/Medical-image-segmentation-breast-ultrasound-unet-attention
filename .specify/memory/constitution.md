# Hiến chương dự án SonoSeg

Hiến chương này là tập nguyên tắc bất biến áp dụng cho mọi thay đổi của SonoSeg (phần mềm phân đoạn khối u trên ảnh siêu âm vú, ĐATN ThS CNTT khóa CH13, Trường Đại học Điện lực). Mỗi `plan.md` phải qua mục **Kiểm tra hiến chương** trước khi viết mã; vi phạm nào cũng phải ghi lý do ở mục *Theo dõi độ phức tạp* của plan.

## Nguyên tắc cốt lõi

### I. Đặc tả là nguồn sự thật
Mọi thay đổi hành vi bắt đầu bằng việc sửa `specs/<NNN-tên>/spec.md`, sau đó mới đến `plan.md`, `tasks.md` và mã. Đặc tả mô tả *cái gì* và *vì sao*, không mô tả *làm thế nào*. Đặc tả được giữ lại sau khi làm xong (mức *spec-anchored*): sửa một tính năng cũ thì sửa đặc tả của nó trước. Điểm còn mơ hồ được đánh dấu `[CẦN LÀM RÕ: …]` và phải được giải quyết ở mục *Làm rõ* trước khi lập plan.

### II. Kiểm thử trước (bắt buộc)
Mỗi yêu cầu `FR-xx`, `NFR-xx` và mỗi tiêu chí thành công `SC-xx` có ít nhất một ca kiểm thử tự động mang dấu `@pytest.mark.req(...)` (SC viết kèm số đặc tả, ví dụ `"SC-01@002"`), hoặc một dòng `Kiểm tra thủ công:` trong đặc tả nêu rõ cách kiểm tra. Ca kiểm thử được viết từ tiêu chí chấp nhận, chạy **đỏ** trước khi viết mã, rồi mới viết mã cho **xanh**. Gắn mã yêu cầu cho một ca kiểm thử nghĩa là ca đó **khẳng định** nội dung yêu cầu, không chỉ chạy qua đoạn mã liên quan; ca kiểm thử tiêu chí thành công tự so số đo với ngưỡng thay vì tin cờ "đạt" ghi trong tệp. `python tools/spec_check.py` phải báo 0 lỗi, và quy trình tích hợp liên tục phải xanh, trước khi hợp nhất.

### III. Trung thực khoa học
Không đánh giá mô hình trên ảnh nó đã học. Mọi con số trong báo cáo, slide, SRS và giao diện phải sinh ra từ tệp `results/*.json` do một lệnh tái lập được tạo ra. Kết quả kém hoặc không có ý nghĩa thống kê vẫn được báo cáo; hạn chế được nói trước khi bị hỏi.

### IV. Offline và riêng tư
Khi chạy, phần mềm không gọi mạng, chỉ lắng nghe `127.0.0.1`, không lưu họ tên hay mã bệnh nhân. Mọi thư viện giao diện được đóng gói cục bộ.

### V. An toàn khi dùng
SonoSeg là công cụ nghiên cứu, không dùng để chẩn đoán; dòng cảnh báo này luôn hiển thị. Khi kết quả có thể sai (ảnh lạ, độ tin cậy thấp, mô hình đã học chính ảnh đó), phần mềm phải nói ra thay vì im lặng.

### VI. Nhẹ và đơn giản
Chạy được trên CPU 2 nhân, không cần GPU. Một tính năng mới không được làm suy luận chậm thêm quá 10 ms mỗi ảnh và không thêm thư viện nặng nếu thư viện có sẵn (NumPy, OpenCV, PyTorch, scikit-learn) đã đủ. Không làm trước những gì đặc tả chưa yêu cầu.

### VII. Tái lập
Thí nghiệm có hạt ngẫu nhiên cố định, có lệnh chạy lại một dòng ghi trong `quickstart.md` của tính năng, và in ra đúng các số được trích dẫn. Điều này áp dụng cả cho thử nghiệm chọn phương án trong `research.md`: mã thử nghiệm phải nằm trong kho, không ở thư mục nháp.

## Ràng buộc kỹ thuật

- Python ≥ 3.10; Flask, SQLite, PyTorch CPU; giao diện JavaScript thuần.
- Mã nguồn mô-đun: `models.py`, `trainer.py`, `dataset_tools.py`, `real_data.py`, `app.py`; tính năng mới là một mô-đun riêng có hàm thuần để kiểm thử độc lập với web.
- Tệp trọng số và tệp thống kê đi kèm nằm cạnh nhau trong `weights/`.
- Không phân phối lại dữ liệu có giấy phép chưa rõ (BUSI).

## Quy trình phát triển

1. `constitution` – hiến chương này.
2. `specify` – viết `spec.md`: câu chuyện người dùng có mức ưu tiên (P1, P2, …), tiêu chí chấp nhận dạng EARS (*KHI … hệ thống PHẢI …*), yêu cầu `FR-xx`, tiêu chí thành công đo được và không phụ thuộc công nghệ `SC-xx`; không nêu tên API, tệp hay lệnh. Kèm `checklists/requirements.md` – checklist chất lượng đặc tả.
3. `clarify` – giải quyết mọi `[CẦN LÀM RÕ]`.
4. `plan` – `research.md` (thử nghiệm nhanh để chọn phương án), `plan.md`, `data-model.md`, `contracts/`, `quickstart.md`.
5. `tasks` – `tasks.md`: việc nhỏ có mã `T0xx`, gắn câu chuyện `[US1]` và mã yêu cầu, đánh dấu `[P]` nếu làm song song được; việc viết test đứng trước việc viết mã.
6. `analyze` – `python tools/spec_check.py`: đối chiếu yêu cầu ↔ ca kiểm thử ↔ nhiệm vụ ↔ checklist.
7. `implement` – làm theo `tasks.md` trên nhánh `NNN-tên` riêng của tính năng (từ tính năng 003), đánh dấu `[x]` khi xong, hợp nhất vào `main` khi quy trình tích hợp liên tục xanh.

Số hiệu yêu cầu dùng chung với SRS: `FR-01` … `FR-30` là đặc tả nền (`specs/001-sonoseg-core`); tính năng mới đánh số tiếp từ `FR-31`.

## Quản trị

Hiến chương đứng trên mọi hướng dẫn khác. Sửa hiến chương phải tăng phiên bản (MAJOR khi bỏ hoặc đổi nghĩa một nguyên tắc, MINOR khi thêm nguyên tắc, PATCH khi sửa câu chữ) và ghi vào bảng dưới.

| Phiên bản | Ngày | Thay đổi |
| --- | --- | --- |
| 1.1.0 | 2026-12-19 | Rà soát quy trình: nguyên tắc II mở rộng sang NFR và SC, yêu cầu ca kiểm thử phải khẳng định nội dung yêu cầu, thêm quy trình tích hợp liên tục; nguyên tắc VII áp dụng cho research.md; bước specify thêm checklist và cấm chi tiết cài đặt; mỗi tính năng một nhánh từ 003 |
| 1.0.0 | 2026-12-12 | Ban hành bảy nguyên tắc khi chuyển SonoSeg sang phát triển hướng đặc tả |

**Phiên bản**: 1.1.0 | **Ban hành**: 2026-12-12 | **Sửa lần cuối**: 2026-12-19
