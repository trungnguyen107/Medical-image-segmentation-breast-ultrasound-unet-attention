"""Tiêu chí thành công (SC) và yêu cầu phi chức năng kiểm được bằng tệp kết quả đã lưu hoặc mã nguồn tĩnh.

Ca kiểm thử tự so số đo với ngưỡng trong đặc tả, không tin cờ "passed" ghi trong tệp kết quả.
Mã SC kèm số đặc tả: "SC-01@002" là SC-01 của specs/002-ood-warning.
"""
import json
import os
import re
import sys
import time

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
J = lambda name: json.load(open(os.path.join(ROOT, "results", name), encoding="utf-8"))


# ---------------- specs/001-sonoseg-core ----------------
@pytest.mark.req("SC-01@001", "NFR-06")
def test_sc01_001_web_model_accuracy():
    t = J("web_model_eval.json")["test"]
    assert t["busbra+breast"]["dice"] >= 0.80 and t["stu"]["dice"] >= 0.80
    assert t["busbra+breast"]["n"] >= 400 and t["stu"]["n"] == 42


@pytest.mark.req("SC-03@001", "NFR-02")
def test_sc03_001_no_external_resources():
    bad = []
    for d in ("templates", "static"):
        for root, _, files in os.walk(os.path.join(ROOT, d)):
            for f in files:
                if not f.endswith((".html", ".js", ".css")):
                    continue
                txt = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
                for u in re.findall(r"https?://[^\s\"'`)<>]+", txt):
                    if not u.startswith(("http://www.w3.org/", "http://127.0.0.1", "http://localhost")) and "LICENSE" not in f:
                        # đường dẫn trong chú thích giấy phép của thư viện đóng gói không phải tài nguyên được tải
                        if not re.search(r"(//|/\*|\*)[^\n]*" + re.escape(u), txt):
                            bad.append(f"{f}: {u}")
    assert not bad, bad


@pytest.mark.req("NFR-03")
def test_nfr03_local_only_and_size_limit():
    src = open(os.path.join(ROOT, "app.py"), encoding="utf-8").read()
    assert re.search(r'add_argument\("--host", default="127\.0\.0\.1"\)', src)
    assert re.search(r'MAX_CONTENT_LENGTH"\]\s*=\s*64 \* 1024 \* 1024', src)
    assert not re.search(r"requests\.(get|post)|urllib\.request\.urlopen", src)      # máy chủ web không gọi ra ngoài


@pytest.mark.req("NFR-05")
def test_nfr05_research_only_notice():
    html = open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8").read()
    js = open(os.path.join(ROOT, "static", "app.js"), encoding="utf-8").read()
    assert "không dùng chẩn đoán" in html
    rep = js[js.index('$("#report").innerHTML'):]
    assert "không có giá trị chẩn đoán" in rep[:6000]


@pytest.mark.req("NFR-11")
def test_nfr11_no_unlicensed_dataset_in_repo():
    import subprocess
    try:
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    except Exception:  # noqa: BLE001
        pytest.skip("không phải kho git")
    assert not [f for f in files if re.search(r"busi", f, re.I) and f.lower().endswith((".png", ".jpg", ".bmp", ".zip"))]
    assert os.path.exists(os.path.join(ROOT, "DATASETS.md"))


# ---------------- specs/002-ood-warning ----------------
@pytest.mark.req("SC-01@002")
def test_sc01_002_false_alarm():
    r = J("ood_results.json")["heldout"]
    assert r["n"] >= 200 and r["out_rate"] <= 0.05


@pytest.mark.req("SC-02@002")
def test_sc02_002_non_ultrasound():
    r = J("ood_results.json")["non_ultrasound"]
    assert r["n"] >= 15 and r["out_rate"] >= 0.95


@pytest.mark.req("SC-03@002")
def test_sc03_002_overhead():
    """Đo lại trực tiếp trên máy đang chạy kiểm thử: bước đánh giá khác lạ ≤ 5 ms mỗi ảnh (p95)."""
    import torch, data as D, ood, trainer
    model, ck = trainer.load_model("M4-MIX"); ood.attach(model)
    img = D.make_sample(4242, size=128)[0]
    with torch.no_grad():
        model(torch.from_numpy(D.preprocess(img, ck["size"]))[None, None])
    ts = []
    for _ in range(50):
        t0 = time.perf_counter(); ood.assess("M4-MIX", ood.take(model), img, 0.0); ts.append((time.perf_counter() - t0) * 1000)
    assert np.quantile(ts, 0.95) <= 5
    assert J("ood_results.json")["overhead_ms"]["p95"] <= 5


@pytest.mark.req("SC-04@002")
def test_sc04_002_flags_weak_cases():
    r = J("ood_results.json")
    assert r["dice_flagged"]["n"] >= 5 and r["dice_flagged"]["mean"] < r["dice_unflagged"]["mean"]


@pytest.mark.req("FR-35")
def test_research_table_matches_results():
    """research.md phải chép đúng results/ood_compare.json (nguyên tắc III: số liệu sinh từ tệp kết quả)."""
    rows = J("ood_compare.json")["rows"]
    md = open(os.path.join(ROOT, "specs", "002-ood-warning", "research.md"), encoding="utf-8").read()
    pc = lambda x: "100%" if x >= 1 else f"{x * 100:.1f}".replace(".", ",") + "%"
    for r in rows:
        line = next(l for l in md.splitlines() if l.startswith("|") and f"| {r['dim']} |" in l
                    and ("Mahalanobis" if r["method"] == "mahalanobis" else "kNN") in l)
        assert pc(r["false_alarm_p95"]) in line and pc(r["false_alarm_p99"]) in line, line
        assert f"{round(r['out_rot90'] * 100)}%" in line, line
    chosen = next(r for r in rows if r["dim"] == 320 and r["method"] == "mahalanobis")
    ref = __import__("ood").load_reference("M4-MIX")
    assert ref is not None and ref["dim"] == chosen["dim"]          # phương án đã chọn đúng là phương án đang chạy
