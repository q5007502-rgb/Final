#!/usr/bin/env python3
"""landscape-collage 第二步：确定性拼贴（不经过 AI，不改建筑像素以外的几何）。

同一组 (底图, 掩膜, 素材库, 图种, 标题, 种子, 密度) 输入，输出逐像素相同。

示例:
  python collage.py --base base.png --white white.jpg --assets ../assets \
      --view perspective --title "A HOUSE IN THE GARDEN" --seed 7 --out out.png
"""
import argparse, glob, json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
DENSITY = {"light": 15, "medium": 22, "heavy": 30}
BLOCK_KINDS = ["foliage", "foliage", "foliage", "foliage", "stone", "water", "water", "sky", "texture", "flat", "flat"]
FLAT_COLORS = [(150, 152, 146), (196, 190, 176), (214, 208, 196), (168, 176, 160), (120, 124, 120)]
SEASON = {  # 只影响素材色调和植物颜色，不影响建筑几何
    # veg: 植物重上色方案（见 recolor_vegetation）；flat: 纯色块调色板（顺序同 FLAT_COLORS，保证随机序列不变）
    "summer": dict(sat=0.85, tint=(0, 4, 0), veg=None, flat=FLAT_COLORS),
    "autumn": dict(sat=0.95, tint=(6, 2, -4), veg="autumn",
                   flat=[(158, 150, 136), (200, 188, 168), (218, 206, 188), (190, 172, 138), (128, 118, 108)]),
    "winter": dict(sat=0.55, tint=(4, 2, -2), veg="winter", flat=FLAT_COLORS),
}
WEATHER = {
    "clear": dict(bright=1.04), "overcast": dict(bright=1.0), "after-rain": dict(bright=0.98),
}
DEFAULT_NOTES = ["SOFT BOUNDARY", "DAILY REST", "SHADE AND LIGHT", "MATERIAL / TEXTURE"]


# ---------------------------------------------------------------- utils
def font(size, weight="Light", path=None):
    cands = [path] if path else []
    cands += [os.path.join(HERE, "..", "assets", "fonts", f"Barlow-{weight}.ttf"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-ExtraLight.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for c in cands:
        if c and os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def auto_mask(white, thresh=238, grow=6):
    g = np.asarray(white.convert("L")).astype(np.float32)
    m = ndi.binary_fill_holes(ndi.binary_closing(g < thresh, iterations=4))
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > m.size * 0.002])
    return ndi.binary_dilation(m, iterations=grow)


def list_assets(root, kind, ext=("jpg", "jpeg", "png")):
    fs = []
    for e in ext:
        fs += glob.glob(os.path.join(root, kind, f"*.{e}"))
    return sorted(f for f in fs if "-source" not in os.path.basename(f) and "-raw" not in os.path.basename(f))


def grade(img, sat, bright, tint=(0, 0, 0)):
    img = ImageEnhance.Color(img).enhance(sat)
    img = ImageEnhance.Brightness(img).enhance(bright)
    if any(tint):
        a = np.asarray(img).astype(np.int16) + np.array(tint, np.int16)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def recolor_vegetation(img, scheme):
    """把图中的「植物绿」确定性地换成季节色（无随机数，同输入同输出）。
    只动色相落在绿色带（约 60–170°）且有一定饱和度的像素，灰、白、蓝、暖色像素不动；亮度不变，保留明暗。
    - autumn：暗处偏锈红（≈10°），亮处偏琥珀 / 枯黄（≈52°），原来偏黄的绿偏黄，偏蓝的绿偏锈。
    - winter：色相拉向灰橄榄（≈70°），饱和度压到约 35%，略压暗。
    scheme 为 None（summer）时原样返回。输入输出都是 RGB。"""
    if not scheme:
        return img
    rgb = img.convert("RGB")
    hsv = np.asarray(rgb.convert("HSV")).astype(np.float32)
    H = hsv[..., 0] * 360.0 / 255.0; S = hsv[..., 1] / 255.0; V = hsv[..., 2] / 255.0
    w = _smooth(H, 55, 75) * (1 - _smooth(H, 160, 182)) * _smooth(S, 0.05, 0.14)
    if scheme == "autumn":
        t = np.clip((V - 0.25) / 0.6, 0, 1)                    # 亮度 → 越亮越黄
        yellowish = 1 - np.clip((H - 60) / 60.0, 0, 1)         # 原本越黄的绿，越偏黄
        nh = 10 + 42 * np.clip(0.65 * t + 0.35 * yellowish, 0, 1)
        ns = np.clip(S * 1.05 + 0.10, 0, 0.78); nv = V * 0.99
    elif scheme == "winter":
        nh = np.full_like(H, 70.0); ns = S * 0.35; nv = V * 0.94
    else:
        raise ValueError(f"未知植物配色方案: {scheme}")
    H2 = H * (1 - w) + nh * w; S2 = S * (1 - w) + ns * w; V2 = V * (1 - w) + nv * w
    out = np.stack([H2 * 255.0 / 360.0, S2 * 255.0, V2 * 255.0], -1)
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8), "HSV").convert("RGB")


def building_core(img, mask):
    """建筑主体 = 掩膜内线条密集的区域（空地坪线条少，会被排除）。用于遮挡比例和禁压判断。"""
    g = np.asarray(img.convert("L")).astype(np.float32)
    e = np.hypot(ndi.sobel(g, 1), ndi.sobel(g, 0))
    dens = ndi.uniform_filter((e > 80).astype(np.float32), 31)
    c = ndi.binary_closing((dens > 0.08) & mask, iterations=6)
    holes = ndi.binary_fill_holes(c) & ~c                 # 只补小洞，不把整块空地坪补进来
    lab, n = ndi.label(holes)
    if n:
        sz = ndi.sum(holes, lab, range(1, n + 1))
        c |= np.isin(lab, [i + 1 for i, v in enumerate(sz) if v < c.size * 0.01])
    return ndi.binary_opening(c, iterations=4) & mask


# ---------------------------------------------------------------- step A: base treatment
def treat_base(base, mask, bg_white=0.9, veg=None):
    base = recolor_vegetation(base.convert("RGB"), veg)      # 底图里残留的绿色植物也按季节换色（只动绿色像素）
    base = grade(base, sat=0.5, bright=1.06)
    arr = np.asarray(base).astype(np.float32)
    soft = ndi.gaussian_filter(mask.astype(np.float32), 6)[..., None]
    out = arr * soft + (arr * (1 - bg_white) + 255 * bg_white) * (1 - soft)   # 掩膜外推向白底
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- step B: blocks
def block_image(rng, kind, w, h, assets, season):
    sp = SEASON[season]
    if kind == "flat":
        return Image.new("RGB", (w, h), sp["flat"][rng.randrange(len(FLAT_COLORS))])
    files = list_assets(assets, kind)
    files = [f for f in files if not f.endswith(".png")] or files   # 方块只用整幅纹理照片
    if not files:
        return Image.new("RGB", (w, h), sp["flat"][rng.randrange(len(FLAT_COLORS))])
    src = Image.open(rng.choice(files)).convert("RGB")
    s = max(w / src.width, h / src.height) * rng.uniform(1.0, 1.6)
    src = src.resize((max(w, int(src.width * s)), max(h, int(src.height * s))), Image.LANCZOS)
    x = rng.randint(0, src.width - w); y = rng.randint(0, src.height - h)
    tile = src.crop((x, y, x + w, y + h))
    if kind == "foliage":                                    # 植物照片块：绿色换成季节色
        tile = recolor_vegetation(tile, sp["veg"])
    tile = grade(tile, sat=1.2 * sp["sat"], bright=1.0, tint=sp["tint"])
    tile = ImageEnhance.Contrast(tile).enhance(1.15)
    if rng.random() < 0.3:
        tile = tile.filter(ImageFilter.GaussianBlur(rng.uniform(1.5, 4)))   # 模糊的植物照片
    return tile


def sample_rect(rng, W, H, view, core, protect, i, n, taken=None, ground_y=None):
    """按图种规则抽一个矩形 (x, y, w, h)。core=建筑核心区，protect=禁止压的区域（剖切面）。"""
    for _ in range(200):
        zone = rng.random()
        if view == "section":
            # 剖面：只放在上方天空带和左右两侧，不放在地坪线以下
            if zone < 0.6:   cx, cy = rng.uniform(0, W), rng.uniform(0, H * 0.45)
            else:            cx, cy = rng.choice([rng.uniform(0, W * 0.15), rng.uniform(W * 0.85, W)]), rng.uniform(H * 0.1, H * 0.75)
        elif view == "elevation":
            # 立面：正投影，水平/竖直矩形；放在上方天空带、左右两侧和地坪线以下的地面带
            gy = ground_y if ground_y else H * 0.85
            if zone < 0.45:   cx, cy = rng.uniform(W * 0.3, W), rng.uniform(0, H * 0.38)
            elif zone < 0.75: cx, cy = rng.choice([rng.uniform(0, W * 0.12), rng.uniform(W * 0.88, W)]), rng.uniform(H * 0.15, gy)
            else:             cx, cy = rng.uniform(0, W), rng.uniform(min(gy + 25, H - 10), H)
        else:
            if zone < 0.40:  cx, cy = rng.uniform(0, W), rng.uniform(H * 0.70, H)           # 地面/前景
            elif zone < 0.70: cx, cy = rng.choice([rng.uniform(0, W * 0.16), rng.uniform(W * 0.84, W)]), rng.uniform(H * 0.15, H)  # 左右边缘
            elif zone < 0.85: cx, cy = rng.uniform(W * 0.3, W), rng.uniform(0, H * 0.22)    # 上方（避开左上标题）
            else:            cx, cy = rng.uniform(W * 0.15, W * 0.85), rng.uniform(H * 0.3, H * 0.8)  # 少量压在建筑上
        depth = (0.7 + 0.6 * cy / H) if view == "perspective" else 1.0   # 透视：近大远小
        base = min(W, H) * rng.uniform(0.08, 0.26) * depth
        w = int(base * rng.uniform(0.7, 1.6)); h = int(base * rng.uniform(0.6, 1.3))
        x = int(cx - w / 2); y = int(cy - h / 2)
        x = max(-w // 4, min(W - 3 * w // 4, x)); y = max(-h // 4, min(H - 3 * h // 4, y))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: continue
        if protect is not None and protect[y0:y1, x0:x1].any(): continue
        if core[y0:y1, x0:x1].mean() > 0.35: continue
        if x0 < W * 0.34 and y0 < H * 0.16: continue          # 标题区留白
        if taken is not None and taken[y0:y1, x0:x1].mean() > 0.5: continue   # 避免全部挤在一处
        return x, y, w, h
    return None


# ---------------------------------------------------------------- step C: cutouts
def paste_cutout(canvas, cut, foot_x, foot_y, height, cover):
    s = height / cut.height
    c = cut.resize((max(1, int(cut.width * s)), max(1, int(height))), Image.LANCZOS)
    x, y = int(foot_x - c.width / 2), int(foot_y - c.height)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); layer.paste(c, (x, y))
    canvas.alpha_composite(layer)
    a = np.asarray(layer.split()[-1]) > 40
    cover |= a
    return (x, y, c.width, c.height)


# ---------------------------------------------------------------- 环境层（天空 / 地面 / 墙面质感）
# 设计取向：安静、低饱和、像纸上水彩和铅笔的底，不抢建筑。下列上限写死在代码里，verify.py envcheck 会复核。
ENV_CAPS = dict(
    sky_alpha_max=0.45,      # 天空水彩块最大不透明度
    sky_sat_max=0.15,        # 天空块合成后的最大饱和度（HSV）
    ground_line_alpha=0.30,  # 地面铺装缝线最大不透明度
    ground_tone=0.02,        # 铺装块之间的明度差（±）
    wall_amp_max=0.08,       # 墙面质感正片叠底最大明度扰动
    darken_max=0.22,         # 环境层任一像素最多压暗多少（99% 分位另限 darken_p99_max）
    darken_p99_max=0.14,
)
SKY_COLOR = {"clear": (176, 198, 214), "overcast": (208, 200, 190), "after-rain": (190, 201, 204)}
SKY_ALPHA = {"clear": 0.36, "overcast": 0.30, "after-rain": 0.32}
SKY_SEASON_SHIFT = {"summer": ((176, 198, 214), 0.0), "autumn": ((226, 202, 170), 0.50), "winter": ((196, 204, 214), 0.35)}
GROUND_COLOR = (118, 108, 96)   # 缝线 / 砾石颗粒的颜色（暖灰）


def _unit(x):
    x = x - x.mean()
    return x / (x.std() + 1e-6)


def fnoise(rs, shape, sigmas, weights=None):
    """多尺度平滑噪声（零均值、单位方差）。确定性：只依赖 RandomState。"""
    weights = weights or [1.0] * len(sigmas)
    acc = np.zeros(shape, np.float32)
    for s, w in zip(sigmas, weights):
        acc += w * _unit(ndi.gaussian_filter(rs.randn(*shape).astype(np.float32), s))
    return _unit(acc)


def _smooth01(x):
    t = np.clip(x, 0, 1)
    return t * t * (3 - 2 * t)


def parse_rects(spec, W, H):
    out = []
    for part in (spec or "").split(";"):
        part = part.strip()
        if part:
            x, y, w, h = [float(v) for v in part.split(",")]
            out.append((int(x), int(y), int(w), int(h)))
    return out


def protect_weight(W, H, rects, feather=5):
    """1 = 可以改，0 = 受保护（AI 画的人物、车等）。矩形内部严格为 0，向外 feather px 渐变到 1。"""
    if not rects:
        return np.ones((H, W), np.float32)
    m = np.zeros((H, W), bool)
    for x, y, w, h in rects:
        m[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True
    d = ndi.distance_transform_edt(~m)
    return _smooth01(d / float(feather)).astype(np.float32)


def sky_patch_alpha(W, H, mask, core, ground_y, rs, amax, view):
    """天空水彩块的不透明度图 [0,1]：只画在建筑后面，边缘不规则（撕纸 / 水彩晕边），四周留白。"""
    ys, xs = np.nonzero(core if core.any() else mask)
    xL = max(0.07 * W, xs.min() - 0.05 * W); xR = min(0.93 * W, xs.max() + 0.05 * W)
    yT = max(0.05 * H, ys.min() - 0.14 * H)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # 撕纸 / 水彩边：低频起伏（±1%画面宽）+ 中频毛边 + 细纤维，羽化很窄，边缘清楚；不做大面积柔化，避免像云团
    low = fnoise(rs, (H, W), [70, 30], [1.0, 0.6]); mid = fnoise(rs, (H, W), [14]); hi = fnoise(rs, (H, W), [1.6])
    f = np.minimum(np.minimum(xx - xL, xR - xx), yy - yT) + low * 0.013 * W + mid * 3.0 + hi * 0.8
    shape = _smooth01(f / 3.0)
    # 水彩晕边：颜料在边缘处略聚集
    rim = np.exp(-((f - 2.5) / 6.0) ** 2) * 0.30
    wash = 0.86 + 0.14 * np.clip(fnoise(rs, (H, W), [90, 40], [1, 0.6]), -1.5, 1.5) / 1.5
    top_boost = 1.0 + 0.12 * np.clip(1 - (yy - yT) / (0.5 * H), 0, 1)
    alpha = amax * shape * np.clip(wash * top_boost + rim, 0.5, 1.2)
    alpha = np.minimum(alpha, amax)
    # 只在建筑轮廓上方的背景：每列第一个掩膜像素之上；没有掩膜的列，只画到地坪线 / 画面 55% 之上
    above = np.cumsum(mask, axis=0) == 0
    lim = (ground_y if ground_y else 0.55 * H)
    open_cols = ~mask.any(axis=0)
    above[:, open_cols] = (yy[:, open_cols] < lim)
    if view in ("elevation", "section") and ground_y:
        above &= yy < ground_y
    fade_bottom = 1.0 - _smooth01((yy - 0.62 * H) / (0.06 * H))
    # 建筑两侧没有建筑的列：天空块只往下延伸一半，不拖成一根灰柱子
    lim_open = yT + 0.55 * (lim - yT)
    open_fade = np.where(open_cols[None, :], 1.0 - _smooth01((yy - lim_open) / (0.05 * H)), 1.0)
    fade_bottom = fade_bottom * open_fade
    soft_out = 1.0 - ndi.gaussian_filter(mask.astype(np.float32), 2.0)
    alpha = alpha * above * fade_bottom * soft_out
    alpha[(xx < 0.04 * W) | (xx > 0.96 * W) | (yy < 0.03 * H)] = 0
    return alpha.astype(np.float32), dict(xL=float(xL), xR=float(xR), yT=float(yT))


def sky_color(weather, season):
    base = np.array(SKY_COLOR[weather], np.float32)
    tgt, k = SKY_SEASON_SHIFT[season]
    return base * (1 - k) + np.array(tgt, np.float32) * k


def _hsv_sat(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1)
    return (mx - mn) / np.maximum(mx, 1e-6)


def homography(src, dst):
    A = []; b = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A, np.float64), np.array(b, np.float64))
    return np.append(h, 1.0).reshape(3, 3)


def ground_paving(W, H, quad, size, tile, rs, season):
    """透视正确的铺装：用地面矩形的 4 个角点（近左、近右、远右、远左）求单应矩阵，
    缝线按地面 1 个 tile 的网格投影到画面；每块铺装有 ±2% 的明度差。返回 (line_alpha, tone, area)。"""
    wu, dv = size
    plane = [(0, 0), (wu, 0), (wu, dv), (0, dv)]
    Hm = homography(plane, quad)           # 地面 → 画面
    Hi = np.linalg.inv(Hm)                 # 画面 → 地面
    poly = Image.new("L", (W, H), 0); ImageDraw.Draw(poly).polygon([tuple(p) for p in quad], fill=255)
    area = np.asarray(poly) > 127
    ys, xs = np.nonzero(area)
    pts = np.stack([xs, ys, np.ones_like(xs)], 0).astype(np.float64)
    uvw = Hi @ pts; u = uvw[0] / uvw[2]; v = uvw[1] / uvw[2]
    nu = int(np.ceil(wu / tile)) + 2; nv = int(np.ceil(dv / tile)) + 2
    tones = rs.uniform(-1, 1, (nu, nv)).astype(np.float32)
    iu = np.clip(np.floor(u / tile).astype(int), 0, nu - 1); iv = np.clip(np.floor(v / tile).astype(int), 0, nv - 1)
    tone = np.zeros((H, W), np.float32); tone[ys, xs] = tones[iu, iv]
    def proj(pu, pv):
        p = Hm @ np.array([pu, pv, 1.0]); return (p[0] / p[2], p[1] / p[2])
    SS = 3
    layer = Image.new("L", (W * SS, H * SS), 0); dr = ImageDraw.Draw(layer)
    nlines_u = int(wu / tile) + 1; nlines_v = int(dv / tile) + 1
    for k in range(nlines_u + 1):
        a = proj(k * tile, 0); b = proj(k * tile, dv)
        dr.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=int(255 * (0.85 if k % 2 else 1.0)), width=SS)
    for k in range(nlines_v + 1):                       # 远处的缝线更淡
        a = proj(0, k * tile); b = proj(wu, k * tile)
        fade = 1.0 - 0.5 * min(1.0, k * tile / dv)
        dr.line([(a[0] * SS, a[1] * SS), (b[0] * SS, b[1] * SS)], fill=int(255 * fade), width=SS)
    line = np.asarray(layer.resize((W, H), Image.LANCZOS), np.float32) / 255.0
    line = ndi.gaussian_filter(line, 0.5) * area
    return np.clip(line, 0, 1), tone, area


def wall_texture(W, H, rs, kind):
    """墙面质感：返回 [-1,1] 的零均值图案，之后做正片叠底。stucco 细灰泥 / board 清水混凝土模板纹 / stone 石材颗粒。"""
    fine = fnoise(rs, (H, W), [0.9, 2.2], [1.0, 0.8])
    if kind == "board":
        t = fnoise(rs, (H, W), [0.8], [1.0])
        streak = _unit(ndi.gaussian_filter(rs.randn(H, W).astype(np.float32), (0.6, 28)))
        rows = (np.arange(H) // 11) % 2
        panel = (rs.uniform(-1, 1, (H // 11 + 2,)).astype(np.float32))[np.arange(H) // 11][:, None]
        tex = 0.55 * streak + 0.30 * fine + 0.35 * panel * np.ones((1, W), np.float32)
    elif kind == "stone":
        tex = 0.6 * fnoise(rs, (H, W), [3, 9], [1, 0.8]) + 0.5 * fine
    else:   # stucco
        tex = 0.7 * fine + 0.35 * fnoise(rs, (H, W), [6, 16], [1, 0.7])
    return np.clip(_unit(tex) / 2.5, -1, 1)


def grass_texture(W, H, rs, scheme):
    """草地：细密的短草丝（夏季绿），颜色通过 recolor_vegetation 随季节变。返回 (rgb 0-255, alpha 0-1)，仅在需要时用。"""
    n = fnoise(rs, (H, W), [0.8, 1.6]); lo = fnoise(rs, (H, W), [10, 30])
    streak = _unit(ndi.gaussian_filter(rs.randn(H, W).astype(np.float32), (2.2, 0.6)))
    v = np.clip(0.5 + 0.18 * streak + 0.08 * n + 0.10 * lo, 0, 1)
    base = np.stack([140 + 40 * v, 162 + 36 * v, 110 + 30 * v], -1).astype(np.uint8)   # 夏季灰绿
    rgb = np.asarray(recolor_vegetation(Image.fromarray(base), scheme), np.float32)
    return rgb, np.clip(0.30 + 0.10 * v, 0, 0.4).astype(np.float32)


def apply_env(canvas, mask, core, a, seed, protect_rects):
    """canvas: RGB uint8 数组（已降饱和、推向白底）。返回 (新 RGB uint8 数组, info)。
    顺序：地面 → 墙面 → 天空，最后把深色线条（线稿 / 剖切黑区）原样贴回，保证线条不被削弱。"""
    H, W = canvas.shape[:2]
    rs = np.random.RandomState(seed * 7919 + 13)
    cv = canvas.astype(np.float32)
    orig = cv.copy()
    gray = cv @ np.array([0.299, 0.587, 0.114], np.float32)
    sat = _hsv_sat(cv / 255.0)
    prot = protect_weight(W, H, protect_rects)
    info = dict(sky=False, ground=False, wall=False, protect_rects=[list(r) for r in protect_rects])
    ground_area = np.zeros((H, W), bool)
    mult = np.ones((H, W, 3), np.float32)     # 累积的正片叠底系数

    # ---- 地面
    if a.ground_texture:
        if a.view == "perspective":
            if a.ground_quad:
                quad = [tuple(map(float, p.split(","))) for p in a.ground_quad.split(";")]
                size = tuple(map(float, a.ground_size.split(",")))
                line, tone, area = ground_paving(W, H, quad, size, a.ground_tile, rs, a.season)
                ground_area = area
                wgt = prot * area * (1 - ndi.gaussian_filter(core.astype(np.float32), 2.0))
                la = ENV_CAPS["ground_line_alpha"] * line * wgt * (1.0 if a.season != "winter" else 0.8)
                gc = np.array(GROUND_COLOR, np.float32) / 255.0
                m_line = 1 - la[..., None] * (1 - gc)
                tn = 1 + ENV_CAPS["ground_tone"] * tone * wgt
                grain = 1 + 0.018 * fnoise(rs, (H, W), [0.9]) * wgt        # 细砂粒
                mult *= m_line * tn[..., None] * grain[..., None]
                info["ground"] = dict(kind="paving", tile_m=a.ground_tile, quad=quad, size_m=list(size))
            else:
                print("[INFO] 透视图没有 --ground-quad（地面矩形的 4 个角点），无法做透视正确的地面质感，已跳过")
        else:
            gy = a.ground_y if a.ground_y else 0.85 * H
            if a.view == "elevation":
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                edge = _smooth01((np.minimum(xx, W - xx) - 0.03 * W) / (0.03 * W))
                band = (yy > gy + 2).astype(np.float32) * edge * prot * (gray > 140)
                # 地坪下的地面：水平缝线（越往下越疏，不画竖缝以免像方格纸）+ 细砂粒
                lines = np.zeros((H, W), np.float32)
                y = gy + 7.0; step = 7.0
                while y < H:
                    lines[int(y):int(y) + 1, :] = 1.0; step *= 1.35; y += step
                lines = ndi.gaussian_filter(lines, 0.5)
                la = ENV_CAPS["ground_line_alpha"] * 0.8 * lines * band
                gc = np.array(GROUND_COLOR, np.float32) / 255.0
                grain = 1 + 0.02 * fnoise(rs, (H, W), [0.9]) * band
                mult *= (1 - la[..., None] * (1 - gc)) * grain[..., None]
                info["ground"] = dict(kind="elevation-strata", ground_y=float(gy))
            else:
                info["ground_note"] = "剖面：地坪下是土层剖切黑区，不加地面质感"

    # ---- 墙面
    if a.wall_texture:
        face = mask & ~ground_area & (gray > 120) & (sat < 0.20)
        poche = ndi.binary_dilation(gray < 70, iterations=3)
        face &= ~poche
        if a.view == "elevation":
            face &= (np.mgrid[0:H, 0:W][0] < (a.ground_y if a.ground_y else 0.85 * H))
        fw = ndi.gaussian_filter(face.astype(np.float32), 1.2) * prot
        tex = wall_texture(W, H, rs, a.wall_kind)
        amp = ENV_CAPS["wall_amp_max"] * 0.85
        # 正片叠底：整体略压暗（有助建筑和白底分开），线条之后贴回
        fac = 1 - amp * (0.55 + 0.45 * tex) * fw
        mult *= fac[..., None]
        info["wall"] = dict(kind=a.wall_kind, amp=amp, face_px=int(face.sum()))

    out = cv * mult
    # ---- 天空
    if a.sky:
        amax = min(SKY_ALPHA[a.weather], ENV_CAPS["sky_alpha_max"])
        col = sky_color(a.weather, a.season)
        # 饱和度上限：合成后在最大不透明度下，饱和度不得超过 sky_sat_max
        for _ in range(8):
            comp = 255 * (1 - amax * (1 - col / 255.0))
            if _hsv_sat(comp[None, None, :] / 255.0)[0, 0] <= ENV_CAPS["sky_sat_max"]:
                break
            col = col * 0.8 + 255 * 0.2
        al, geom = sky_patch_alpha(W, H, mask, core, a.ground_y, rs, amax, a.view)
        grain = 1 + 0.012 * fnoise(rs, (H, W), [1.0, 2.5], [1, 0.8])
        al = al * prot
        smult = (1 - al[..., None] * (1 - col / 255.0)) * grain[..., None] ** (al[..., None] > 0.01)
        out = out * smult
        info["sky"] = dict(alpha_max=round(float(al.max()), 3), color=[int(c) for c in col], geom=geom,
                           px=int((al > 0.02).sum()))
    # ---- 线条贴回（深色像素：线稿、剖切黑区），最后做
    lw = np.clip((150.0 - gray) / 70.0, 0, 1)
    out = out * (1 - lw[..., None]) + orig * lw[..., None]
    out = np.minimum(out, orig + 0.0)            # 环境层只会变暗，不会提亮
    osum = orig.sum(-1)
    darken = np.where(osum > 90, np.clip(1 - out.sum(-1) / np.maximum(osum, 1), 0, 1), 0.0)
    info["darken_p99"] = round(float(np.percentile(darken[darken > 0.001], 99)), 4) if (darken > 0.001).any() else 0.0
    info["darken_max"] = round(float(darken.max()), 4)
    if darken.max() > ENV_CAPS["darken_max"]:
        k = ENV_CAPS["darken_max"] / float(darken.max())      # 超限时整体按比例回退，保证不会太重
        out = orig + (out - orig) * k
        info["clamped"] = round(k, 3)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="第一步底图（已贴回原线条）")
    ap.add_argument("--white", help="原白模，用于自动估算建筑掩膜")
    ap.add_argument("--mask", help="建筑掩膜 PNG（白=建筑/场地）。没有就用 --white 自动估算")
    ap.add_argument("--assets", default=os.path.join(HERE, "..", "assets"))
    ap.add_argument("--view", choices=["perspective", "section", "elevation"], required=True,
                    help="本版图种：透视、立面、剖面。平面图、轴测图不在本版范围")
    ap.add_argument("--title", default="A PLACE IN NATURE")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--notes", default="", help="用 | 分隔的小字说明，4–8 段")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--density", choices=list(DENSITY), default="medium")
    ap.add_argument("--season", choices=list(SEASON), default="summer")
    ap.add_argument("--weather", choices=list(WEATHER), default="overcast")
    ap.add_argument("--trees", type=int, default=1, help="抠图树数量 0–2")
    ap.add_argument("--tree-slots", default="", help="树根位置 'x,y;x,y'（像素）。不给则放在左右前景边缘")
    ap.add_argument("--people", help="人物 JSON：[[x脚, y脚, 身高px, 序号], ...]。AI 底图已含人物时不给")
    ap.add_argument("--ground-y", type=float, help="剖面/立面的地坪线像素 y，用于摆放地面带素材块")
    ap.add_argument("--max-cover", type=float, default=0.25)
    ap.add_argument("--no-env", action="store_true", help="关掉整个环境层（天空 / 地面 / 墙面质感），得到和旧版相同的输出")
    ap.add_argument("--sky", action=argparse.BooleanOptionalAction, default=True, help="天空水彩块（默认开）")
    ap.add_argument("--ground-texture", action=argparse.BooleanOptionalAction, default=True, help="地面质感（默认开；透视需要 --ground-quad）")
    ap.add_argument("--wall-texture", action=argparse.BooleanOptionalAction, default=True, help="墙面质感（默认开）")
    ap.add_argument("--wall-kind", choices=["stucco", "board", "stone"], default="stucco")
    ap.add_argument("--ground-quad", default="", help="透视：地面矩形 4 个角点 'x,y;x,y;x,y;x,y'，顺序 近左;近右;远右;远左（像素）")
    ap.add_argument("--ground-size", default="12,6", help="--ground-quad 对应的地面实际尺寸 '宽,深'（米）")
    ap.add_argument("--ground-tile", type=float, default=1.2, help="铺装块边长（米）")
    ap.add_argument("--protect", default="", help="不允许环境层改动的矩形 'x,y,w,h;...'，用于 AI 底图里画好的人物和车")
    ap.add_argument("--env-base-out", help="另存环境层处理后、拼贴块之前的底图（用来检查建筑和背景分得开）")
    ap.add_argument("--no-vegetation", action="store_true",
                    help="用户不要增加植物时用：不放植物照片块和抠图树。白模里没有植物、且用户未同意添加时，skill 必须先停下来问，不能默默添加")
    ap.add_argument("--font")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    if not os.path.exists(a.base):
        raise SystemExit(f"[STOP] 缺少底图: {a.base}。不生成任何文件。")
    rng = random.Random(a.seed); random.seed(a.seed)
    base = Image.open(a.base).convert("RGB")
    W, H = base.size
    if a.mask:
        mask = np.asarray(Image.open(a.mask).convert("L").resize((W, H))) > 127
    elif a.white:
        mask = auto_mask(Image.open(a.white).convert("RGB").resize((W, H)))
    else:
        raise SystemExit("[STOP] 需要 --mask 或 --white 之一来确定建筑范围。")
    core = building_core(base if not a.white else Image.open(a.white).convert("RGB").resize((W, H)), mask)
    protect = None
    if a.view == "section":   # 剖切填充（很深的像素）为禁区；立面不设禁区
        g = np.asarray(base.convert("L"))
        protect = ndi.binary_dilation(g < 70, iterations=6)
        lab, n = ndi.label(protect)
        if n:
            sizes = ndi.sum(protect, lab, range(1, n + 1))
            protect = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 300])

    canvas = treat_base(base, mask, veg=SEASON[a.season]["veg"]).convert("RGBA")
    canvas = Image.fromarray(np.asarray(canvas)).convert("RGBA")
    wb = WEATHER[a.weather]["bright"]
    if wb != 1.0:
        canvas = ImageEnhance.Brightness(canvas.convert("RGB")).enhance(wb).convert("RGBA")
    env_info = None
    if not a.no_env and (a.sky or a.ground_texture or a.wall_texture):
        pre = np.asarray(canvas.convert("RGB"))
        rgb, env_info = apply_env(pre, mask, core, a, a.seed, parse_rects(a.protect, W, H))
        canvas = Image.fromarray(rgb).convert("RGBA")
        if a.env_base_out:     # 同时存「环境层前」和「环境层后」的处理后底图，供 verify.py envcheck 比较分得开
            os.makedirs(os.path.dirname(os.path.abspath(a.env_base_out)), exist_ok=True)
            Image.fromarray(rgb).save(a.env_base_out)
            Image.fromarray(pre).save(os.path.splitext(a.env_base_out)[0] + "-noenv.png")
    cover = np.zeros((H, W), bool)
    blocks = []

    # --- 素材块
    n = DENSITY[a.density]
    kinds = [k for k in BLOCK_KINDS if not (a.no_vegetation and k == "foliage")]
    rects = []
    taken = np.zeros((H, W), bool)
    for i in range(n):
        r = sample_rect(rng, W, H, a.view, core, protect, i, n, taken, a.ground_y)
        if r:
            rects.append(r); x, y, w, h = r
            taken[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = True
    # 透视：先画远（上）后画近（下），形成轻微前后层次
    if a.view == "perspective":
        rects.sort(key=lambda r: r[1] + r[3])
    for (x, y, w, h) in rects:
        kind = rng.choice(kinds)
        tile = block_image(rng, kind, w, h, a.assets, a.season)
        op = rng.uniform(0.3, 0.7)
        alpha = Image.new("L", (w, h), int(255 * op))
        rgba = tile.convert("RGBA"); rgba.putalpha(alpha)   # 三种图种都用水平/竖直矩形
        trial = np.zeros((H, W), bool)
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + rgba.width), min(H, y + rgba.height)
        sub = np.asarray(rgba.split()[-1])[y0 - y:y1 - y, x0 - x:x1 - x] > 0
        trial[y0:y1, x0:x1] = sub
        new_cover = (cover | (trial & core)).sum() / max(core.sum(), 1)
        if new_cover > a.max_cover * 0.7:     # 给树和人物留出遮挡余量
            continue
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(rgba, (x, y))
        canvas.alpha_composite(layer)
        cover |= trial & core
        blocks.append(dict(kind=kind, rect=[x, y, rgba.width, rgba.height], opacity=round(op, 2)))

    # --- 石头（前景）
    stones = [f for f in list_assets(a.assets, "stone") if f.endswith(".png")]
    # 只有透视放 2 块石头在前景；立面、剖面不放（避免压到剖切土层或地坪线）
    for k in range(2 if (stones and a.view == "perspective") else 0):
        st = Image.open(rng.choice(stones)).convert("RGBA")
        st = Image.fromarray(np.asarray(st)).convert("RGBA")
        hh = int(H * rng.uniform(0.05, 0.09))
        fx = rng.uniform(W * 0.05, W * 0.95)
        fy = H * rng.uniform(0.94, 0.99)
        tmp = np.zeros((H, W), bool)
        paste_cutout(canvas, st, fx, fy, hh, tmp); cover |= tmp & core

    # --- 抠图树
    trees = [f for f in list_assets(a.assets, "tree") if f.endswith(".png")] if not a.no_vegetation else []
    slots = []
    if a.tree_slots:
        slots = [tuple(map(float, s.split(","))) for s in a.tree_slots.split(";") if s]
    else:
        slots = [(W * 0.05, H * 1.10), (W * 0.96, H * 1.10)]   # 树根落在画框外，树干从画面下缘伸入
    tree_boxes = []
    if a.view in ("section", "elevation") and not a.tree_slots:
        slots = []   # 剖面/立面的树必须由用户给出站在地坪线上的根部坐标，否则不放
        print(f"[INFO] {a.view} 未给 --tree-slots，跳过抠图树")
    for k in range(min(a.trees, len(slots)) if trees else 0):
        fx, fy = slots[k]
        th = H * (0.95 if a.view == "perspective" else 0.75)
        tmp = np.zeros((H, W), bool)
        tr = Image.open(trees[k % len(trees)]).convert("RGBA")
        r, g_, b, al = tr.split(); tr = grade(Image.merge("RGB", (r, g_, b)), 0.7, 1.02)
        tr = recolor_vegetation(tr, SEASON[a.season]["veg"]); tr.putalpha(al)   # 抠图树树叶按季节换色
        box = paste_cutout(canvas, tr, fx, fy, th, tmp)
        cover |= tmp & core; tree_boxes.append(box)

    # --- 人物（可选；AI 底图已有人物时不给）
    people_out = []
    if a.people:
        spec = json.load(open(a.people)) if os.path.exists(a.people) else json.loads(a.people)
        figs = [f for f in list_assets(a.assets, "people") if f.endswith(".png")]
        for p in spec:
            fx, fy, ph = p[:3]; idx = p[3] if len(p) > 3 else len(people_out)
            if not mask[min(H - 1, int(fy)), min(W - 1, int(fx))]:
                print(f"[WARN] 人物 {p} 脚点不在可站立范围内，跳过"); continue
            tmp = np.zeros((H, W), bool)
            fig = Image.open(figs[idx % len(figs)]).convert("RGBA")
            box = paste_cutout(canvas, fig, fx, fy, ph, tmp); cover |= tmp & core
            people_out.append(dict(foot=[fx, fy], height=ph, box=box))

    # --- 文字
    d = ImageDraw.Draw(canvas)
    u = H / 847.0
    fT = font(int(34 * u), "ExtraLight", a.font); fS = font(int(13 * u), "Light", a.font); fN = font(int(11 * u), "Regular", a.font)
    tx, ty = int(28 * u), int(26 * u)
    d.text((tx, ty), a.title.upper(), font=fT, fill=(70, 72, 70, 255))
    sub = a.subtitle or f"{a.view.upper()}  /  {a.season.upper()}  /  {a.weather.upper()}"
    for i, line in enumerate(sub.split("|")):
        d.text((tx + 2, ty + int(48 * u) + i * int(18 * u)), line.strip().upper(), font=fS, fill=(110, 112, 108, 255))
    notes = [s.strip() for s in a.notes.split("|") if s.strip()] or DEFAULT_NOTES[:6]
    notes = notes[:8]
    # 引线：小字放在画面边缘，引线指向建筑掩膜内的点（固定种子）
    ys, xs = np.nonzero(core if core.any() else mask)
    placed = []
    for i, text in enumerate(notes):
        lab_xy = None
        if "@" in text:      # "TEXT@x,y" 或 "TEXT@x,y@lx,ly"：引线指向用户指定的像素点（推荐）
            parts = text.split("@"); text = parts[0]
            px, py = map(int, parts[1].split(","))
            if len(parts) > 2: lab_xy = tuple(map(int, parts[2].split(",")))
        else:                # 未指定：随机取一个建筑点（只适合泛化说明）
            j = rng.randrange(len(xs)); px, py = int(xs[j]), int(ys[j])
        bb = d.textbbox((0, 0), text, font=fN); tw, th_ = bb[2] - bb[0], bb[3] - bb[1]
        if lab_xy is None:   # 从锚点朝远离画面中心的方向外移，短引线
            vx, vy = px - W / 2, py - H * 0.55; L = math.hypot(vx, vy) or 1
            dist = 0.10 * W
            lx = px + vx / L * dist; ly = py + vy / L * dist * 0.6 - 12 * u
            lx = lx if vx >= 0 else lx - tw
            for _ in range(40):   # 外移直到小字不压建筑、不互相重叠
                x0_, y0_ = int(max(0, lx)), int(max(0, ly))
                on_core = core[y0_:y0_ + th_ + 4, x0_:x0_ + tw].mean() if tw > 0 else 0
                clash = any(abs(ly - q[1]) < th_ * 2.2 and abs(lx - q[0]) < max(tw, q[2]) + 10 for q in placed)
                if on_core < 0.05 and not clash: break
                lx += (vx / L) * 12 * u; ly += (vy / L) * 8 * u + (th_ if clash else 0)
        else:
            lx, ly = lab_xy
        lx = int(max(6 * u, min(W - tw - 6 * u, lx))); ly = int(max(6 * u, min(H - th_ - 6 * u, ly)))
        placed.append((lx, ly, tw))
        back = Image.new("RGBA", canvas.size, (0, 0, 0, 0))     # 小字底衬，保证压在素材块上也可读
        ImageDraw.Draw(back).rectangle([lx - 3, ly - 2, lx + tw + 3, ly + th_ + 5], fill=(255, 255, 255, 170))
        canvas.alpha_composite(back); d = ImageDraw.Draw(canvas)
        d.text((lx, ly), text, font=fN, fill=(80, 82, 80, 255))
        ax = lx if px < lx else lx + tw
        ay = ly + th_ // 2 + 2
        if lx <= px <= lx + tw: ax, ay = lx + tw // 2, (ly + th_ + 4 if py > ly else ly - 3)
        d.line([(ax, ay), (px, py)], fill=(110, 112, 110, 220), width=1)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(80, 82, 80, 255))

    out = canvas.convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out)
    rep = dict(out=a.out, size=[W, H], view=a.view, seed=a.seed, density=a.density, season=a.season, weather=a.weather,
               blocks=len(blocks), trees=len(tree_boxes), tree_boxes=tree_boxes, veg_scheme=SEASON[a.season]["veg"], no_vegetation=a.no_vegetation, env=env_info, people_pasted=len(people_out),
               cover_ratio_core=round(float(cover.sum() / max(core.sum(), 1)), 3), max_cover=a.max_cover,
               block_list=blocks)
    json.dump(rep, open(os.path.splitext(a.out)[0] + "-report.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "block_list"}))


if __name__ == "__main__":
    main()
