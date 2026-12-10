#!/usr/bin/env python3
"""把白底素材去背成 PNG（抠图树、石头、人物剪影组图切分）。确定性，无 AI。

用法:
  python prep_assets.py cutout  IN.jpg OUT.png [--thresh 232]
  python prep_assets.py people  SHEET.jpg OUT_DIR [--thresh 200] [--prefix person]
"""
import argparse, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi


def white_bg_mask(rgb, thresh):
    a = np.asarray(rgb.convert("RGB")).astype(np.int16)
    fg = a.min(axis=2) < thresh                      # 任一通道明显低于白
    # 只去掉与画框边缘连通的白色背景，保留物体内部的亮部
    bg = ~fg
    lab, _ = ndi.label(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    border.discard(0)
    bgc = np.isin(lab, list(border))
    m = ~bgc
    m = ndi.binary_opening(m, iterations=1)
    lab2, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab2, range(1, n + 1))
        keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s >= 40])
        m = keep
    return m


def to_rgba(img, m, feather=1.0):
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather))
    out = img.convert("RGB").copy(); out.putalpha(alpha)
    bbox = alpha.getbbox()
    return out.crop(bbox) if bbox else out


def cmd_cutout(a):
    img = Image.open(a.inp)
    m = white_bg_mask(img, a.thresh)
    to_rgba(img, m).save(a.out)
    print("saved", a.out)


def cmd_people(a):
    img = Image.open(a.inp).convert("RGB")
    arr = np.asarray(img).astype(np.int16)
    m = arr.min(axis=2) < a.thresh
    m = ndi.binary_closing(m, iterations=2)
    lab, n = ndi.label(m)
    objs = ndi.find_objects(lab)
    os.makedirs(a.out, exist_ok=True)
    items = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        if h < img.height * 0.15:
            continue
        items.append((sl[1].start, i + 1, sl))
    items.sort()
    for k, (_, lid, sl) in enumerate(items, 1):
        mm = (lab[sl] == lid)
        crop = img.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
        out = crop.copy()
        out.putalpha(Image.fromarray((mm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
        p = os.path.join(a.out, f"{a.prefix}-{k:02d}.png")
        out.save(p); print("saved", p, out.size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("cutout"); c.add_argument("inp"); c.add_argument("out"); c.add_argument("--thresh", type=int, default=232)
    p = sp.add_parser("people"); p.add_argument("inp"); p.add_argument("out"); p.add_argument("--thresh", type=int, default=200); p.add_argument("--prefix", default="person")
    a = ap.parse_args()
    {"cutout": cmd_cutout, "people": cmd_people}[a.cmd](a)
