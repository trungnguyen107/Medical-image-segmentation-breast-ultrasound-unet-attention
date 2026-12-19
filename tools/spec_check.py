"""Bước `analyze` của quy trình phát triển hướng đặc tả (SDD).

Đối chiếu ba loại tài liệu và báo lỗi khi chúng lệch nhau:
  - yêu cầu FR-xx trong specs/*/spec.md
  - ca kiểm thử mang dấu @pytest.mark.req("FR-xx") trong tests/*.py
  - nhiệm vụ T0xx trong specs/*/tasks.md

Lỗi (mã thoát 1):
  - yêu cầu FR/NFR hoặc tiêu chí thành công SC không có ca kiểm thử tự động và cũng không có dòng "Kiểm tra thủ công:"
  - đặc tả còn dấu [CẦN LÀM RÕ ...]
  - ca kiểm thử trỏ tới mã không tồn tại; một mã được khai báo ở hai đặc tả
  - đặc tả có tasks.md nhưng một FR không được nhiệm vụ nào nhắc tới
  - đặc tả "Đã triển khai" còn mục chưa đánh dấu trong checklists/*.md
Cảnh báo:
  - nhiệm vụ chưa xong ở đặc tả có trạng thái "Đã triển khai"
  - yêu cầu hoặc tiêu chí thành công lẫn chi tiết cài đặt (đường dẫn API, tên tệp, mã nguồn trong dấu `)

Mã SC là cục bộ trong từng đặc tả nên được viết kèm số đặc tả: SC-01@002 là SC-01 của specs/002-…

Chạy:  python tools/spec_check.py            (in bảng tóm tắt)
       python tools/spec_check.py --write    (ghi thêm specs/traceability.md)
"""
import ast
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR_RE = re.compile(r"^- \*\*((?:N?FR|SC)-\d+)\*\*(?: \(([^)]*)\))?:\s*(.*)$")
LEAK_RE = re.compile(r"`|/api/|\.(py|json|npz|csv|db)\b")
CHECK_RE = re.compile(r"^- \[( |x|X)\] (CHK\d+)")
TASK_RE = re.compile(r"^- \[( |x|X)\] (T\d+)\b(.*)$")
STATUS_RE = re.compile(r"\*\*Trạng thái\*\*:\s*([^|\n]+)")


def read_specs(root=ROOT):
    """Trả về (dict mã -> thông tin yêu cầu, danh sách lỗi, dict tên đặc tả -> thông tin)."""
    reqs, errors, specs = {}, [], {}
    for path in sorted(glob.glob(os.path.join(root, "specs", "*", "spec.md"))):
        name = os.path.basename(os.path.dirname(path))
        text = open(path, encoding="utf-8").read()
        m = STATUS_RE.search(text)
        specs[name] = dict(status=(m.group(1).strip() if m else ""), tasks=[], checklist=[], leaks=[])
        num = name.split("-")[0]
        for i, line in enumerate(text.splitlines(), 1):
            if "[CẦN LÀM RÕ" in line:
                errors.append(f"{name}/spec.md:{i}: còn điểm chưa làm rõ – {line.strip()[:90]}")
        lines = text.splitlines()
        for i, line in enumerate(lines):
            m = FR_RE.match(line)
            if not m:
                continue
            rid, prio, desc = m.group(1), (m.group(2) or ""), m.group(3)
            if rid.startswith("SC"):
                rid = f"{rid}@{num}"
            if LEAK_RE.search(desc):
                specs[name]["leaks"].append(rid)
            manual = None
            for nxt in lines[i + 1:i + 4]:
                if FR_RE.match(nxt) or not nxt.startswith((" ", "\t")):
                    break
                if "Kiểm tra thủ công:" in nxt:
                    manual = nxt.split("Kiểm tra thủ công:", 1)[1].strip()
            if rid in reqs:
                errors.append(f"{rid} khai báo ở cả {reqs[rid]['spec']} và {name}")
            reqs[rid] = dict(spec=name, prio=prio, desc=desc, manual=manual, tests=[], tasks=[])
        for cpath in sorted(glob.glob(os.path.join(os.path.dirname(path), "checklists", "*.md"))):
            for line in open(cpath, encoding="utf-8").read().splitlines():
                c = CHECK_RE.match(line)
                if c:
                    specs[name]["checklist"].append(dict(id=c.group(2), done=c.group(1).lower() == "x", file=os.path.basename(cpath)))
        specs[name]["has_tasks"] = os.path.exists(os.path.join(os.path.dirname(path), "tasks.md"))
        tpath = os.path.join(os.path.dirname(path), "tasks.md")
        if os.path.exists(tpath):
            for line in open(tpath, encoding="utf-8").read().splitlines():
                t = TASK_RE.match(line)
                if t:
                    done, tid, rest = t.group(1).lower() == "x", t.group(2), t.group(3)
                    specs[name]["tasks"].append(dict(id=tid, done=done, text=rest.strip()))
                    for rid in re.findall(r"\bN?FR-\d+\b", rest):
                        if rid in reqs:
                            reqs[rid]["tasks"].append(tid)
    return reqs, errors, specs


def _req_args(dec):
    """Lấy các mã trong decorator dạng pytest.mark.req("FR-01", ...)."""
    call = dec if isinstance(dec, ast.Call) else None
    if call is None:
        return []
    f = call.func
    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
    if name != "req":
        return []
    return [a.value for a in call.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]


def read_tests(root=ROOT):
    """Trả về danh sách (tệp::hàm, [mã yêu cầu])."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "tests", "test_*.py"))):
        tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                ids = [rid for d in node.decorator_list for rid in _req_args(d)]
                if ids:
                    out.append((f"{os.path.basename(path)}::{node.name}", ids))
    return out


def analyze(root=ROOT):
    reqs, errors, specs = read_specs(root)
    warnings = []
    for test, ids in read_tests(root):
        for rid in ids:
            if rid not in reqs:
                errors.append(f"{test} trỏ tới {rid} nhưng không đặc tả nào khai báo mã này")
            else:
                reqs[rid]["tests"].append(test)
    for rid, r in reqs.items():
        if not r["tests"] and not r["manual"]:
            errors.append(f"{rid} ({r['spec']}) chưa có ca kiểm thử tự động hay cách kiểm tra thủ công")
        if rid.startswith("FR") and specs[r["spec"]].get("has_tasks") and not r["tasks"]:
            errors.append(f"{rid} ({r['spec']}) không được nhiệm vụ nào trong tasks.md nhắc tới")
    for name, s in specs.items():
        done = s["status"].lower().startswith("đã triển khai")
        open_t = [t["id"] for t in s["tasks"] if not t["done"]]
        if open_t and done:
            warnings.append(f"{name}: trạng thái '{s['status']}' nhưng còn {len(open_t)} nhiệm vụ chưa xong ({', '.join(open_t[:6])})")
        open_c = [c["id"] for c in s["checklist"] if not c["done"]]
        if open_c and done:
            errors.append(f"{name}: đã triển khai nhưng checklist còn {len(open_c)} mục chưa đạt ({', '.join(open_c[:6])})")
        if s["leaks"]:
            warnings.append(f"{name}: yêu cầu/tiêu chí lẫn chi tiết cài đặt: {', '.join(s['leaks'])}")
    return reqs, specs, errors, warnings


def _key(rid):
    p, n = rid.split("-")
    n, _, spec = n.partition("@")
    return ({"FR": 0, "NFR": 1, "SC": 2}.get(p, 3), spec, int(n))


def render(reqs, specs, errors, warnings):
    auto = sum(1 for r in reqs.values() if r["tests"])
    manual = sum(1 for r in reqs.values() if not r["tests"] and r["manual"])
    lines = ["# Ma trận truy vết yêu cầu ↔ kiểm thử", "",
             "Tệp này do `python tools/spec_check.py --write` sinh ra; không sửa tay.", "",
             f"{len(reqs)} mục (FR, NFR, SC): {auto} có ca kiểm thử tự động, {manual} kiểm tra thủ công, "
             f"{len(reqs) - auto - manual} chưa có. Lỗi: {len(errors)}. Cảnh báo: {len(warnings)}.", "",
             "| Mã | Đặc tả | Ưu tiên | Ca kiểm thử | Nhiệm vụ |", "| --- | --- | --- | --- | --- |"]
    for rid in sorted(reqs, key=_key):
        r = reqs[rid]
        tests = "<br>".join(f"`{t}`" for t in r["tests"]) or (f"thủ công: {r['manual']}" if r["manual"] else "**thiếu**")
        lines.append(f"| {rid} | {r['spec']} | {r['prio']} | {tests} | {', '.join(r['tasks'])} |")
    lines += ["", "## Nhiệm vụ và checklist", "", "| Đặc tả | Trạng thái | Nhiệm vụ xong / tổng | Checklist đạt / tổng |", "| --- | --- | --- | --- |"]
    for name, s in specs.items():
        done = sum(t["done"] for t in s["tasks"]); cd = sum(c["done"] for c in s["checklist"])
        lines.append(f"| {name} | {s['status']} | {done} / {len(s['tasks'])} | {cd} / {len(s['checklist'])} |")
    if errors or warnings:
        lines += ["", "## Lỗi và cảnh báo", ""] + [f"- Lỗi: {e}" for e in errors] + [f"- Cảnh báo: {w}" for w in warnings]
    return "\n".join(lines) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    reqs, specs, errors, warnings = analyze()
    auto = sum(1 for r in reqs.values() if r["tests"])
    n = lambda p: sum(1 for k in reqs if k.startswith(p))
    print(f"Đặc tả: {len(specs)} | FR: {n('FR')} | NFR: {n('NFR')} | SC: {n('SC')} | có kiểm thử tự động: {auto} | lỗi: {len(errors)} | cảnh báo: {len(warnings)}")
    for e in errors:
        print("  LỖI:", e)
    for w in warnings:
        print("  CẢNH BÁO:", w)
    if "--write" in argv:
        with open(os.path.join(ROOT, "specs", "traceability.md"), "w", encoding="utf-8") as f:
            f.write(render(reqs, specs, errors, warnings))
        print("Đã ghi specs/traceability.md")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
