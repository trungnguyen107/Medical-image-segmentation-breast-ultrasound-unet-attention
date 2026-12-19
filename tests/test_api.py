"""Kiểm thử API của SonoSeg (chạy: python -m pytest -q tests). Dùng CSDL tạm để không ảnh hưởng dữ liệu thật."""
import base64, io, os, sys, tempfile, time, zipfile, shutil

import cv2
import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import db  # noqa: E402

os.environ["SONOSEG_NO_STU"] = "1"   # không tải ảnh thật khi kiểm thử
os.environ["SONOSEG_NO_BUSI"] = "1"  # không nhập BUSI dù máy đã có
_tmp = tempfile.mkdtemp(prefix="sonoseg_test_")
db.DATA = _tmp; db.DB_PATH = os.path.join(_tmp, "app.db")
import dataset_tools as T  # noqa: E402
T.SAMPLE_PLAN = [("train", 24, 1000, "A"), ("val", 6, 50000, "A"), ("test", 10, 90000, "A"), ("ext", 6, 130000, "B")]
import app as A  # noqa: E402
import trainer  # noqa: E402
trainer.USER_W = os.path.join(_tmp, "weights_user")


@pytest.fixture(scope="module")
def client():
    yield A.app.test_client()
    shutil.rmtree(_tmp, ignore_errors=True)


def dec(u):
    return base64.b64decode(u.split(",")[1])


@pytest.mark.req("FR-02", "FR-15")
def test_health_models_stats(client):
    assert client.get("/api/health").get_json()["status"] == "ok"
    ms = client.get("/api/models").get_json()
    assert [m["id"] for m in ms][:4] == ["M1", "M2", "M3", "M4"]
    st = client.get("/api/stats").get_json()
    assert sum(r["n"] for r in st["images"]) == 46


@pytest.mark.req("FR-16")
def test_images_and_detail(client):
    j = client.get("/api/images?split=test&per=5").get_json()
    assert j["total"] == 10 and len(j["rows"]) == 5 and j["rows"][0]["mask_url"]
    assert client.get(j["rows"][0]["url"]).status_code == 200


@pytest.mark.req("FR-01", "FR-03", "FR-05", "FR-07", "FR-08", "FR-14")
def test_segment_db_image_saves_case(client):
    iid = client.get("/api/images?split=test&kind=benign&per=1").get_json()["rows"][0]["id"]
    j = client.post("/api/segment", data=dict(image_id=str(iid), model="M4", px_mm="0,1"), content_type="multipart/form-data").get_json()
    assert j["metrics"]["dice"] > 0.5 and len(j["gates"]) == 4 and j["case_id"]
    c = j["confidence"]
    assert c["level"] in ("high", "medium", "low") and 0 <= c["stability"] <= 1 and c["loc"]["depth_mm"] is not None and j["uncertainty"]
    cs = client.get("/api/cases").get_json()
    assert cs["total"] >= 1 and cs["rows"][0]["model_id"] == "M4"
    assert client.get("/api/cases.csv").status_code == 200


@pytest.mark.req("FR-01", "FR-03", "NFR-08")
def test_segment_upload_rgb_and_errors(client):
    img = (np.random.default_rng(0).random((300, 420, 3)) * 255).astype(np.uint8)
    j = client.post("/api/segment", data=dict(model="M1", save="0", image=(io.BytesIO(cv2.imencode(".jpg", img)[1].tobytes()), "x.jpg")),
                    content_type="multipart/form-data").get_json()
    assert j["size"] == [420, 300] and j["attention"] is None and j["case_id"] is None
    assert client.post("/api/segment", data=dict(image=(io.BytesIO(b"xx"), "x.png")), content_type="multipart/form-data").status_code == 400
    assert client.post("/api/segment", data={}, content_type="multipart/form-data").status_code == 400


@pytest.mark.req("FR-10", "FR-13")
def test_compare_robustness_batch(client):
    s = client.get("/api/sample?type=malignant&seed=5").get_json()
    img, gt = dec(s["image"]), dec(s["gt"])
    f = lambda **k: dict(k, image=(io.BytesIO(img), "a.png"), gt=(io.BytesIO(gt), "g.png"))
    j = client.post("/api/compare", data=f(), content_type="multipart/form-data").get_json()
    assert len(j["rows"]) >= 4 and 0 <= j["agreement"] <= 100
    j = client.post("/api/robustness", data=f(kind="gauss", mode="sweep", models="M1,M4"), content_type="multipart/form-data").get_json()
    assert set(j["series"]) == {"M1", "M4"} and len(j["series"]["M1"]) == 5
    data = {"model": "M2", "images": [(io.BytesIO(img), "c1.png"), (io.BytesIO(gt), "c1_mask.png"), (io.BytesIO(b"x"), "bad.png")]}
    j = client.post("/api/batch", data=data, content_type="multipart/form-data").get_json()
    assert j["summary"]["ok"] == 1 and j["summary"]["with_gt"] == 1
    assert "ket_qua.csv" in zipfile.ZipFile(io.BytesIO(client.get(j["zip"]).data)).namelist()


@pytest.mark.req("FR-17")
def test_upload_to_db_and_delete(client):
    s = client.get("/api/sample?type=benign&seed=9").get_json()
    data = {"kind": "benign", "images": [(io.BytesIO(dec(s["image"])), "ca1.png"), (io.BytesIO(dec(s["gt"])), "ca1_mask.png")]}
    j = client.post("/api/images/upload", data=data, content_type="multipart/form-data").get_json()
    assert j["added"] == 1
    iid = j["ids"][0]
    assert client.post(f"/api/images/{iid}/split", json={"split": "train"}).status_code == 200
    assert client.delete(f"/api/images/{iid}").status_code == 200
    sample_id = client.get("/api/images?split=test&per=1").get_json()["rows"][0]["id"]
    assert client.delete(f"/api/images/{sample_id}").status_code == 400


@pytest.mark.req("FR-24")
def test_evaluate(client):
    j = client.post("/api/evaluate", json={"models": ["M1"], "split": "test"}).get_json()
    assert j[0]["n"] == 10 and 0 < j[0]["dice"] <= 1
    ev = client.get("/api/evals").get_json()
    assert any(e["model_id"] == "M1" and e["split"] == "test" for e in ev)
    r = client.post("/api/evaluate/robustness", json={"models": ["M1"], "kind": "contrast", "n": 5}).get_json()
    assert len(r["series"]["M1"]) == 5


@pytest.mark.req("FR-21", "FR-22", "FR-23")
def test_train_short_run(client):
    r = client.post("/api/train", json={"model_type": "M1", "epochs": 1, "n_train": 24, "bs": 8, "size": 64, "base": 4})
    assert r.status_code == 200, r.get_json()
    rid = r.get_json()["run_id"]
    assert client.post("/api/train", json={"model_type": "M1", "epochs": 1}).status_code == 409   # đang bận
    t0 = time.time()
    while trainer.busy() and time.time() - t0 < 120:
        time.sleep(0.5)
    run = next(x for x in client.get("/api/runs").get_json()["runs"] if x["id"] == rid)
    assert run["status"] == "done" and run["test_dice"] is not None and len(run["history"]) == 1
    assert any(m["id"] == f"R{rid}" for m in client.get("/api/models").get_json())
    assert client.delete(f"/api/runs/{rid}").status_code == 200


@pytest.mark.req("FR-11")
def test_anatomy_m4_and_baseline(client):
    iid = client.get("/api/images?split=test&kind=malignant&per=1").get_json()["rows"][0]["id"]
    j = client.post("/api/anatomy", data=dict(image_id=str(iid), model="M4"), content_type="multipart/form-data").get_json()
    assert j["flags"] == dict(ag=True, cbam=True, ds=True)
    assert len(j["enc"]) == 4 and len(j["gates"]) == 4 and len(j["heads"]) == 4 and j["heads"][-1]["main"]
    assert j["cbam"]["n"] == len(j["cbam"]["channel"]) and all(0 <= v <= 1 for v in j["cbam"]["channel"])
    assert all(g["focus"] > 0 for g in j["gates"]) and 0 <= j["metrics"]["dice"] <= 1
    b = client.post("/api/anatomy", data=dict(image_id=str(iid), model="M1"), content_type="multipart/form-data").get_json()
    assert b["cbam"] is None and b["gates"] == [] and len(b["heads"]) == 1


@pytest.mark.req("FR-12")
def test_ablation_matrix_and_image(client):
    rows = client.get("/api/ablation").get_json()
    ids = {r["id"] for r in rows}
    assert {"M1", "M2", "M4"} <= ids and all(r["test"] and r["ext"] for r in rows)
    m4 = next(r for r in rows if r["id"] == "M4"); assert (m4["ag"], m4["cbam"], m4["ds"]) == (1, 1, 1)
    # biến thể ablation không lẫn vào danh sách mô hình hay bảng đánh giá
    assert not ({m["id"] for m in client.get("/api/models").get_json()} & set(A.ABL_ONLY))
    assert not ({e["model_id"] for e in client.get("/api/evals").get_json()} & set(A.ABL_ONLY))
    iid = client.get("/api/images?split=test&kind=benign&per=1").get_json()["rows"][0]["id"]
    j = client.post("/api/ablation/image", data=dict(image_id=str(iid), ref="M1"), content_type="multipart/form-data").get_json()
    assert len(j["rows"]) == len(rows) and j["diffs"]["M1"]["fixed"] == 0 and j["diffs"]["M1"]["broke"] == 0


@pytest.mark.req("FR-18")
def test_import_stu_real_split(client):
    """Nhập ảnh thật từ thư mục data/external/STU-Hospital nếu có sẵn (không tải mạng trong kiểm thử)."""
    if not os.path.isdir(T.STU_DIR):
        pytest.skip("chưa có data/external/STU-Hospital")
    n = T.import_stu(log=lambda *a: None)
    assert n == 42
    j = client.get("/api/images?split=real&per=5").get_json()
    assert j["total"] == 42 and j["rows"][0]["mask_url"]
    r = A.trainer.evaluate("M4", "real")
    assert r["n"] == 42 and 0 < r["dice"] < 1
    db.x("DELETE FROM images WHERE dataset='stu'")   # dọn lại để các ca sau bắt đầu với 0 ảnh thật


@pytest.mark.req("FR-20")
def test_real_progress_and_origin_filter(client):
    p = client.get("/api/real/progress").get_json()
    assert p["target"] == 10000 and p["total"] == 0 and p["missing"] == 10000 and p["synthetic"] == 46
    assert client.get("/api/real/sample?type=benign").status_code == 404      # chưa nhập ảnh thật
    assert client.get("/api/real/sample?type=xyz").status_code == 400
    assert client.get("/api/images?origin=real").get_json()["total"] == 0
    assert client.get("/api/images?origin=synthetic").get_json()["total"] == 46
    # nhập vài ảnh "thật" giả lập để thử đường đi đầy đủ
    import data as D, real_data as RD
    root = os.path.join(_tmp, "raw")
    for kind in ("normal", "benign", "malignant"):
        os.makedirs(f"{root}/{kind}", exist_ok=True)
        for i in range(4):
            img, m, _ = D.make_sample(300 + i * 7 + 1000 * (kind == 'benign') + 2000 * (kind == 'malignant'), kind=kind, size=128)
            cv2.imwrite(f"{root}/{kind}/{kind}{i}.png", img); cv2.imwrite(f"{root}/{kind}/{kind}{i}_mask.png", m * 255)
    RD.import_real("fake", root, log=lambda *a: None)
    s = client.get("/api/real/sample?type=malignant").get_json()
    assert s["kind"] == "malignant" and s["dataset"] == "fake" and s["image"].startswith("data:image/png")
    assert client.get("/api/real/progress").get_json()["total"] == 12


# ---- các ca bổ sung do bước analyze (tools/spec_check.py) phát hiện còn thiếu khi viết đặc tả nền 001 ----
@pytest.mark.req("FR-04")
def test_postprocess_keeps_one_region(client):
    import data as D
    # hai khối u mô phỏng đặt cạnh nhau → khi tắt hậu xử lý mô hình ra hai vùng (đã kiểm với hạt 12 và 52)
    img = np.hstack([D.make_sample(12, kind="malignant", size=128)[0], D.make_sample(52, kind="benign", size=128)[0]])
    _, raw, _, _ = A.infer("M1", img, thr=0.5, post=False, want_att=False)
    _, kept, _, _ = A.infer("M1", img, thr=0.5, post=True, want_att=False)
    n = lambda m: cv2.connectedComponents(m.astype(np.uint8))[0] - 1
    assert n(raw) >= 2, "ảnh thử phải tạo nhiều vùng khi tắt hậu xử lý, nếu không ca này không kiểm chứng gì"
    assert n(kept) == 1


@pytest.mark.req("FR-25")
def test_stu_finetuned_model_not_scored_on_stu(client):
    assert client.post("/api/evaluate", json={"models": ["M4-STU"], "split": "real"}).get_json() == []


@pytest.mark.req("FR-27")
def test_experiment_results_served(client):
    mix = client.get("/api/mix").get_json()
    assert mix["runs"] and all("per" not in r for r in mix["runs"]) and mix["tests"]
    res = client.get("/api/results").get_json()
    assert {"main", "wilcoxon", "ablation", "external"} <= set(res)


@pytest.mark.req("FR-28")
def test_related_work_page_data(client):
    j = client.get("/api/related").get_json()
    assert {"medical", "literature", "datasets", "github", "offline"} <= set(j)
    assert all(x.get("url") or x.get("source") or x.get("ref") for x in j["literature"])


# ---- 002-ood-warning: cảnh báo ảnh lạ ----
def _png(a):
    return io.BytesIO(cv2.imencode(".png", a)[1].tobytes())


def _seg(client, img, model, **kw):
    return client.post("/api/segment", data=dict(model=model, save="0", image=(_png(img), "x.png"), **kw), content_type="multipart/form-data")


@pytest.mark.req("FR-31", "FR-32")
def test_ood_noise_is_out(client):
    noise = (np.random.default_rng(11).random((200, 260)) * 255).astype(np.uint8)
    o = _seg(client, noise, "M4").get_json()["ood"]
    assert o["level"] == "out" and o["reason"] == "features" and o["score"] > o["t99"]
    assert o["percentile"] >= 99 and "khác" in o["message"]


@pytest.mark.req("FR-31")
def test_ood_unseen_synthetic_is_not_out(client):
    import data as D
    img, _, _ = D.make_sample(123457, domain="A", size=128)
    o = _seg(client, img, "M4").get_json()["ood"]
    assert o["level"] in ("in", "borderline") and o["score"] is not None and o["t95"] < o["t99"]
    assert (o["message"] is None) == (o["level"] == "in")


@pytest.mark.req("FR-33")
def test_ood_color_photo_without_reference(client):
    yy, xx = np.mgrid[0:120, 0:160]
    photo = np.dstack([xx * 255 // 160, yy * 255 // 120, 255 - xx * 255 // 160]).astype(np.uint8)
    o = _seg(client, photo, "M4-STU").get_json()["ood"]
    assert o["level"] == "out" and o["reason"] == "color" and o["color_frac"] > 0.2


@pytest.mark.req("FR-34")
def test_ood_unknown_without_reference_still_segments(client):
    import data as D
    img, _, _ = D.make_sample(99, size=128)
    r = _seg(client, img, "M4-STU")
    j = r.get_json()
    assert r.status_code == 200 and j["mask"] and j["ood"]["level"] == "unknown"
    assert j["ood"]["reason"] == "no_reference" and j["ood"]["score"] is None and j["ood"]["message"] is None


@pytest.mark.req("FR-36")
def test_ood_columns_in_batch_csv(client):
    import csv as _csv, data as D
    noise = (np.random.default_rng(5).random((150, 150)) * 255).astype(np.uint8)
    us, _, _ = D.make_sample(123458, size=128)
    data = {"model": "M4", "images": [(_png(noise), "nhieu.png"), (_png(us), "sieuam.png")]}
    j = client.post("/api/batch", data=data, content_type="multipart/form-data").get_json()
    assert j["summary"]["ood_out"] >= 1 and all("ood" in r for r in j["rows"])
    text = zipfile.ZipFile(io.BytesIO(client.get(j["zip"]).data)).read("ket_qua.csv").decode("utf-8-sig")
    rows = {r["name"]: r for r in _csv.DictReader(io.StringIO(text))}
    assert rows["nhieu"]["muc_khac_la"] == "out" and float(rows["nhieu"]["diem_khac_la"]) > 0
    assert rows["sieuam"]["muc_khac_la"] in ("in", "borderline")


# ---- rà soát 2026-12-19: các ca trước đây gắn mã yêu cầu nhưng chưa kiểm hết nội dung yêu cầu ----
def _seg_db(client, **kw):
    iid = client.get("/api/images?split=test&kind=malignant&per=1").get_json()["rows"][0]["id"]
    return client.post("/api/segment", data=dict(image_id=str(iid), save="0", **kw), content_type="multipart/form-data").get_json()


@pytest.mark.req("FR-02")
def test_threshold_is_clamped(client):
    assert _seg_db(client, model="M2", threshold="2")["threshold"] == 0.95
    assert _seg_db(client, model="M2", threshold="-1")["threshold"] == 0.05


@pytest.mark.req("FR-05", "FR-06", "NFR-01", "SC-02@001")
def test_morphology_and_metrics_fields(client):
    t0 = time.perf_counter()
    j = _seg_db(client, model="M4", px_mm="0,1")
    assert time.perf_counter() - t0 <= 2.0                      # SC-02@001: trả kết quả trong 2 giây
    m = j["metrics"]
    for k in ("area_px", "area_ratio", "area_mm2", "max_diameter_px", "max_diameter_mm", "circularity", "solidity", "aspect_ratio",
              "dice", "iou", "precision", "recall", "hd95_px"):
        assert m.get(k) is not None, k
    assert m["area_mm2"] == pytest.approx(m["area_px"] * 0.01, rel=0.02, abs=0.2)
    assert j["confidence"]["loc"]["depth_mm"] is not None        # vị trí
    assert j["inference_ms"] <= 100                               # NFR-01


@pytest.mark.req("FR-07")
def test_no_tumour_reported(client):
    flat = np.full((160, 200), 0, np.uint8)
    j = _seg(client, flat, "M1").get_json()
    assert not j["metrics"]["detected"] and j["confidence"]["level"] == "none"


@pytest.mark.req("FR-14", "NFR-04")
def test_cases_filter_delete_clear(client):
    for mid in ("M1", "M2"):
        iid = client.get("/api/images?split=test&per=1").get_json()["rows"][0]["id"]
        client.post("/api/segment", data=dict(image_id=str(iid), model=mid), content_type="multipart/form-data")
    j = client.get("/api/cases?model=M2&per=1").get_json()
    assert j["total"] >= 1 and len(j["rows"]) == 1 and all(r["model_id"] == "M2" for r in j["rows"])
    cid = j["rows"][0]["id"]; before = client.get("/api/cases").get_json()["total"]
    client.delete(f"/api/cases/{cid}")
    assert client.get("/api/cases").get_json()["total"] == before - 1
    cols = {r["name"] for r in db.q("PRAGMA table_info(cases)")}
    assert not {c for c in cols if any(w in c for w in ("patient", "name", "dob", "phone", "address"))}   # NFR-04
    client.post("/api/cases/clear")
    assert client.get("/api/cases").get_json()["total"] == 0


@pytest.mark.req("FR-21", "FR-24")
def test_train_can_stop_and_eval_reports_time_hd95(client):
    r = client.post("/api/train", json={"model_type": "M1", "epochs": 40, "n_train": 24, "bs": 8, "size": 64, "base": 4})
    rid = r.get_json()["run_id"]; t0 = time.time()
    while time.time() - t0 < 120:
        run = next(x for x in client.get("/api/runs").get_json()["runs"] if x["id"] == rid)
        if run["history"]:
            break
        time.sleep(0.3)
    assert client.post("/api/train/stop").get_json()["stopped"] == rid
    while trainer.busy() and time.time() - t0 < 120:
        time.sleep(0.3)
    run = next(x for x in client.get("/api/runs").get_json()["runs"] if x["id"] == rid)
    assert run["status"] == "stopped" and 1 <= len(run["history"]) < 40
    assert {"loss", "val_dice"} <= set(run["history"][0])
    client.delete(f"/api/runs/{rid}")
    e = client.post("/api/evaluate", json={"models": ["M1"], "split": "test"}).get_json()[0]
    assert e.get("hd95") is not None and e.get("ms") is not None


@pytest.mark.req("FR-32")
def test_ood_warning_shown_in_ui_and_report(client):
    pw = pytest.importorskip("playwright.sync_api")
    import threading
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", 0, A.app, threaded=True); port = srv.server_port
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yy, xx = np.mgrid[0:120, 0:160]
    photo = np.dstack([xx * 255 // 160, yy * 255 // 120, 255 - xx * 255 // 160]).astype(np.uint8)
    path = os.path.join(_tmp, "anh_mau.png"); cv2.imwrite(path, photo)
    try:
        with pw.sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception as e:  # noqa: BLE001
                pytest.skip(f"chưa cài trình duyệt Playwright: {e}")
            pg = b.new_page(); pg.add_init_script("window.print = () => {}")
            pg.goto(f"http://127.0.0.1:{port}/#seg"); pg.wait_for_timeout(800)
            pg.set_input_files("#file", path); pg.select_option("#model", "M4"); pg.click("#run")
            pg.wait_for_selector("#resBox .ood-warn.out", timeout=30000)
            assert "Ảnh lạ" in pg.inner_text("#resBox .ood-warn")
            pg.click("#print"); pg.wait_for_timeout(300)
            assert "Ảnh lạ" in pg.inner_text("#report") and "không thay thế" in pg.inner_text("#report")
            b.close()
    finally:
        srv.shutdown()
