# 素材来源与许可

所有图片素材均于 2026-12-10 用 Grok Bot 的 GenerateImage 工具生成，每张只生成一次，无第三方照片。
去背 / 切分用 `scripts/prep_assets.py`（白底阈值 + 边缘连通去背）。

| 文件 | 生成提示词要点 |
|---|---|
| foliage/foliage-01.jpg | 落叶乔木树冠特写，灰绿低饱和，无天空 |
| foliage/foliage-02.jpg | 观赏草与小灌木叶，浅景深模糊 |
| foliage/foliage-03.jpg | 白桦细枝与浅绿叶，浅色天空背景 |
| stone/stone-01.jpg | 风化灰色花岗岩表面纹理 |
| stone/stone-02.png | 白底单块圆石 → 去背（保留了少量接地阴影） |
| water/water-01.jpg | 平静浅水面涟漪，灰蓝灰绿 |
| water/water-02.jpg | 清水下卵石与焦散光纹 |
| sky/sky-01.jpg | 浅灰蓝天空与薄云 |
| texture/texture-01.jpg | 米色手工纸纹理带淡水彩 |
| tree/tree-01.png | 白底完整落叶乔木 → 去背（原图 tree-01-source.jpg） |
| people/person-01..08.png | 8 个灰色人物剪影组图 → 按连通域切开（原图 people-sheet-source.jpg）：01 走路男、02 走路女、03 站立、04 坐姿、05 儿童、06 拎包女、07 拄杖老人、08 侧身站立 |

字体：fonts/Barlow-*.ttf，Barlow 字体，SIL Open Font License 1.1（Google Fonts）。

## 季节色（秋 / 冬）
素材库里的植物素材（foliage-01..03、tree-01）都是夏季灰绿色，**没有另外生成秋季或冬季素材**。
`--season autumn / winter` 时，`scripts/collage.py` 的 `recolor_vegetation()` 在运行时对这些素材的绿色像素做确定性的色相映射（秋：10–52°，锈红到琥珀 / 枯黄；冬：灰橄榄、降饱和），不改素材文件本身，不含随机数。

## 环境层（天空 / 地面 / 墙面质感）
环境层**没有使用任何外部图片素材**，全部由 `scripts/collage.py` 用程序化噪声（numpy + scipy 的高斯滤波噪声、单应矩阵投影的铺装网格）确定性生成，随机数种子由 `--seed` 派生（`seed*7919+13`），所以没有版权来源问题，也不需要 CC0 素材。
