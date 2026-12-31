"""Dữ liệu cho các khung 3D – đặc tả specs/003-giao-dien-3d.

Hai phần, đều là hàm thuần để kiểm thử độc lập với web:

1. Mô tả kiến trúc (FR-37…FR-39): chạy thử mô hình trên ảnh rỗng, ghi kích thước đầu ra và số tham số của từng
   tầng bằng móc forward, nên khối 3D luôn khớp mô hình đang tải chứ không ghi tay số kênh.
2. Bản đồ ảnh lạ (FR-41…FR-43): khoảng cách tới tâm = điểm khác lạ Mahalanobis của đặc tả 002 (đổi thang đơn
   điệu, xem `radial`); hướng = ba thành phần chính của đặc trưng đã chuẩn hóa theo tập tham chiếu, chỉ để các
   nhóm ảnh tách nhau. Lý do chọn phép chiếu: specs/003-giao-dien-3d/research.md.

Dựng dữ liệu bản đồ:
    python viz3d.py build --synthetic M1 M2 M3 M4 --real M4-MIX
Thử nghiệm chọn phép chiếu (in các số trong research.md):
    python viz3d.py research
"""
import argparse
import json
import os

import numpy as np

import ood

ROOT = os.path.dirname(os.path.abspath(__file__))
MAP_VERSION = 1
R_MAX = 2.6                 # bán kính rìa bản đồ (ngưỡng lạ nằm ở bán kính 1)
SYN_GROUPS = [("syn_a", "Tập kiểm tra mô phỏng (miền A)", 90000, "A"),
              ("syn_b", "Thiết bị khác (miền B)", 130000, "B")]
SYN_GROUP_N = 60


# ------------------------------------------------------------------ mô tả kiến trúc (FR-37…FR-39) -------------
def arch(model, size, in_ch=1):
    """Mô tả kiến trúc của một UNetFlex: danh sách tầng và cạnh nối, đọc từ một lượt chạy thử.

    Mỗi tầng: id, kind (enc|pool|bott|cbam|se|up|gate|dec|head|aux), level (0 = độ phân giải cao nhất),
    label, h, w, c (kích thước đầu ra), params (tham số riêng của tầng). Tổng params = số tham số mô hình.
    """
    import torch
    import models as M
    shapes, hooks = {}, []

    def grab(key):
        def f(_m, _i, o):
            o = o[0] if isinstance(o, tuple) else o
            shapes[key] = tuple(int(v) for v in o.shape[1:])
        return f

    D = model.depth
    mods = [(f"enc{i}", "enc", i, model.enc[i]) for i in range(D)]
    mods.append(("bott", "bott", D, model.bott))
    if isinstance(model.bott_att, M.CBAM):
        mods.append(("cbam", "cbam", D, model.bott_att))
    elif isinstance(model.bott_att, M.SE):
        mods.append(("se", "se", D, model.bott_att))
    for k in range(D):
        lv = D - 1 - k
        mods.append((f"up{lv}", "up", lv, model.up[k]))
        if isinstance(model.gates[k], M.AttentionGate):
            mods.append((f"gate{lv}", "gate", lv, model.gates[k]))
        mods.append((f"dec{lv}", "dec", lv, model.dec[k]))
    mods.append(("head", "head", 0, model.head))
    for key, _kind, _lv, mod in mods:
        hooks.append(mod.register_forward_hook(grab(key)))
    was = model.training
    model.eval()
    with torch.no_grad():
        model(torch.zeros(1, in_ch, size, size))
    for h in hooks:
        h.remove()
    model.train(was)

    names = {"enc": "Khối mã hóa {n}", "bott": "Tầng đáy", "cbam": "CBAM tầng đáy", "se": "SE tầng đáy",
             "up": "Nâng mẫu {n}", "gate": "Attention Gate {n}", "dec": "Khối giải mã {n}", "head": "Đầu ra (Conv 1×1 + Sigmoid)"}
    nodes = [dict(id="input", kind="input", level=0, label=f"Ảnh siêu âm {size}×{size}", h=size, w=size, c=in_ch, params=0)]
    for key, kind, lv, mod in mods:
        c, h, w = shapes[key]
        nodes.append(dict(id=key, kind=kind, level=lv, label=names[kind].format(n=lv + 1), h=h, w=w, c=c,
                          params=int(sum(p.numel() for p in mod.parameters()))))
    if getattr(model, "deep_sup", False):
        for j, conv in enumerate(model.aux):       # aux[j] gắn sau dec ở mức D-1-j (j < D-1)
            lv = D - 1 - j
            dec = next(n for n in nodes if n["id"] == f"dec{lv}")
            nodes.append(dict(id=f"aux{lv}", kind="aux", level=lv, label=f"Đầu ra phụ {j + 1} (chỉ khi huấn luyện)",
                              h=dec["h"], w=dec["w"], c=1, params=int(sum(p.numel() for p in conv.parameters())), train_only=True))
    edges = [["input", "enc0", "main"]]
    for i in range(D - 1):
        edges.append([f"enc{i}", f"enc{i + 1}", "pool"])
    edges.append([f"enc{D - 1}", "bott", "pool"])
    deep = "cbam" if any(n["id"] == "cbam" for n in nodes) else "se" if any(n["id"] == "se" for n in nodes) else "bott"
    if deep != "bott":
        edges.append(["bott", deep, "main"])
    prev = deep
    for lv in reversed(range(D)):
        edges.append([prev, f"up{lv}", "main"])
        if any(n["id"] == f"gate{lv}" for n in nodes):
            edges += [[f"enc{lv}", f"gate{lv}", "skip"], [prev, f"gate{lv}", "gating"], [f"gate{lv}", f"dec{lv}", "skip"]]
        else:
            edges.append([f"enc{lv}", f"dec{lv}", "skip"])
        edges.append([f"up{lv}", f"dec{lv}", "main"])
        if any(n["id"] == f"aux{lv}" for n in nodes):
            edges.append([f"dec{lv}", f"aux{lv}", "aux"])
        prev = f"dec{lv}"
    edges.append(["dec0", "head", "main"])
    total = int(sum(p.numel() for p in model.parameters()))
    return dict(size=size, depth=D, params=total, nodes=nodes, edges=edges,
                has=dict(gate=bool(model.attention_gates()), cbam=deep == "cbam", se=deep == "se",
                         deep_sup=bool(getattr(model, "deep_sup", False))))


# ------------------------------------------------------------------ bản đồ ảnh lạ (FR-41…FR-43) ---------------
def radial(score, t99, r_max=R_MAX):
    """Đổi điểm khác lạ thành bán kính: tuyến tính tới ngưỡng lạ (bán kính 1), nén logarit bên ngoài, dừng ở rìa.

    Hàm đồng biến chặt trên [0, t99·e^(r_max−1)], nên trong/ngoài mặt cầu lạ ⇔ điểm ≤ / > ngưỡng lạ."""
    s = np.maximum(np.asarray(score, np.float64), 0.0) / float(t99)
    r = np.where(s <= 1.0, s, 1.0 + np.log(np.maximum(s, 1.0)))
    return np.minimum(r, r_max)


def basis(F_ref, ref):
    """Ba hướng chính của đặc trưng tham chiếu đã chuẩn hóa từng chiều (trừ trung bình, chia độ lệch chuẩn)."""
    F = np.asarray(F_ref, np.float64)
    sd = F.std(0) + 1e-9
    Z = (F - ref["mu"]) / sd
    _u, _s, vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
    W = vt[:3].T / sd[:, None]                 # (dim, 3): chiếu trực tiếp (f − mu) @ W
    for j in range(3):                         # cố định dấu để kết quả tái lập
        if W[np.argmax(np.abs(W[:, j])), j] < 0:
            W[:, j] = -W[:, j]
    return W


def place(F, scores, ref, W):
    """Vị trí 3D: hướng = chiếu chuẩn hóa thành véc-tơ đơn vị, độ dài = radial(điểm)."""
    d = (np.atleast_2d(F) - ref["mu"]) @ W
    n = np.linalg.norm(d, axis=1, keepdims=True)
    d = np.where(n > 1e-12, d / np.maximum(n, 1e-12), np.array([[1.0, 0.0, 0.0]]))
    return d * radial(scores, ref["t99"])[:, None]


def build_map(F_ref, ref, groups=()):
    """Dữ liệu bản đồ: phép chiếu, điểm tham chiếu (điểm kiểm chéo đã lưu, cùng thứ tự với ảnh tham chiếu) và
    các nhóm ảnh đánh giá [(khóa, nhãn, F)] chấm bằng thống kê đầy đủ."""
    W = basis(F_ref, ref)
    F_ref = np.asarray(F_ref, np.float64)
    full = ood.mahalanobis(F_ref, ref["mu"], ref["precision"])
    cv = _cv_in_order(F_ref)
    out = dict(version=MAP_VERSION, dim=int(F_ref.shape[1]), W=W, t95=float(ref["t95"]), t99=float(ref["t99"]),
               ref_full=full, ref_score=cv, ref_pos=place(F_ref, cv, ref, W), groups=[])
    for key, label, F in groups:
        F = np.asarray(F, np.float64)
        sc = ood.mahalanobis(F, ref["mu"], ref["precision"])
        out["groups"].append(dict(key=key, label=label, score=sc, pos=place(F, sc, ref, W)))
    return out


def _cv_in_order(F, folds=5, seed=0):
    """Điểm kiểm chéo như ood.fit_reference nhưng giữ thứ tự ảnh (fit_reference trả điểm đã sắp xếp)."""
    n = len(F)
    idx = np.random.default_rng(seed).permutation(n)
    cv = np.zeros(n)
    for k in range(folds):
        te = idx[k::folds]
        tr = np.setdiff1d(idx, te)
        mu, P, _ = ood._fit(F[tr])
        cv[te] = ood.mahalanobis(F[te], mu, P)
    return cv


def map_path(model_id):
    p = ood.ref_path(model_id)
    return p[: -len(".ood.npz")] + ".oodmap.npz" if p else None


def save_map(path, m):
    kw = dict(version=m["version"], dim=m["dim"], W=np.float32(m["W"]), t95=m["t95"], t99=m["t99"],
              ref_full=np.float32(m["ref_full"]), ref_score=np.float32(m["ref_score"]), ref_pos=np.float32(m["ref_pos"]),
              group_keys=np.array([g["key"] for g in m["groups"]]), group_labels=np.array([g["label"] for g in m["groups"]]))
    for i, g in enumerate(m["groups"]):
        kw[f"g{i}_score"], kw[f"g{i}_pos"] = np.float32(g["score"]), np.float32(g["pos"])
    np.savez_compressed(path, **kw)


def read_map(path, ref):
    """Đọc dữ liệu bản đồ; không có, hỏng hoặc không khớp thống kê tham chiếu (ngưỡng, số chiều, điểm kiểm chéo) → None."""
    if not path or not ref or not os.path.exists(path):
        return None
    try:
        z = np.load(path, allow_pickle=False)
        m = dict(version=int(z["version"]), dim=int(z["dim"]), W=z["W"].astype(np.float64), t95=float(z["t95"]),
                 t99=float(z["t99"]), ref_full=z["ref_full"].astype(np.float64), ref_score=z["ref_score"].astype(np.float64),
                 ref_pos=z["ref_pos"].astype(np.float64), groups=[])
        for i, (k, lab) in enumerate(zip(z["group_keys"], z["group_labels"])):
            m["groups"].append(dict(key=str(k), label=str(lab), score=z[f"g{i}_score"].astype(np.float64),
                                    pos=z[f"g{i}_pos"].astype(np.float64)))
    except Exception:
        return None
    ok = (m["version"] == MAP_VERSION and m["dim"] == ref["dim"] and m["W"].shape == (ref["dim"], 3)
          and abs(m["t95"] - ref["t95"]) < 1e-3 and abs(m["t99"] - ref["t99"]) < 1e-3
          and len(m["ref_score"]) == ref["n"]
          and np.allclose(np.sort(m["ref_score"]), ref["cv_scores"], rtol=1e-4, atol=1e-3))
    return m if ok else None


_maps = {}


def load_map(model_id):
    if model_id not in _maps:
        ref = ood.load_reference(model_id)
        _maps[model_id] = read_map(map_path(model_id), ref) if ref else None
    return _maps[model_id]


def locate(model_id, feat):
    """Vị trí 3D của ảnh hiện tại (FR-41); None nếu mô hình chưa có dữ liệu bản đồ."""
    m = load_map(model_id)
    ref = ood.load_reference(model_id)
    if m is None or feat is None or ref is None or len(feat) != m["dim"]:
        return None
    sc = ood.mahalanobis(feat, ref["mu"], ref["precision"])
    p = place(np.asarray(feat, np.float64)[None], sc, ref, m["W"])[0]
    return dict(pos=[round(float(v), 4) for v in p], edge=bool(radial(sc, ref["t99"])[0] >= R_MAX - 1e-9))


def level_of(score, t95, t99):
    return "out" if score > t99 else "borderline" if score > t95 else "in"


def payload(model_id):
    """Dữ liệu bản đồ gửi cho giao diện (FR-41, FR-42)."""
    m = load_map(model_id)
    if m is None:
        return None
    rnd = lambda a: [[round(float(v), 4) for v in row] for row in a]
    return dict(model=model_id, t95=m["t95"], t99=m["t99"], r95=float(radial(m["t95"], m["t99"])), r99=1.0, r_max=R_MAX,
                note="Chỉ khoảng cách tới tâm có ý nghĩa (điểm khác lạ); hướng chỉ để các nhóm ảnh tách nhau.",
                ref=dict(label=f"Ảnh tham chiếu ({len(m['ref_score'])})", pos=rnd(m["ref_pos"]),
                         score=[round(float(s), 3) for s in m["ref_score"]]),
                groups=[dict(key=g["key"], label=f"{g['label']} ({len(g['score'])})", pos=rnd(g["pos"]),
                             score=[round(float(s), 3) for s in g["score"]],
                             out=int(sum(level_of(s, m["t95"], m["t99"]) == "out" for s in g["score"])))
                        for g in m["groups"]])


# ------------------------------------------------------------------ dựng dữ liệu (CLI) ------------------------
def _synthetic_images(seed0, domain, n):
    import data as D
    return [D.make_sample(seed0 + i, domain=domain)[0] for i in range(n)]


def build_synthetic(models):
    imgs = _synthetic_images(ood.SYN_SEED0, "A", ood.SYN_N)
    grp_imgs = [(k, lab, _synthetic_images(s0, dm, SYN_GROUP_N)) for k, lab, s0, dm in SYN_GROUPS]
    for mid in models:
        ref = ood.load_reference(mid)
        F = ood.extract(mid, imgs)
        m = build_map(F, ref, [(k, lab, ood.extract(mid, im)) for k, lab, im in grp_imgs])
        save_map(map_path(mid), m)
        _report(mid, m)


def build_real(models, data_dir=os.path.join(ROOT, "data")):
    import cv2
    import imio
    cal, ev = ood.real_split(data_dir)
    rd = lambda it: imio.imread(os.path.join(data_dir, it["file"]), cv2.IMREAD_GRAYSCALE)
    cal_imgs = [rd(it) for it in cal]
    same = [it for it in ev if it["dataset"] != "stu"]
    stu = [it for it in ev if it["dataset"] == "stu"]
    for mid in models:
        ref = ood.load_reference(mid)
        F = ood.extract(mid, cal_imgs)
        groups = [("same", "Cùng nguồn, chưa dùng hiệu chỉnh (BUS-BRA + BrEaST)", ood.extract(mid, [rd(i) for i in same])),
                  ("stu", "Bệnh viện khác (STU)", ood.extract(mid, [rd(i) for i in stu]))]
        m = build_map(F, ref, groups)
        save_map(map_path(mid), m)
        _report(mid, m)


def _report(mid, m):
    gs = ", ".join(f"{g['key']}: {sum(s > m['t99'] for s in g['score'])}/{len(g['score'])} lạ" for g in m["groups"])
    print(f"{mid}: {len(m['ref_score'])} điểm tham chiếu, p95={m['t95']:.2f} p99={m['t99']:.2f}; {gs}")


def research(data_dir=os.path.join(ROOT, "data"), out=os.path.join(ROOT, "results", "ood_map_research.json")):
    """So hai phép chiếu hướng cho M4-MIX: PCA trên đặc trưng đã làm trắng (Cholesky của ma trận chính xác) và PCA
    trên đặc trưng chuẩn hóa từng chiều. Thước đo: phương sai giữ lại ở 3 thành phần và độ tụ hướng của từng nhóm
    (độ dài véc-tơ trung bình của các hướng đơn vị: 0 = rải đều, 1 = cùng một hướng)."""
    import cv2
    import imio
    cal, ev = ood.real_split(data_dir)
    rd = lambda it: imio.imread(os.path.join(data_dir, it["file"]), cv2.IMREAD_GRAYSCALE)
    ref = ood.load_reference("M4-MIX")
    Fc = ood.extract("M4-MIX", [rd(i) for i in cal])
    Fe = ood.extract("M4-MIX", [rd(i) for i in ev])
    res = dict(model="M4-MIX", n_ref=len(cal), n_eval=len(ev),
               reproduces_reference=bool(np.allclose(np.sort(_cv_in_order(Fc)), ref["cv_scores"], rtol=1e-4, atol=1e-3)),
               projections={})
    sd = Fc.std(0) + 1e-9
    for name, B in [("lam_trang", np.linalg.cholesky(ref["precision"])), ("chuan_hoa", np.diag(1 / sd))]:
        Z = (Fc - ref["mu"]) @ B
        _u, s, vt = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
        W = B @ vt[:3].T
        unit = lambda F: (lambda d: d / np.linalg.norm(d, axis=1, keepdims=True))((F - ref["mu"]) @ W)
        conc = {"tham_chieu": round(float(np.linalg.norm(unit(Fc).mean(0))), 3)}
        for ds in ("busbra", "breast", "stu"):
            msk = np.array([i["dataset"] == ds for i in ev])
            conc[ds] = round(float(np.linalg.norm(unit(Fe[msk]).mean(0))), 3)
        res["projections"][name] = dict(var3=round(float((s[:3] ** 2).sum() / (s ** 2).sum()), 3), concentration=conc)
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return res


def main():
    ap = argparse.ArgumentParser(description="Dữ liệu cho các khung 3D (đặc tả 003)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--synthetic", nargs="*", default=[])
    b.add_argument("--real", nargs="*", default=[])
    b.add_argument("--data", default=os.path.join(ROOT, "data"))
    sub.add_parser("research")
    a = ap.parse_args()
    import torch
    torch.manual_seed(0)
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    if a.cmd == "research":
        research()
        return
    if a.synthetic:
        build_synthetic(a.synthetic)
    if a.real:
        build_real(a.real, a.data)


if __name__ == "__main__":
    main()
