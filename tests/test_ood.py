"""Kiểm thử đơn vị cho ood.py – đặc tả specs/002-ood-warning (ca API nằm trong test_api.py)."""
import os, sys, tempfile

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ood  # noqa: E402
import data as D  # noqa: E402


@pytest.mark.req("FR-35")
def test_ledoit_wolf_matches_sklearn_and_is_positive_definite():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(40, 25)) @ rng.normal(size=(25, 25))      # ít mẫu hơn số chiều×2: cần co rút
    cov, s = ood.ledoit_wolf(X)
    assert 0 < s < 1 and np.allclose(cov, cov.T)
    assert np.linalg.eigvalsh(cov).min() > 0
    sk = pytest.importorskip("sklearn.covariance")
    ref = sk.LedoitWolf().fit(X)
    assert np.allclose(cov, ref.covariance_, rtol=1e-6, atol=1e-8) and abs(s - ref.shrinkage_) < 1e-9


@pytest.mark.req("FR-35", "FR-34")
def test_fit_save_read_reference():
    rng = np.random.default_rng(1)
    F = rng.normal(size=(60, 8))
    ref = ood.fit_reference(F, source="thử")
    assert ref["n"] == 60 and ref["dim"] == 8 and ref["t99"] >= ref["t95"] > 0
    assert len(ref["cv_scores"]) == 60 and np.all(np.diff(ref["cv_scores"]) >= 0)
    p = os.path.join(tempfile.mkdtemp(), "x.ood.npz")
    ood.save_reference(p, ref)
    back = ood.read_reference(p, dim=8)
    assert back is not None and np.allclose(back["mu"], ref["mu"]) and back["t99"] == pytest.approx(ref["t99"])
    assert ood.read_reference(p, dim=9) is None                     # khác số chiều → coi như chưa có
    assert ood.read_reference(p + ".khong-co", dim=8) is None
    bad = p.replace("x.ood", "bad.ood"); open(bad, "wb").write(b"hong")
    assert ood.read_reference(bad, dim=8) is None                   # tệp hỏng → coi như chưa có


@pytest.mark.req("FR-33")
def test_input_check_rules():
    us, _, _ = D.make_sample(4242, size=128)
    assert ood.input_check(us, color_frac=0.0) is None
    assert ood.input_check(us, color_frac=0.5) == "color"
    assert ood.input_check(us, color_frac=0.05) is None             # vài vạch đánh dấu màu vẫn qua
    assert ood.input_check(np.full((80, 80), 120, np.uint8)) == "flat"


@pytest.mark.req("FR-33")
def test_color_fraction_of_bgr_images():
    gray3 = np.repeat(D.make_sample(7, size=96)[0][..., None], 3, 2)
    assert ood.color_fraction(gray3) == 0.0
    vivid = np.zeros((60, 60, 3), np.uint8); vivid[..., 2] = 220     # đỏ rực
    assert ood.color_fraction(vivid) > 0.9
