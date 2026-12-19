"""Đánh giá lại mô hình web M4-MIX trên các tập kiểm tra ảnh thật có trong gói phần mềm.

Mục đích: các con số của mô hình web (NFR-06, SC-01 của specs/001-sonoseg-core) phải sinh ra từ một tệp
results/*.json do một lệnh tạo ra (nguyên tắc III và VII của hiến chương), thay vì chép tay vào README.

Chạy:  python evaluate_web_model.py [--data data] [--model M4-MIX]
Ghi:   results/web_model_eval.json

Cách tính giống mix_experiments.evaluate_model: ảnh đệm viền về cỡ đầu vào của mô hình, có lật ngang (TTA),
ngưỡng 0,5, giữ vùng liên thông lớn nhất, Dice trung bình trên ảnh có khối u. BUSI không có trong gói (giấy phép
chưa rõ) nên "gộp" ở đây là BUS-BRA + BrEaST.
"""
import argparse
import csv
import json
import os

import cv2
import numpy as np
import torch

import busi_experiments as BE
import data as D
import imio
import trainer
from real_experiments import predict

ROOT = os.path.dirname(os.path.abspath(__file__))


def load_sets(data_dir, size):
    rows = list(csv.DictReader(open(os.path.join(data_dir, "sources.csv"), encoding="utf-8-sig")))
    sets = {}
    for r in rows:
        ds = r["dataset"]
        rel = f"stu/{r['file']}" if ds == "stu" else f"{ds}/{r['class']}/{r['file']}"
        p = os.path.join(data_dir, rel)
        img = imio.imread(p, cv2.IMREAD_GRAYSCALE)
        m = imio.imread(p[:-4] + "_mask.png", cv2.IMREAD_GRAYSCALE)
        if img is None or m is None:
            continue
        m = cv2.resize(m, img.shape[::-1], interpolation=cv2.INTER_NEAREST) > 127
        if ds == "stu":            # giống real_experiments.load_stu
            x = (D.preprocess(img, size) * 255).astype(np.uint8)
            y = cv2.resize(m.astype(np.uint8), (size, size), interpolation=cv2.INTER_NEAREST)
        else:                      # giống mix_experiments._lb
            x = D._letterbox(img, size, cv2.INTER_AREA)
            y = D._letterbox(m.astype(np.uint8), size, cv2.INTER_NEAREST)
        s = sets.setdefault(ds, dict(X=[], Y=[], K=[]))
        s["X"].append(x); s["Y"].append(y); s["K"].append(r["class"])
    return {k: dict(X=np.stack(v["X"]), Y=np.stack(v["Y"]), K=v["K"]) for k, v in sets.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data"))
    ap.add_argument("--model", default="M4-MIX")
    a = ap.parse_args()
    torch.manual_seed(0); torch.set_num_threads(2)
    model, ck = trainer.load_model(a.model)
    sets = load_sets(a.data, ck["size"])
    out, allp = {}, []
    with torch.no_grad():
        for ds in ("busbra", "breast", "stu"):
            if ds not in sets:
                continue
            s = sets[ds]
            p = BE.metrics_per(predict(model, s["X"], tta=ck.get("tta", True)) > 0.5, s["Y"])
            out[ds] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in BE.summarize(p, s["K"]).items()}
            if ds != "stu":
                allp += p
    out["busbra+breast"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in BE.summarize(allp).items()}
    res = dict(model=a.model, size=ck["size"], tta=bool(ck.get("tta", True)), note="BUSI không có trong gói; gộp = BUS-BRA + BrEaST",
               test=out)
    json.dump(res, open(os.path.join(ROOT, "results", "web_model_eval.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(f"{k:14s} n={v['n']:4d}  Dice={v['dice']:.3f}")


if __name__ == "__main__":
    main()
