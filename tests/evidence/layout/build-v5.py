# v5 三图竖排：纯白页面，无灰色卡片，图内近白背景推成纯白，只在图下写小标签。运行：python3 layout/build-v5.py（在 collage-skill 目录）
import numpy as np
from PIL import Image, ImageDraw, ImageFont
srcs = [('01  PERSPECTIVE', 'test-T1/perspective-collage.png'), ('02  ELEVATION', 'test-T1d/elevation-collage.png'), ('03  SECTION', 'test-T1d/section-collage.png')]
def whiten(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32); mn = a.min(-1)
    w = np.clip((mn - 243) / 7.0, 0, 1); w = w * w * (3 - 2 * w)
    return Image.fromarray(np.clip(a * (1 - w[..., None]) + 255 * w[..., None] + 0.5, 0, 255).astype(np.uint8))
fnt = ImageFont.truetype('landscape-collage/assets/fonts/Barlow-Light.ttf', 26)
PW, IW, top, gap, cap, bot = 1800, 1400, 130, 150, 60, 130
M = (PW - IW) // 2; ih = int(847 * IW / 1500)
page = Image.new('RGB', (PW, top + 3 * (ih + cap) + 2 * gap + bot), (255, 255, 255)); d = ImageDraw.Draw(page); y = top
for t, p in srcs:
    page.paste(whiten(Image.open(p)).resize((IW, ih), Image.LANCZOS), (M, y)); d.text((M, y + ih + 16), t, fill=(110, 110, 106), font=fnt); y += ih + cap + gap
page.save('layout/three-views-stacked-v5.jpg', quality=94); print(page.size)
