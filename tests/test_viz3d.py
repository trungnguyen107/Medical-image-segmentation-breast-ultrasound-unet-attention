"""Kiểm thử đơn vị cho viz3d.py – đặc tả specs/003-giao-dien-3d (ca API và giao diện nằm trong test_api.py)."""
import os, sys, tempfile, time

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import torch  # noqa: E402
import data as D  # noqa: E402
import models as M  # noqa: E402
import ood  # noqa: E402
import trainer  # noqa: E402
import viz3d  # noqa: E402

BUILTIN = ["M1", "M2", "M3", "M4", "M4-MIX", "M4-BUSI", "M4-STU"]
MAPPED = ["M1", "M2", "M3", "M4", "M4-MIX"]


def _node(a, nid):
    return next(n for n in a["nodes"] if n["id"] == nid)


@pytest.mark.req("FR-37")
def test_arch_matches_trace():
    m, ck = trainer.load_model("M4")
    a = viz3d.arch(m, ck["size"])
    x = torch.from_numpy(D.preprocess(D.make_sample(5, domain="A")[0], ck["size"]))[None, None]
    tr = M.trace(m, x)
    for i, f in enumerate(tr["enc"]):
        n = _node(a, f"enc{i}")
        assert (n["c"], n["h"], n["w"]) == tuple(f.shape[1:])
    assert (_node(a, "bott")["c"], _node(a, "bott")["h"]) == (tr["bott"].shape[1], tr["bott"].shape[2])
    assert sum(n["params"] for n in a["nodes"]) == M.count_params(m) == a["params"]


@pytest.mark.req("FR-37", "SC-01@003")
def test_arch_all_models_match_real_layers():
    for mid in BUILTIN:
        m, ck = trainer.load_model(mid)
        a = viz3d.arch(m, ck["size"])
        assert a["params"] == M.count_params(m) == sum(n["params"] for n in a["nodes"]), mid
        base, size = ck["base"], ck["size"]
        for i in range(a["depth"]):
            for kind in ("enc", "dec"):
                n = _node(a, f"{kind}{i}")
                assert (n["h"], n["w"], n["c"]) == (size >> i, size >> i, base << i), (mid, n)
        assert _node(a, "bott")["c"] == base << a["depth"]
        ids = {n["id"] for n in a["nodes"]}
        assert all(e[0] in ids and e[1] in ids for e in a["edges"]), mid


@pytest.mark.req("FR-39")
def test_arch_reflects_components():
    m1 = viz3d.arch(*(lambda m, ck: (m, ck["size"]))(*trainer.load_model("M1")))
    kinds1 = [n["kind"] for n in m1["nodes"]]
    assert "gate" not in kinds1 and "cbam" not in kinds1 and "aux" not in kinds1
    assert m1["has"] == dict(gate=False, cbam=False, se=False, deep_sup=False)
    assert any(e[2] == "skip" and e[0] == "enc0" and e[1] == "dec0" for e in m1["edges"])
    m4 = viz3d.arch(*(lambda m, ck: (m, ck["size"]))(*trainer.load_model("M4")))
    kinds4 = [n["kind"] for n in m4["nodes"]]
    assert kinds4.count("gate") == 4 and kinds4.count("cbam") == 1 and kinds4.count("aux") == 3
    aux = [n for n in m4["nodes"] if n["kind"] == "aux"]
    assert all(n["train_only"] and "huấn luyện" in n["label"] for n in aux)
    assert any(e[2] == "gating" and e[1] == "gate3" for e in m4["edges"])
    m3 = viz3d.arch(*(lambda m, ck: (m, ck["size"]))(*trainer.load_model("M3")))
    assert not m3["has"]["gate"] and not m3["has"]["cbam"]     # M3: CBAM trong mọi khối, không có khối CBAM tầng đáy riêng


@pytest.mark.req("FR-41")
def test_radial_is_monotonic_with_shell_at_t99():
    t99 = 20.0
    s = np.linspace(0, 400, 4001)
    r = viz3d.radial(s, t99)
    assert np.all(np.diff(r) >= 0) and r[0] == 0
    assert viz3d.radial(t99, t99) == pytest.approx(1.0)
    assert viz3d.radial(t99 * 1.0001, t99) > 1.0 and viz3d.radial(t99 * 0.9999, t99) < 1.0
    lim = t99 * np.exp(viz3d.R_MAX - 1)
    inside = s[s < lim * 0.999]
    assert np.all(np.diff(viz3d.radial(inside, t99)) > 0)       # đồng biến chặt tới rìa
    assert viz3d.radial(1e6, t99) == pytest.approx(viz3d.R_MAX)


@pytest.mark.req("FR-43")
def test_build_save_read_map_and_reject_mismatch():
    rng = np.random.default_rng(3)
    F = rng.normal(size=(80, 12)) @ rng.normal(size=(12, 12))
    ref = ood.fit_reference(F)
    G = rng.normal(size=(15, 12)) * 3
    m = viz3d.build_map(F, ref, [("x", "Nhóm thử", G)])
    assert np.allclose(np.sort(m["ref_score"]), ref["cv_scores"])
    assert np.allclose(np.linalg.norm(m["ref_pos"], axis=1), viz3d.radial(m["ref_score"], ref["t99"]))
    gs = m["groups"][0]
    assert np.allclose(gs["score"], ood.mahalanobis(G, ref["mu"], ref["precision"]))
    p = os.path.join(tempfile.mkdtemp(), "x.oodmap.npz")
    viz3d.save_map(p, m)
    back = viz3d.read_map(p, ref)
    assert back is not None and back["groups"][0]["label"] == "Nhóm thử"
    assert np.allclose(back["ref_pos"], m["ref_pos"], atol=1e-5)
    other = dict(ref, t99=ref["t99"] * 1.1)
    assert viz3d.read_map(p, other) is None                     # dựng từ thống kê khác → bỏ
    assert viz3d.read_map(p, dict(ref, dim=13)) is None
    assert viz3d.read_map(p + ".khong-co", ref) is None
    bad = p.replace("x.oodmap", "bad.oodmap"); open(bad, "wb").write(b"hong")
    assert viz3d.read_map(bad, ref) is None


@pytest.mark.req("FR-41", "FR-43", "SC-02@003")
def test_map_shell_matches_level_for_all_eval_points():
    for mid in MAPPED:
        m = viz3d.load_map(mid)
        assert m is not None, f"{mid}: thiếu hoặc không khớp dữ liệu bản đồ"
        pts = [(m["ref_pos"], m["ref_score"])] + [(g["pos"], g["score"]) for g in m["groups"]]
        assert len(m["groups"]) == 2
        for pos, sc in pts:
            r = np.linalg.norm(pos, axis=1)
            tie = np.abs(sc - m["t99"]) < 1e-3                      # lưu float32: bỏ qua điểm sát ngưỡng
            assert np.all(((r > 1.0) == (sc > m["t99"])) | tie), mid
            assert np.all(r <= viz3d.R_MAX + 1e-4)


@pytest.mark.req("FR-41")
def test_locate_noise_outside_and_ultrasound_inside():
    rng = np.random.default_rng(0)
    noise = rng.integers(0, 256, (128, 128), dtype=np.uint8)
    us = D.make_sample(97000, domain="A")[0]
    Fn, Fu = ood.extract("M4", [noise, us])
    ln, lu = viz3d.locate("M4", Fn), viz3d.locate("M4", Fu)
    assert np.linalg.norm(ln["pos"]) > 1
    far = viz3d.locate("M4", Fu + 50.0)                            # đặc trưng rất xa → chặn ở rìa, có cờ "vượt rìa"
    assert far["edge"] and np.linalg.norm(far["pos"]) == pytest.approx(viz3d.R_MAX, abs=1e-3)
    assert np.linalg.norm(lu["pos"]) <= 1 and not lu["edge"]
    assert viz3d.locate("M4-STU", Fu) is None                     # chưa có thống kê → không có bản đồ


@pytest.mark.req("NFR-12", "SC-04@003")
def test_locate_is_cheap():
    F = ood.extract("M4-MIX", [D.make_sample(97001, domain="A")[0]])[0]
    viz3d.locate("M4-MIX", F)
    ts = []
    for _ in range(200):
        t0 = time.perf_counter(); viz3d.locate("M4-MIX", F); ts.append(time.perf_counter() - t0)
    assert np.median(ts) * 1000 < 1.0
