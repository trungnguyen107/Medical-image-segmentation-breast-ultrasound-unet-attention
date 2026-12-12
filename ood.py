"""Cảnh báo ảnh lạ (ngoài phân bố dữ liệu huấn luyện) – đặc tả specs/002-ood-warning.

Ý tưởng: trong cùng lượt suy luận, lấy đặc trưng tầng đáy của mô hình (trung bình và độ lệch chuẩn theo
không gian) và của khối mã hóa sâu nhất (trung bình), đo khoảng cách Mahalanobis tới thống kê của một tập ảnh tham chiếu và so với hai
ngưỡng p95/p99 lấy bằng kiểm chéo 5 phần. Trước đó, quy tắc đơn giản loại ngay ảnh màu và ảnh đồng màu.

Dựng thống kê:
    python ood.py build --synthetic M1 M2 M3 M4     # 200 ảnh mô phỏng miền A (hạt 900000…)
    python ood.py build --real M4-MIX               # nửa bệnh nhân tập kiểm tra BUS-BRA + BrEaST
"""
import argparse
import csv
import hashlib
import json
import os

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
VERSION = 1
FEATURE = "bott_mean_std_enc_mean"
COLOR_FRAC_MAX = 0.20      # > 20% điểm ảnh bão hòa màu → không phải ảnh siêu âm B-mode
FLAT_STD_MIN = 4.0         # độ lệch chuẩn mức xám < 4 → ảnh đồng màu
SYN_SEED0, SYN_N = 900000, 200
_cache = {}

MSG = {
    "color": "Ảnh có nhiều vùng màu ({pct}% điểm ảnh), không giống ảnh siêu âm thang xám mà mô hình đã học. "
             "Kết quả phân đoạn có thể sai – hãy kiểm tra bằng mắt.",
    "flat": "Ảnh gần như đồng một màu, không có cấu trúc mô để phân đoạn. Kết quả không có ý nghĩa.",
    "out": "Ảnh này khác xa dữ liệu mô hình đã học (điểm khác lạ cao hơn {p}% ảnh tham chiếu). "
           "Kết quả phân đoạn có thể sai – hãy kiểm tra bằng mắt.",
    "borderline": "Ảnh hơi khác dữ liệu mô hình đã học (điểm khác lạ cao hơn {p}% ảnh tham chiếu). "
                  "Nên xem kỹ đường biên trước khi dùng các số đo.",
}


# ------------------------------------------------------------------ kiểm tra đầu vào (FR-33) ------------------
def color_fraction(bgr):
    """Tỉ lệ điểm ảnh bão hòa màu (S > 64 và V > 40 trong HSV) của ảnh BGR; ảnh xám trả 0."""
    if bgr is None or bgr.ndim == 2:
        return 0.0
    bgr = bgr[..., :3]
    if bgr.dtype != np.uint8:
        bgr = cv2.normalize(bgr, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    hsv = cv2.cvtColor(np.ascontiguousarray(bgr), cv2.COLOR_BGR2HSV)
    return float(((hsv[..., 1] > 64) & (hsv[..., 2] > 40)).mean())


def input_check(gray, color_frac=0.0):
    """Trả 'color', 'flat' hoặc None."""
    if color_frac > COLOR_FRAC_MAX:
        return "color"
    if float(gray.std()) < FLAT_STD_MIN:
        return "flat"
    return None


# ------------------------------------------------------------------ đặc trưng tầng đáy -------------------------
def attach(model):
    """Gắn móc vào tầng đáy (sau CBAM nếu có) một lần; lượt suy luận nào cũng ghi đè model._ood_last."""
    if getattr(model, "_ood_hooked", False):
        return model
    model.bott_att.register_forward_hook(lambda m, i, o: setattr(model, "_ood_last", o.detach()))
    model.enc[-1].register_forward_hook(lambda m, i, o: setattr(model, "_ood_enc", o.detach()))
    model._ood_hooked = True
    return model


def take(model):
    """Vector đặc trưng của lượt suy luận gần nhất, ảnh đầu tiên: trung bình và độ lệch chuẩn theo không gian ở
    tầng đáy, nối với trung bình theo không gian ở khối mã hóa sâu nhất (128 + 128 + 64 = 320 chiều khi base = 8)."""
    t = getattr(model, "_ood_last", None)
    if t is None:
        return None
    t, e = t[0], model._ood_enc[0]
    return np.concatenate([t.mean((1, 2)).numpy(), t.std((1, 2)).numpy(), e.mean((1, 2)).numpy()]).astype(np.float64)


def extract(model_id, images):
    """Đặc trưng của nhiều ảnh xám uint8 với một mô hình (một lượt, không lật ngang)."""
    import torch
    import data as D
    import trainer
    model, ck = trainer.load_model(model_id)
    attach(model)
    out = []
    with torch.no_grad():
        for img in images:
            model(torch.from_numpy(D.preprocess(img, ck["size"]))[None, None])
            out.append(take(model))
    return np.array(out)


# ------------------------------------------------------------------ thống kê tham chiếu (FR-35) ---------------
def ledoit_wolf(X):
    """Hiệp phương sai co rút Ledoit–Wolf (2004) về đường chéo μI – cùng công thức với scikit-learn.

    Trả (ma trận hiệp phương sai, hệ số co rút)."""
    X = np.asarray(X, np.float64)
    n, p = X.shape
    X = X - X.mean(0)
    emp = X.T @ X / n
    X2 = X ** 2
    tr = X2.sum(0) / n
    mu = tr.sum() / p
    beta_ = (X2.T @ X2).sum()
    delta_ = (emp ** 2).sum()
    beta = (beta_ / n - delta_) / (p * n)
    delta = (delta_ - 2.0 * mu * tr.sum() + p * mu ** 2) / p
    beta = min(beta, delta)
    s = 0.0 if beta == 0 else beta / delta
    cov = (1.0 - s) * emp
    cov.flat[:: p + 1] += s * mu
    return cov, float(s)


def _fit(F):
    cov, s = ledoit_wolf(F)
    P = np.linalg.inv(cov)
    return F.mean(0), (P + P.T) / 2, s


def mahalanobis(F, mu, P):
    d = np.atleast_2d(F) - mu
    return np.sqrt(np.maximum(np.einsum("ij,jk,ik->i", d, P, d), 0))


def fit_reference(F, source="", folds=5, seed=0):
    """Thống kê tham chiếu + ngưỡng p95/p99 trên điểm kiểm chéo (không tính ngưỡng trên chính điểm đã khớp)."""
    F = np.asarray(F, np.float64)
    n = len(F)
    idx = np.random.default_rng(seed).permutation(n)
    cv = np.zeros(n)
    for k in range(folds):
        te = idx[k::folds]
        tr = np.setdiff1d(idx, te)
        mu, P, _ = _fit(F[tr])
        cv[te] = mahalanobis(F[te], mu, P)
    mu, P, s = _fit(F)
    cv = np.sort(cv)
    return dict(version=VERSION, feature=FEATURE, dim=F.shape[1], mu=mu, precision=P, shrinkage=s, cv_scores=cv,
                t95=float(np.quantile(cv, 0.95)), t99=float(np.quantile(cv, 0.99)), n=n, source=source)


def save_reference(path, ref):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    np.savez_compressed(path, version=ref["version"], feature=ref["feature"], dim=ref["dim"],
                        mu=np.float32(ref["mu"]), precision=np.float32(ref["precision"]), shrinkage=ref["shrinkage"],
                        cv_scores=np.float32(ref["cv_scores"]), t95=ref["t95"], t99=ref["t99"], n=ref["n"], source=ref["source"])


def read_reference(path, dim=None):
    """Đọc tệp thống kê; tệp không có, hỏng, khác định dạng hoặc khác số chiều → None (FR-34)."""
    try:
        z = np.load(path, allow_pickle=False)
        ref = dict(version=int(z["version"]), feature=str(z["feature"]), dim=int(z["dim"]),
                   mu=z["mu"].astype(np.float64), precision=z["precision"].astype(np.float64), shrinkage=float(z["shrinkage"]),
                   cv_scores=z["cv_scores"].astype(np.float64), t95=float(z["t95"]), t99=float(z["t99"]), n=int(z["n"]),
                   source=str(z["source"]))
    except Exception:
        return None
    ok = (ref["version"] == VERSION and ref["feature"] == FEATURE and ref["mu"].shape == (ref["dim"],)
          and ref["precision"].shape == (ref["dim"], ref["dim"]) and 0 < ref["t95"] <= ref["t99"]
          and (dim is None or ref["dim"] == dim))
    return ref if ok else None


def ref_path(model_id):
    """Tệp thống kê nằm cạnh tệp trọng số: weights/final, weights/ablation hoặc weights/real."""
    if model_id.startswith("R"):
        return None
    for sub in ("final", "ablation", "real"):
        if os.path.exists(os.path.join(ROOT, "weights", sub, model_id + ".pt")):
            return os.path.join(ROOT, "weights", sub, model_id + ".ood.npz")
    return None


def load_reference(model_id, dim=None):
    key = (model_id, dim)
    if key not in _cache:
        p = ref_path(model_id)
        _cache[key] = read_reference(p, dim) if p else None
    return _cache[key]


# ------------------------------------------------------------------ đánh giá một ảnh (FR-31…FR-34) ------------
def assess(model_id, feat, gray, color_frac=0.0):
    rule = input_check(gray, color_frac)
    ref = load_reference(model_id, None if feat is None else len(feat))
    out = dict(level="unknown", reason="no_reference", score=None, percentile=None, t95=None, t99=None,
               color_frac=round(float(color_frac), 4), message=None)
    if ref is not None and feat is not None:
        sc = float(mahalanobis(feat, ref["mu"], ref["precision"])[0])
        pct = 100.0 * np.searchsorted(ref["cv_scores"], sc, side="right") / ref["n"]
        level = "out" if sc > ref["t99"] else "borderline" if sc > ref["t95"] else "in"
        out.update(level=level, reason="features" if level != "in" else None, score=round(sc, 3),
                   percentile=round(float(pct), 1), t95=round(ref["t95"], 3), t99=round(ref["t99"], 3))
        if level != "in":
            out["message"] = MSG[level].format(p=int(min(pct, 99)) if level == "out" else int(pct))
    if rule:
        out.update(level="out", reason=rule, message=MSG[rule].format(pct=round(color_frac * 100)))
    return out


# ------------------------------------------------------------------ dựng thống kê (CLI) -----------------------
def _patient_half(pid):
    return int(hashlib.md5(pid.encode()).hexdigest(), 16) % 2


def real_split(data_dir=os.path.join(ROOT, "data")):
    """Chia ảnh kiểm tra thật theo bệnh nhân: BUS-BRA + BrEaST nửa 0 → tham chiếu; nửa 1 và STU → đánh giá."""
    rows = list(csv.DictReader(open(os.path.join(data_dir, "sources.csv"), encoding="utf-8-sig")))
    cal, ev = [], []
    for r in rows:
        ds = r["dataset"]
        rel = f"stu/{r['file']}" if ds == "stu" else f"{ds}/{r['class']}/{r['file']}"
        item = dict(file=rel, dataset=ds, patient=r["patient"], kind=r["class"])
        if ds in ("busbra", "breast") and _patient_half(r["patient"]) == 0:
            cal.append(item)
        else:
            ev.append(item)
    return cal, ev


def build_synthetic(models):
    import data as D
    imgs = [D.make_sample(SYN_SEED0 + i, domain="A")[0] for i in range(SYN_N)]
    for m in models:
        ref = fit_reference(extract(m, imgs), source=f"{SYN_N} ảnh mô phỏng miền A, hạt {SYN_SEED0}–{SYN_SEED0 + SYN_N - 1}")
        save_reference(ref_path(m), ref)
        print(f"{m}: n={ref['n']} dim={ref['dim']} co rút={ref['shrinkage']:.3f} p95={ref['t95']:.2f} p99={ref['t99']:.2f}")


def build_real(models, data_dir=os.path.join(ROOT, "data")):
    import imio
    cal, ev = real_split(data_dir)
    imgs = [imio.imread(os.path.join(data_dir, it["file"]), cv2.IMREAD_GRAYSCALE) for it in cal]
    for m in models:
        ref = fit_reference(extract(m, imgs), source=f"{len(cal)} ảnh kiểm tra BUS-BRA + BrEaST (nửa bệnh nhân theo băm MD5)")
        save_reference(ref_path(m), ref)
        print(f"{m}: n={ref['n']} dim={ref['dim']} co rút={ref['shrinkage']:.3f} p95={ref['t95']:.2f} p99={ref['t99']:.2f}")
    json.dump(dict(rule="MD5(mã bệnh nhân) mod 2 = 0 trong BUS-BRA và BrEaST → tham chiếu; còn lại và STU → đánh giá",
                   calibration=[it["file"] for it in cal], evaluation=[it["file"] for it in ev]),
              open(os.path.join(ROOT, "results", "ood_split.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(description="Dựng thống kê tham chiếu cho cảnh báo ảnh lạ")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--synthetic", nargs="*", default=[])
    b.add_argument("--real", nargs="*", default=[])
    b.add_argument("--data", default=os.path.join(ROOT, "data"))
    a = ap.parse_args()
    import torch
    torch.manual_seed(0); torch.set_num_threads(max(1, os.cpu_count() or 1))
    if a.synthetic:
        build_synthetic(a.synthetic)
    if a.real:
        build_real(a.real, a.data)


if __name__ == "__main__":
    main()
