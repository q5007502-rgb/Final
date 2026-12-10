#!/usr/bin/env python3
"""竖线倾角检查（SKILL.md 第 6 节 / 第 11 节第 6 项）。

把画面分成左 / 中 / 右三段，取近竖直（偏离竖直 ≤ 10°）且梯度最强的 10% 边缘，
按梯度强度加权平均它们的倾角（单位：度；正值 = 竖线顶部向右偏）。

用法:
  # 立面（正投影）：竖线应当竖直，三段平均倾角的绝对值 ≤ 0.5°
  python tilt.py --mode elevation elevation-collage.png
  # 透视 / 剖面：和白模比，三段倾角与白模的差 ≤ 0.5°（透视本来就有汇聚，不要求竖直）
  python tilt.py --mode ref --ref white.jpg base.png collage.png [--json tilt.json]

说明:
- 透视请优先检查**第一步底图**（base）。成图上的抠图树、素材块会拉偏所在那一段的数值，
  这是遮挡干扰，不是几何变化；报告时要写明哪一段被遮挡。
- 退出码：全部通过 0，有不通过 1。
"""
import argparse, json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

BANDS = [(0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.0)]
LIMIT = 0.5


def band_tilts(path, size=None):
    im = Image.open(path).convert("L")
    if size:
        im = im.resize(size)
    g = ndi.gaussian_filter(np.asarray(im, np.float32), 1.0)
    gx = ndi.sobel(g, 1); gy = ndi.sobel(g, 0)
    mag = np.hypot(gx, gy)
    dev = (np.degrees(np.arctan2(gy, gx)) + 90) % 180 - 90     # 竖直边缘的法线是水平的 → 偏差≈0
    thr = np.percentile(mag, 90)
    W = g.shape[1]; out = []
    for a, b in BANDS:
        x0, x1 = int(a * W), int(b * W)
        m = (np.abs(dev[:, x0:x1]) <= 10) & (mag[:, x0:x1] > thr)
        if not m.any():
            out.append(None); continue
        w = mag[:, x0:x1][m]; d = dev[:, x0:x1][m]
        out.append(round(float((w * d).sum() / w.sum()), 2))
    return out


def main():
    ap = argparse.ArgumentParser(description="竖线倾角检查")
    ap.add_argument("images", nargs="+")
    ap.add_argument("--mode", choices=["elevation", "ref"], required=True)
    ap.add_argument("--ref", help="白模（--mode ref 必需）")
    ap.add_argument("--limit", type=float, default=LIMIT)
    ap.add_argument("--json")
    a = ap.parse_args()
    res = {}; ok_all = True
    ref = None
    if a.mode == "ref":
        if not a.ref:
            sys.exit("[STOP] --mode ref 需要 --ref 白模")
        ref = band_tilts(a.ref); res["reference"] = ref
    for p in a.images:
        t = band_tilts(p, Image.open(a.ref).size if ref else None)
        if a.mode == "elevation":
            diff = t; ok = all(v is not None and abs(v) <= a.limit for v in t)
        else:
            diff = [None if (x is None or y is None) else round(x - y, 2) for x, y in zip(t, ref)]
            ok = all(v is not None and abs(v) <= a.limit for v in diff)
        res[p] = dict(tilt_left_mid_right=t, value_checked=diff, limit=a.limit, **{"pass": bool(ok)})
        ok_all &= ok
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
