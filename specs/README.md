# Phát triển hướng đặc tả (Spec-Driven Development) trong SonoSeg

Từ tháng 12/2026, SonoSeg được phát triển theo quy trình hướng đặc tả của GitHub Spec Kit: viết đặc tả trước, rồi kế hoạch, rồi danh sách việc, rồi mới viết mã. Đặc tả được giữ lại sau khi làm xong và là nguồn sự thật cho mọi lần sửa sau (mức *spec-anchored*).

## Cấu trúc

```text
.specify/memory/constitution.md   bảy nguyên tắc bất biến của dự án
specs/
├── README.md                     tệp này
├── traceability.md               ma trận yêu cầu ↔ kiểm thử (sinh tự động)
├── 001-sonoseg-core/spec.md      đặc tả nền: FR-01 … FR-30 của SRS viết lại theo EARS
└── 002-ood-warning/              tính năng đầu tiên làm trọn quy trình
    ├── spec.md  research.md  plan.md  data-model.md
    ├── contracts/segment-ood.md  quickstart.md  tasks.md
tools/spec_check.py               bước analyze: đối chiếu đặc tả, kiểm thử, nhiệm vụ
```

## Quy trình

| Bước | Sản phẩm | Câu hỏi trả lời |
| --- | --- | --- |
| constitution | `constitution.md` | Nguyên tắc nào không bao giờ được vi phạm? |
| specify | `spec.md` | Làm gì, cho ai, vì sao, thế nào là xong? |
| clarify | mục *Làm rõ* trong `spec.md` | Còn điểm nào mơ hồ? |
| plan | `research.md`, `plan.md`, `data-model.md`, `contracts/` | Làm bằng cách nào, có vi phạm hiến chương không? |
| tasks | `tasks.md` | Thứ tự việc, việc nào song song được? |
| analyze | `python tools/spec_check.py` | Mọi yêu cầu đã có kiểm thử chưa? |
| implement | mã + kiểm thử | Test đỏ → viết mã → test xanh |

## Quy ước

- Yêu cầu viết theo EARS: *KHI <sự kiện>, hệ thống PHẢI <hành vi>*; *NẾU <điều kiện> THÌ …*; *TRONG KHI <trạng thái> …*.
- Số hiệu dùng chung với SRS: FR-01 … FR-30 (đặc tả nền), tính năng mới đánh số tiếp từ FR-31.
- Ca kiểm thử gắn yêu cầu bằng `@pytest.mark.req("FR-xx")`; yêu cầu chỉ kiểm tra được bằng mắt ghi dòng `Kiểm tra thủ công:` ngay dưới.
- Lịch sử git của tính năng 002 giữ đúng thứ tự: đặc tả → kế hoạch → kiểm thử đỏ → mã.

## Lệnh

```bash
python tools/spec_check.py           # kiểm tra, mã thoát 1 nếu có lỗi
python tools/spec_check.py --write   # cập nhật specs/traceability.md
python -m pytest -q tests            # chạy toàn bộ kiểm thử
```

## Tham khảo

- GitHub Spec Kit: https://github.com/github/spec-kit
- B. Böckeler, *Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl*, martinfowler.com, 2025: https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
- Kiro – Specs (EARS): https://kiro.dev/docs/specs/
- Thoughtworks Technology Radar – Spec-driven development (11/2025): https://www.thoughtworks.com/radar/techniques/spec-driven-development
