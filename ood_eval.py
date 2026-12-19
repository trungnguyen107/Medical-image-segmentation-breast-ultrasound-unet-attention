"""Đo tiêu chí thành công SC-01…SC-04 của tính năng cảnh báo ảnh lạ (specs/002-ood-warning).

Chạy:  python ood_eval.py [--data data] [--model M4-MIX]
       python ood_eval.py --compare        # tái lập bảng so sánh 6 phương án trong specs/002-ood-warning/research.md
Ghi:   results/ood_results.json (hoặc results/ood_compare.json với --compare)

Tập đánh giá là các ảnh KHÔNG dùng để dựng thống kê tham chiếu (results/ood_split.json): nửa bệnh nhân còn lại
của BUS-BRA và BrEaST và 42 ảnh STU (bệnh viện khác). Ảnh không phải siêu âm: ảnh mẫu của scikit-image (nếu
máy có thư viện này), nhiễu và ảnh đồng màu. Dice tính ở độ phân giải đầu vào của mô hình, không lật ngang.
"""
import argparse
import json
import os
import time

import cv2
import numpy as np
import torch

import data as D
import imio
import metrics as MT
import ood
import trainer

ROOT = os.path.dirname(os.path.abspath(__file__))


def run_one(model, ck, mid, gray, color_frac=0.0, gt=None):
    size = ck["size"]
    x = torch.from_numpy(D.preprocess(gray, size))[None, None]
    with torch.no_grad():
        prob = torch.sigmoid(model(x))[0, 0].numpy()
    t0 = time.perf_counter()
    o = ood.assess(mid, ood.take(model), gray, color_frac)
    ms = (time.perf_counter() - t0) * 1000
    dice = None
    if gt is not None:
        g = D._letterbox(gt.astype(np.uint8) * 255, size, cv2.INTER_NEAREST) > 127
        dice = float(MT.dice(prob > 0.5, g))
    return o, dice, ms


def rates(levels):
    n = len(levels)
    return dict(n=n, out_rate=round(sum(l == "out" for l in levels) / n, 4),
                borderline_rate=round(sum(l == "borderline" for l in levels) / n, 4)) if n else dict(n=0)


def natural_images():
    out = []
    try:
        import skimage.data as SD
    except Exception:
        return out
    for name in ["camera", "astronaut", "coffee", "chelsea", "rocket", "coins", "moon", "page", "text", "horse", "brick",
                 "grass", "gravel", "cell", "clock", "immunohistochemistry", "retina", "logo", "binary_blobs",
                 "checkerboard", "colorwheel", "microaneurysms", "shepp_logan_phantom"]:
        try:
            a = getattr(SD, name)()
        except Exception:
            continue
        if a.dtype == bool:
            a = a.astype(np.uint8) * 255
        a = cv2.normalize(a.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        bgr = a[..., :3][..., ::-1].copy() if a.ndim == 3 else a
        out.append((name, bgr))
        h, w = bgr.shape[:2]
        out.append((name + "_crop", bgr[: h // 2, w // 4: w // 4 + h // 2].copy()))
    return out


def corrupt(img, gt, k):
    if k == "invert":
        return 255 - img, gt
    if k == "rot90":
        return np.ascontiguousarray(np.rot90(img)), np.ascontiguousarray(np.rot90(gt))
    if k == "flipud":
        return np.ascontiguousarray(img[::-1]), np.ascontiguousarray(gt[::-1])
    if k == "blur":
        return cv2.GaussianBlur(img, (0, 0), 6), gt
    if k == "dark":
        return (img * 0.25).astype(np.uint8), gt


def compare(model, ck, mid, ev, cal_imgs):
    """Giai đoạn 0 (research.md): 3 bộ đặc trưng × 2 cách đo khoảng cách, ngưỡng p95/p99 trên điểm kiểm chéo 5 phần."""
    def feats(imgs):
        out = []
        with torch.no_grad():
            for im in imgs:
                model(torch.from_numpy(D.preprocess(im, ck["size"]))[None, None]); out.append(ood.take(model))
        return np.array(out)
    Fc = feats(cal_imgs)
    cb = int(model._ood_last.shape[1])     # số kênh tầng đáy; vector = [TB đáy | ĐLC đáy | TB khối mã hóa sâu nhất]
    assert Fc.shape[1] == 2 * cb + int(model._ood_enc.shape[1])
    variants = {"day_tb": slice(0, cb), "day_tb_dlc": slice(0, 2 * cb), "day_va_ma_hoa": slice(0, Fc.shape[1])}
    rng = np.random.default_rng(0)
    groups = {"trong_mien": [it["img"] for it in ev],
              "anh_tu_nhien": [cv2.cvtColor(b, cv2.COLOR_BGR2GRAY) if b.ndim == 3 else b for _, b in natural_images()],
              "nhieu": [(rng.random((300, 400)) * 255).astype(np.uint8) for _ in range(5)] +
                       [np.clip(rng.normal(128, 40, (300, 400)), 0, 255).astype(np.uint8) for _ in range(5)],
              "mo_phong": [D.make_sample(70000 + i, domain=dm)[0] for dm in ("A", "B") for i in range(20)]}
    for k in ["invert", "rot90"]:
        groups[k] = [corrupt(it["img"], it["gt"], k)[0] for it in ev if it["gt"] is not None]
    FG = {g: feats(v) for g, v in groups.items()}
    dice = np.array([it["dice"] for it in ev])
    nrm = lambda X: X / np.linalg.norm(X, axis=1, keepdims=True)
    knn = lambda X, C: np.sort(1 - nrm(X) @ nrm(C).T, 1)[:, :5].mean(1)
    rows = []
    for vn, sl in variants.items():
        C = Fc[:, sl]; idx = np.random.default_rng(0).permutation(len(C))
        for method in ("mahalanobis", "knn"):
            cv = np.zeros(len(C))
            for f in range(5):
                te = idx[f::5]; tr = np.setdiff1d(idx, te)
                if method == "mahalanobis":
                    mu, P, _ = ood._fit(C[tr]); cv[te] = ood.mahalanobis(C[te], mu, P)
                else:
                    cv[te] = knn(C[te], C[tr])
            t95, t99 = np.quantile(cv, [0.95, 0.99])
            if method == "mahalanobis":
                mu, P, _ = ood._fit(C); score = lambda X: ood.mahalanobis(X[:, sl], mu, P)
            else:
                score = lambda X: knn(X[:, sl], C)
            si = score(FG["trong_mien"]); fl = si > t95
            row = dict(features=vn, dim=int(C.shape[1]), method=method, false_alarm_p95=round(float((si > t95).mean()), 4),
                       false_alarm_p99=round(float((si > t99).mean()), 4),
                       dice_flagged=round(float(dice[fl].mean()), 4) if fl.any() else None, dice_unflagged=round(float(dice[~fl].mean()), 4))
            if method == "mahalanobis":   # ngưỡng tính ngay trên điểm đã dùng để khớp (không kiểm chéo) – để thấy vì sao FR-35 cấm
                ins = ood.mahalanobis(C, mu, P)
                row["false_alarm_p95_insample"] = round(float((si > np.quantile(ins, 0.95)).mean()), 4)
                row["false_alarm_p99_insample"] = round(float((si > np.quantile(ins, 0.99)).mean()), 4)
            for g in ("anh_tu_nhien", "nhieu", "mo_phong", "invert", "rot90"):
                row["out_" + g] = round(float((score(FG[g]) > t99).mean()), 4)
            rows.append(row)
            print(row)
    return dict(n_calibration=len(Fc), n_in_domain=len(ev), groups={g: len(v) for g, v in groups.items()}, rows=rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data"))
    ap.add_argument("--model", default="M4-MIX")
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    torch.manual_seed(0); torch.set_num_threads(2)
    mid = a.model
    model, ck = trainer.load_model(mid); ood.attach(model)
    split = json.load(open(os.path.join(ROOT, "results", "ood_split.json"), encoding="utf-8"))
    ev = []
    for rel in split["evaluation"]:
        p = os.path.join(a.data, rel)
        img = imio.imread(p, cv2.IMREAD_GRAYSCALE)
        mp = p[:-4] + "_mask.png"
        gt = imio.imread(mp, cv2.IMREAD_GRAYSCALE) > 127 if os.path.exists(mp) else None
        ev.append(dict(file=rel, ds=rel.split("/")[0], img=img, gt=gt))
    if a.compare:
        for it in ev:
            it["dice"] = run_one(model, ck, mid, it["img"], 0.0, it["gt"])[1]
        cal = [imio.imread(os.path.join(a.data, rel), cv2.IMREAD_GRAYSCALE) for rel in split["calibration"]]
        res = compare(model, ck, mid, [it for it in ev if it["gt"] is not None], cal)
        json.dump(res, open(os.path.join(ROOT, "results", "ood_compare.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    res, ms_all = {}, []
    for it in ev:
        o, d, ms = run_one(model, ck, mid, it["img"], 0.0, it["gt"])
        it.update(level=o["level"], score=o["score"], dice=d); ms_all.append(ms)
    same = [it for it in ev if it["ds"] in ("busbra", "breast")]
    stu = [it for it in ev if it["ds"] == "stu"]
    res["heldout"] = dict(rates([it["level"] for it in ev]), same_source=rates([it["level"] for it in same]),
                          stu=rates([it["level"] for it in stu]))
    fl = [it["dice"] for it in ev if it["level"] in ("out", "borderline") and it["dice"] is not None]
    nf = [it["dice"] for it in ev if it["level"] == "in" and it["dice"] is not None]
    res["dice_flagged"] = dict(n=len(fl), mean=round(float(np.mean(fl)), 4) if fl else None)
    res["dice_unflagged"] = dict(n=len(nf), mean=round(float(np.mean(nf)), 4) if nf else None)

    # ảnh không phải siêu âm: đi đủ đường như trên web (tỉ lệ màu + đặc trưng)
    rng = np.random.default_rng(0)
    non = [(n, b) for n, b in natural_images()]
    non += [(f"noise_uniform_{i}", (rng.random((300, 400)) * 255).astype(np.uint8)) for i in range(5)]
    non += [(f"noise_gauss_{i}", np.clip(rng.normal(128, 40, (300, 400)), 0, 255).astype(np.uint8)) for i in range(5)]
    non += [(f"flat_{v}", np.full((300, 400), v, np.uint8)) for v in (0, 60, 128, 200, 255)]
    lv, by = [], {}
    for name, bgr in non:
        cf = ood.color_fraction(bgr)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY) if bgr.ndim == 3 else bgr
        o, _, _ = run_one(model, ck, mid, gray, cf)
        lv.append(o["level"]); by[o["reason"] or "in"] = by.get(o["reason"] or "in", 0) + 1
    res["non_ultrasound"] = dict(rates(lv), by_reason=by, natural_images=sum(1 for n, _ in non if not n.startswith(("noise", "flat"))))

    syn = [D.make_sample(70000 + i, domain=dm)[0] for dm in ("A", "B") for i in range(20)]
    res["synthetic_ultrasound"] = rates([run_one(model, ck, mid, s)[0]["level"] for s in syn])

    cor = {}
    for k in ["invert", "rot90", "flipud", "blur", "dark"]:
        L, Ds = [], []
        for it in ev:
            if it["gt"] is None:
                continue
            im, g = corrupt(it["img"], it["gt"], k)
            o, d, _ = run_one(model, ck, mid, im, 0.0, g)
            L.append(o["level"]); Ds.append(d)
        cor[k] = dict(rates(L), dice=round(float(np.mean(Ds)), 4))
    res["corrupted"] = cor
    res["overhead_ms"] = dict(median=round(float(np.median(ms_all)), 3), p95=round(float(np.quantile(ms_all, 0.95)), 3))
    ref = ood.load_reference(mid)
    res["reference"] = dict(model=mid, n=ref["n"], dim=ref["dim"], shrinkage=round(ref["shrinkage"], 4),
                            t95=round(ref["t95"], 3), t99=round(ref["t99"], 3), source=ref["source"])
    sc = dict(SC_01=dict(target="≤ 5% ảnh thật chưa dùng hiệu chỉnh bị gắn out", value=res["heldout"]["out_rate"],
                         passed=res["heldout"]["out_rate"] <= 0.05),
              SC_02=dict(target="≥ 95% ảnh không phải siêu âm bị gắn out", value=res["non_ultrasound"]["out_rate"],
                         passed=res["non_ultrasound"]["out_rate"] >= 0.95),
              SC_03=dict(target="≤ 5 ms thêm mỗi ảnh", value=res["overhead_ms"]["p95"], passed=res["overhead_ms"]["p95"] <= 5),
              SC_04=dict(target="Dice ảnh bị gắn cờ < ảnh không bị gắn cờ",
                         value=[res["dice_flagged"]["mean"], res["dice_unflagged"]["mean"]],
                         passed=bool(fl and nf and np.mean(fl) < np.mean(nf))))
    res["success_criteria"] = sc
    json.dump(res, open(os.path.join(ROOT, "results", "ood_results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sc.items():
        print(f"{k}: {'ĐẠT' if v['passed'] else 'CHƯA ĐẠT'} – {v['target']}: {v['value']}")
    print(json.dumps({k: res[k] for k in ("heldout", "non_ultrasound", "synthetic_ultrasound", "corrupted", "dice_flagged", "dice_unflagged")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
