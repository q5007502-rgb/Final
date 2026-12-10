#!/usr/bin/env python3
"""第一步后处理与验收工具（确定性，无 AI）。

子命令:
  register  WHITE AI OUT      把 AI 底图缩放到白模尺寸，测全局偏移并做平移对齐，打印偏移
  pasteback WHITE AI OUT [--mask M] [--strength 0.55]
                              把白模的建筑线条（边缘）用正片叠底贴回 AI 底图
  check     WHITE OUT_IMG [--mask M] [--overlay P] [--compare P]
                              验收：分块偏移（px）、边缘重合率、出对比图和边缘叠图
  separate  IMG [--mask M | --white W]
                              验收：建筑和背景是否分得开（亮度差、外轮廓对比），打印数值与 Pass/Fail
  vegetation IMG --season summer|autumn|winter [--report R.json] [--base BASE.png]
                              验收：植物颜色是否符合季节（植物区平均色相、残留绿色占比），打印数值与 Pass/Fail
  envcheck  WHITE NOENV ENV [--mask M] [--protect rects] [--ground-y Y] [--base-noenv B --env-base E] [--report R]
                              验收：环境层（天空 / 地面 / 墙面质感）有没有伤到线条、人物，是否过艳过重，分得开是否不变差
  enhance   IN OUT [--mask M | --white W] [--outline 0.55] [--shadow 0.30]
                              脚本加强：外轮廓线 + 落影，只改掩膜边界和背景像素，不动建筑内部
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageOps
from scipy import ndimage as ndi


def gray(img):
    return np.asarray(img.convert("L")).astype(np.float32)


def edges(g):
    sx = ndi.sobel(g, 1); sy = ndi.sobel(g, 0)
    return np.hypot(sx, sy)


def phase_shift(a, b):
    """返回 b 相对 a 的 (dy, dx) 位移。"""
    A = np.fft.fft2(a - a.mean()); B = np.fft.fft2(b - b.mean())
    R = A * np.conj(B); R /= np.abs(R) + 1e-6
    r = np.fft.ifft2(R).real
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > a.shape[0] // 2: dy -= a.shape[0]
    if dx > a.shape[1] // 2: dx -= a.shape[1]
    return -int(dy), -int(dx), float(r.max())


def auto_mask(white, thresh=238, grow=6):
    """从白模估算建筑/场地掩膜：非白像素 + 闭运算 + 填洞 + 去小块。"""
    g = gray(white)
    m = g < thresh
    m = ndi.binary_closing(m, iterations=4)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > m.size * 0.002])
    return ndi.binary_dilation(m, iterations=grow)


def load_mask(path, white):
    if path:
        return np.asarray(Image.open(path).convert("L").resize(white.size)) > 127
    return auto_mask(white)


def cmd_register(a):
    W = Image.open(a.white).convert("RGB"); A = Image.open(a.ai).convert("RGB")
    native = A.size
    A = A.resize(W.size, Image.LANCZOS)
    dy, dx, _ = phase_shift(edges(gray(W)), edges(gray(A)))
    if abs(dx) > 0 or abs(dy) > 0:
        A = Image.fromarray(np.asarray(A)).transform(W.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=(255, 255, 255))
    # 第二轮：用分块偏移拟合仿射（只做缩放/错切/平移这类整体变形，不做局部扭曲）
    m = auto_mask(W)
    offs = tile_offsets(W, A, m)
    aff = None
    if len(offs) >= 12:
        X = np.array([[x + 80, y + 80, 1] for x, y, *_ in offs], np.float64)
        DX = np.array([o[2] for o in offs], np.float64); DY = np.array([o[3] for o in offs], np.float64)
        keep = np.hypot(DX, DY) < 20
        cx, *_ = np.linalg.lstsq(X[keep], DX[keep], rcond=None)
        cy, *_ = np.linalg.lstsq(X[keep], DY[keep], rcond=None)
        # 输出像素 (x,y) 取 AI 图中 (x+dx(x,y), y+dy(x,y))
        aff = (1 + cx[0], cx[1], cx[2], cy[0], 1 + cy[1], cy[2])
        A = A.transform(W.size, Image.AFFINE, aff, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    A.save(a.out)
    print(json.dumps({"native": native, "resized_to": W.size, "global_shift_px": [dx, dy],
                      "affine": [round(v, 4) for v in aff] if aff else None}))


def cmd_pasteback(a):
    W = Image.open(a.white).convert("RGB"); A = Image.open(a.ai).convert("RGB").resize(W.size, Image.LANCZOS)
    m = load_mask(a.mask, W)
    e = edges(gray(W)); e = np.clip(e / np.percentile(e[m], 98), 0, 1)
    line = (e > 0.25) * e                     # 只取明显线条
    line = ndi.gaussian_filter(line, 0.6)
    k = (1 - a.strength * line * m)[..., None]
    arr = np.asarray(A).astype(np.float32) * k
    if a.keep_dark:      # 剖面：把剖切黑区（原图灰度<70 的大块连通区）原样贴回
        g = gray(W); dk = g < 70
        lab, nn = ndi.label(dk)
        if nn:
            sz = ndi.sum(dk, lab, range(1, nn + 1))
            dk = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v > 300])
        arr = np.where(dk[..., None], np.asarray(W).astype(np.float32), arr)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(a.out)
    print("saved", a.out)


def parse_rects(spec):
    out = []
    for part in (spec or "").split(";"):
        part = part.strip()
        if part:
            x, y, w, h = [int(float(v)) for v in part.split(",")]
            out.append((x, y, w, h))
    return out


def tile_offsets(W, O, m, tile=160):
    gw, go = edges(gray(W)), edges(gray(O))
    H, Wd = gw.shape; res = []
    for y in range(0, H - tile + 1, tile // 2):
        for x in range(0, Wd - tile + 1, tile // 2):
            if m[y:y + tile, x:x + tile].mean() < 0.6: continue
            a = gw[y:y + tile, x:x + tile]; b = go[y:y + tile, x:x + tile]
            if a.std() < 8 or b.std() < 8: continue
            dy, dx, peak = phase_shift(a, b)
            res.append((x, y, dx, dy, peak))
    return res


def label_font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()


def cmd_check(a):
    W = Image.open(a.white).convert("RGB"); O = Image.open(a.out_img).convert("RGB").resize(W.size)
    m = load_mask(a.mask, W)
    offs = tile_offsets(W, O, m)
    allm = [np.hypot(dx, dy) for _, _, dx, dy, _ in offs]
    outl = [(x, y, dx, dy) for (x, y, dx, dy, _), mg in zip(offs, allm) if mg > a.outlier]
    offs = [t for t, mg in zip(offs, allm) if mg <= a.outlier]   # >outlier 多为遮挡或重复纹理误配，单列，需人工看图确认
    mags = np.array([np.hypot(dx, dy) for _, _, dx, dy, _ in offs]) if offs else np.array([0.0])
    ew = edges(gray(W)); ew = ew > np.percentile(ew[m], 85)
    eo = edges(gray(O)); eo = eo > np.percentile(eo[m], 85)
    ew &= m; eo &= m
    dil = ndi.binary_dilation(eo, iterations=3)
    recall = float((ew & dil).sum() / max(ew.sum(), 1))
    rep = {"tiles": len(offs), "median_offset_px": float(np.median(mags)), "p90_offset_px": float(np.percentile(mags, 90)),
           "max_offset_px": float(mags.max()), "edge_recall_3px": round(recall, 3),
           "outlier_tiles_check_by_eye": outl, "tiles_over_4px": int((mags > 4).sum()),
           "worst_tiles": sorted([(x, y, dx, dy) for x, y, dx, dy, _ in offs], key=lambda t: -np.hypot(t[2], t[3]))[:5]}
    if a.overlay:
        ov = np.full(W.size[::-1] + (3,), 255, np.uint8)
        ov[ew] = (220, 40, 40); ov[eo & ~ew] = (40, 90, 220); ov[ew & eo] = (30, 30, 30)
        Image.fromarray(ov).save(a.overlay)
    if a.compare:
        f = label_font(26); w, h = W.size
        c = Image.new("RGB", (w * 2 + 30, h + 60), "white"); c.paste(W, (0, 60)); c.paste(O, (w + 30, 60))
        d = ImageDraw.Draw(c); d.text((10, 15), "WHITE MODEL (input)", fill=(60, 60, 60), font=f); d.text((w + 40, 15), "OUTPUT", fill=(60, 60, 60), font=f)
        c.convert("RGB").save(a.compare, quality=90)
    print(json.dumps(rep))



def mask_from(a, img):
    if getattr(a, "mask", None):
        return np.asarray(Image.open(a.mask).convert("L").resize(img.size)) > 127
    w = Image.open(a.white).convert("RGB").resize(img.size) if getattr(a, "white", None) else img
    return auto_mask(w, grow=0)


def separation_metrics(img, m, band=(3, 10), mdiff=20.0):
    """建筑和背景是否分得开：沿建筑外轮廓，比较轮廓内侧窄带与外侧窄带的平均亮度。
    m 是自动掩膜（已外扩 6 px），先腐蚀 6 px 还原近似真实轮廓。"""
    g = gray(img)
    m0 = ndi.binary_erosion(m, iterations=6)
    bnd = m0 & ~ndi.binary_erosion(m0, iterations=1)
    inband = m0 & ~ndi.binary_erosion(m0, iterations=band[1]) & ndi.binary_erosion(m0, iterations=band[0])
    outband = ~m0 & ~ndi.binary_dilation(~~m0, iterations=0) | False
    dil_hi = ndi.binary_dilation(m0, iterations=band[1]); dil_lo = ndi.binary_dilation(m0, iterations=band[0])
    outband = dil_hi & ~dil_lo
    def blur_mean(band_mask, sz=15):
        num = ndi.uniform_filter(np.where(band_mask, g, 0).astype(np.float32), sz)
        den = ndi.uniform_filter(band_mask.astype(np.float32), sz)
        return num / np.maximum(den, 1e-3), den
    mi, di = blur_mean(inband); mo, do = blur_mean(outband)
    ok = bnd & (di > 0.05) & (do > 0.05)
    diff = (mo - mi)[ok]
    ab = np.abs(diff)
    inner = ndi.binary_erosion(m, iterations=18); v = g[inner]; face = v[v > 120]    # 去掉深色线条，只看墙面亮度
    face_med = float(np.median(face)) if face.size else 255.0
    return dict(face_median=round(face_med, 1), boundary_px=int(ok.sum()), median_diff=round(float(np.median(diff)), 1),
                frac_separated=round(float((ab >= mdiff).mean()), 3),
                lum_building_edge=round(float(mi[ok].mean()), 1), lum_background_edge=round(float(mo[ok].mean()), 1))


SEP_FRAC, FACE_MAX = 0.65, 235.0     # 阈值：外轮廓内外亮度差 ≥20 灰阶的比例 ≥0.65，且墙面亮度中位数 ≤235（比纯白背景暗）


def cmd_separate(a):
    img = Image.open(a.img).convert("RGB"); m = mask_from(a, img)
    r = separation_metrics(img, m)
    r["pass"] = bool(r["frac_separated"] >= SEP_FRAC and r["face_median"] <= FACE_MAX)
    r["rule"] = f"frac_separated(|轮廓内外亮度差|>=20) >= {SEP_FRAC} and face_median <= {FACE_MAX}"
    print(json.dumps(r))


def cmd_enhance(a):
    img = Image.open(a.inp).convert("RGB"); m = ndi.binary_erosion(mask_from(a, img), iterations=6)   # 自动掩膜外扩了 6 px，先还原
    m = ndi.gaussian_filter(m.astype(np.float32), 3) > 0.5   # 平滑掩膜，避免外轮廓锯齿
    arr = np.asarray(img).astype(np.float32)
    # 落影：掩膜向右下偏移后模糊，只作用在掩膜外的背景上
    sh = ndi.shift(m.astype(np.float32), (a.dy, a.dx), order=1)
    sh = ndi.gaussian_filter(sh, a.blur) * (~m)
    arr *= (1 - a.shadow * sh)[..., None]
    # 外轮廓：掩膜边界处压暗一条细线
    bnd = m & ~ndi.binary_erosion(m, iterations=2)
    line = ndi.gaussian_filter(bnd.astype(np.float32), 0.8)
    line = np.clip(line * 1.6, 0, 1)
    arr = arr * (1 - a.outline * line[..., None])
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(a.out); print("saved", a.out)


# ---------------------------------------------------------------- 植物颜色与季节一致性（SKILL.md 第 11 节第 10 项）
VEG_RULE = {   # 植物区平均色相范围（度）、植物区「仍是绿色」像素占比上限
    "summer": dict(hue=(60, 150), green_max=None),
    "autumn": dict(hue=(5, 62), green_max=0.05),
    "winter": dict(hue=(30, 110), green_max=0.35, sat_max=0.25),
}


def _hsv_deg(img):
    h = np.asarray(img.convert("RGB").convert("HSV")).astype(np.float32)
    return h[..., 0] * 360.0 / 255.0, h[..., 1] / 255.0, h[..., 2] / 255.0


def _circ_mean(h):
    r = np.radians(h)
    return float(np.degrees(np.arctan2(np.sin(r).mean(), np.cos(r).mean())) % 360)


def cmd_vegetation(a):
    """植物颜色是否符合季节。
    1) 全图残留绿色：有彩色的像素里，色相 60–170° 的占比（秋季应接近 0）。
    2) 植物区平均色相：拼贴植物块（report 里 kind=foliage）和抠图树（tree_boxes + 树素材 alpha）里有彩色的像素。
    3) --base：第一步底图里残留绿色占比（底图植物 / 草 / 种植池也要换季）。"""
    import glob
    rule = VEG_RULE[a.season]
    img = Image.open(a.img).convert("RGB"); W, H = img.size
    hh, ss, vv = _hsv_deg(img)
    chrom = (ss > 0.10) & (vv > 0.2) & (vv < 0.97)
    green = chrom & (hh >= 60) & (hh <= 170)
    out = {"season": a.season, "image_chromatic_px": int(chrom.sum()),
           "image_green_frac": round(float(green.sum() / max(chrom.sum(), 1)), 4)}
    veg = np.zeros((H, W), bool)
    if a.report:
        rep = json.load(open(a.report))
        for b in rep.get("block_list", []):
            if b["kind"] == "foliage":
                x, y, w, h = b["rect"]; veg[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True
        trees = sorted(f for f in glob.glob(os.path.join(a.assets, "tree", "*.png"))
                       if "-source" not in f and "-raw" not in f)
        for k, (x, y, w, h) in enumerate(rep.get("tree_boxes", [])):
            if not trees:
                break
            al = np.asarray(Image.open(trees[k % len(trees)]).convert("RGBA").resize((w, h)).split()[-1]) > 200
            x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
            if x1 > x0 and y1 > y0:
                veg[y0:y1, x0:x1] |= al[y0 - y:y1 - y, x0 - x:x1 - x]
    vm = veg & (ss > 0.06) & (vv > 0.2) & (vv < 0.97) & (hh <= 170)    # 排除蓝色水 / 天空
    out["veg_region_px"] = int(vm.sum())
    ok = True
    if vm.sum() > 200:
        mh = _circ_mean(hh[vm]); gf = float(((hh[vm] >= 60) & (hh[vm] <= 170)).mean()); ms = float(ss[vm].mean())
        out.update(veg_mean_hue_deg=round(mh, 1), veg_mean_sat=round(ms, 3), veg_green_frac=round(gf, 3))
        ok &= rule["hue"][0] <= mh <= rule["hue"][1]
        if rule.get("green_max") is not None:
            ok &= gf <= rule["green_max"]
        if rule.get("sat_max") is not None:
            ok &= ms <= rule["sat_max"]
    else:
        out["veg_note"] = "没有可测的拼贴植物区（没给 --report，或植物块 / 树不存在）"
    if a.season == "autumn":
        ok &= out["image_green_frac"] <= 0.05
    if a.base:
        b = Image.open(a.base).convert("RGB"); bh, bs, bv = _hsv_deg(b)
        bc = (bs > 0.10) & (bv > 0.2) & (bv < 0.97); bg = bc & (bh >= 60) & (bh <= 170)
        out["base_green_px"] = int(bg.sum()); out["base_green_frac"] = round(float(bg.sum() / max(bc.sum(), 1)), 5)
        if a.season == "autumn":
            ok &= out["base_green_frac"] <= 0.01
    out["rule"] = (f"season={a.season}: 植物区平均色相 {rule['hue'][0]}–{rule['hue'][1]}°"
                   + (f"，植物区绿色占比 ≤ {rule['green_max']}" if rule.get("green_max") is not None else "")
                   + ("，全图绿色占比 ≤ 0.05，底图绿色占比 ≤ 0.01" if a.season == "autumn" else ""))
    out["pass"] = bool(ok)
    print(json.dumps(out, ensure_ascii=False))


def _edge_recall(W, O, m):
    ew = edges(gray(W)); ew = ew > np.percentile(ew[m], 85)
    eo = edges(gray(O)); eo = eo > np.percentile(eo[m], 85)
    ew &= m; eo &= m
    dil = ndi.binary_dilation(eo, iterations=3)
    return float((ew & dil).sum() / max(ew.sum(), 1))


def cmd_envcheck(a):
    """环境层验收（SKILL.md 第 11 节第 11–15 项）：同一组输入，带环境层的成图 vs 关掉环境层的成图（--no-env）。
    1) 线条重合率不能比无环境层低 0.02 以上；2) 受保护矩形（AI 人物、车）一像素不改；
    3) 天空：饱和度 p95 ≤ 0.15、不透明度 ≤ 0.45、立面 / 剖面只在地坪线以上；4) 环境层只压暗不提亮，压暗 p99 ≤ 0.14、最大 ≤ 0.22；
    5) 深色线条 / 剖切黑区不变；6) 分得开（第一步底图 + 环境层，不含拼贴块）不比无环境层差。"""
    W = Image.open(a.white).convert("RGB")
    N = Image.open(a.noenv).convert("RGB").resize(W.size); E = Image.open(a.env).convert("RGB").resize(W.size)
    m = load_mask(a.mask, W)
    res = {}
    # 1 线条重合
    r0, r1 = _edge_recall(W, N, m), _edge_recall(W, E, m)
    res["edge_recall_noenv"] = round(r0, 3); res["edge_recall_env"] = round(r1, 3); res["edge_recall_delta"] = round(r1 - r0, 3)
    res["edge_ok"] = bool(r1 - r0 >= -0.02)
    n = np.asarray(N).astype(np.float32); e = np.asarray(E).astype(np.float32)
    gn = n @ np.array([0.299, 0.587, 0.114], np.float32); ge = e @ np.array([0.299, 0.587, 0.114], np.float32)
    Hh, Ww = gn.shape
    # 2 受保护矩形
    rects = parse_rects(a.protect)
    if rects:
        d = [float(np.abs(e[y:y + h, x:x + w] - n[y:y + h, x:x + w]).mean()) for x, y, w, h in rects]
        res["protect_rect_mean_abs_diff"] = [round(v, 3) for v in d]; res["protect_ok"] = bool(max(d) <= 0.5)
    else:
        res["protect_ok"] = None; res["protect_note"] = "没给 --protect（人物是剪影后贴，或没有 AI 人物）"
    # 3 天空
    yy = np.mgrid[0:Hh, 0:Ww][0]
    if a.base_noenv and a.env_base:        # 天空只在第一步底图 + 环境层上测，避免半透明素材块盖在上面干扰饱和度
        sn = np.asarray(Image.open(a.base_noenv).convert("RGB").resize(W.size)).astype(np.float32)
        se = np.asarray(Image.open(a.env_base).convert("RGB").resize(W.size)).astype(np.float32)
    else:
        sn, se = n, e
    chg = np.abs(e - n).max(-1) > 2
    sky = (np.abs(se - sn).max(-1) > 2) & ~m
    if a.ground_y:
        sky &= yy < a.ground_y
    if sky.sum() > 200:
        mx = se[sky].max(-1); mn = se[sky].min(-1); sat = (mx - mn) / np.maximum(mx, 1)
        res["sky_px"] = int(sky.sum()); res["sky_sat_p95"] = round(float(np.percentile(sat, 95)), 3); res["sky_sat_ok"] = bool(np.percentile(sat, 95) <= 0.15)
        # 不透明度估计：白底上正片叠底，1 - 亮度/255 ≈ 遮盖度，取 p99
        res["sky_cover_p99"] = round(float(np.percentile(1 - (se[sky] @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0, 99)), 3)
    else:
        res["sky_px"] = int(sky.sum()); res["sky_sat_ok"] = None
    if a.ground_y:
        below = chg & ~m & (yy >= a.ground_y)
        res["env_changes_below_ground_outside_mask_px"] = int(below.sum())   # 立面的地面质感会在这里，剖面应为 0
    # 4 只压暗不提亮
    sel = chg & (gn > 40)
    ratio = np.where(sel, 1 - ge / np.maximum(gn, 1), 0)
    res["brighten_max_gray"] = round(float((ge - gn).max()), 2)
    res["darken_p99"] = round(float(np.percentile(ratio[sel], 99)), 4) if sel.any() else 0.0
    res["darken_max"] = round(float(ratio.max()), 4)
    res["darken_ok"] = bool(res["darken_p99"] <= 0.14 and res["darken_max"] <= 0.22 and res["brighten_max_gray"] <= 2.0)
    # 5 深色线条 / 剖切黑区
    dark = (gn < 70)
    res["dark_px"] = int(dark.sum()); res["dark_mean_abs_diff"] = round(float(np.abs(e - n)[dark].mean()), 3) if dark.any() else 0.0
    res["dark_ok"] = bool(res["dark_mean_abs_diff"] <= 1.5)
    # 6 分得开
    if a.base_noenv and a.env_base:
        b0 = Image.open(a.base_noenv).convert("RGB"); b1 = Image.open(a.env_base).convert("RGB")
        s0 = separation_metrics(b0, m); s1 = separation_metrics(b1, m)
        res["separate_noenv"] = [s0["frac_separated"], s0["face_median"]]; res["separate_env"] = [s1["frac_separated"], s1["face_median"]]
        res["separate_ok"] = bool(s1["frac_separated"] >= s0["frac_separated"] - 0.02 and s1["face_median"] <= s0["face_median"] + 1.0)
        res["separate_pass_threshold_env"] = bool(s1["frac_separated"] >= SEP_FRAC and s1["face_median"] <= FACE_MAX)
    if a.report:
        env = json.load(open(a.report)).get("env") or {}
        sk = env.get("sky") or {}
        if sk:
            res["report_sky_alpha_max"] = sk.get("alpha_max"); res["report_sky_alpha_ok"] = bool(sk.get("alpha_max", 0) <= 0.45)
    oks = [v for k, v in res.items() if k.endswith("_ok") and v is not None]
    res["pass"] = bool(all(oks))
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("register"); r.add_argument("white"); r.add_argument("ai"); r.add_argument("out")
    p = sp.add_parser("pasteback"); p.add_argument("white"); p.add_argument("ai"); p.add_argument("out"); p.add_argument("--mask"); p.add_argument("--strength", type=float, default=0.55); p.add_argument("--keep-dark", action="store_true")
    c = sp.add_parser("check"); c.add_argument("white"); c.add_argument("out_img"); c.add_argument("--mask"); c.add_argument("--overlay"); c.add_argument("--compare"); c.add_argument("--outlier", type=float, default=20)
    q = sp.add_parser("separate"); q.add_argument("img"); q.add_argument("--mask"); q.add_argument("--white")
    e = sp.add_parser("enhance"); e.add_argument("inp"); e.add_argument("out"); e.add_argument("--mask"); e.add_argument("--white")
    e.add_argument("--outline", type=float, default=0.55); e.add_argument("--shadow", type=float, default=0.30)
    e.add_argument("--dx", type=float, default=14); e.add_argument("--dy", type=float, default=10); e.add_argument("--blur", type=float, default=10)
    v = sp.add_parser("vegetation"); v.add_argument("img"); v.add_argument("--season", choices=["summer", "autumn", "winter"], required=True)
    v.add_argument("--report"); v.add_argument("--base"); v.add_argument("--assets", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
    ec = sp.add_parser("envcheck"); ec.add_argument("white"); ec.add_argument("noenv"); ec.add_argument("env"); ec.add_argument("--mask")
    ec.add_argument("--protect", default=""); ec.add_argument("--ground-y", type=float); ec.add_argument("--base-noenv"); ec.add_argument("--env-base"); ec.add_argument("--report")
    a = ap.parse_args()
    {"register": cmd_register, "pasteback": cmd_pasteback, "check": cmd_check, "separate": cmd_separate, "enhance": cmd_enhance, "vegetation": cmd_vegetation, "envcheck": cmd_envcheck}[a.cmd](a)
