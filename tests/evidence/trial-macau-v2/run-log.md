# 澳门地域化试验 v2（trial-macau-v2）执行记录  2026-12-10（Asia/Macau）

**skill 未改动**：`landscape-collage/` 全部文件和 `landscape-collage.zip`（md5 84e8de41…）与试验前一致。本目录在 skill 目录之外；test-log.md 未写。

## 目的
在上一次澳门试验（trial-macau）的基础上重写提示词：加强锁定（原有物体不变），只允许增加低矮灌木丛、盆栽和少量爬墙植物，人物恰好 4 个、不透明、脚在地上、在墙内。

## 输入与条件
- 白模：`examples/input/house-perspective-whitemodel.jpg`（1500×847，原稿未改）。图种：透视。
- 第二步：seed 7，medium，环境层默认开，同 T1。**天气改为 `--weather overcast`，副标题改为 `SUMMER SOLSTICE / OVERCAST / AFTERNOON`**，与提示词里的「soft overcast」一致；不再留 AFTER LIGHT RAIN。overcast 是 collage.py 已支持的值。

## 第一步 AI 底图（GenerateImage，1 次，未做纠正）
参考图：只有白模；16:9；原生 1280×720 → `base-ai-raw.jpg`。

### 提示词（原文）
Edit the reference image only lightly. STRICT LOCKS: keep the exact same camera, framing, crop and perspective; keep every existing object exactly as in the reference: the building, ALL walls, the gates, the car, the furniture, the planters, and exactly TWO slender palm trees on the left with one trunk each, in their original positions and sizes. Do NOT add any new tree, do NOT add any extra tall plant, do not multiply the palms, do not change the building. The ONLY allowed additions are: (a) low shrub masses, knee-height (about 0.5-0.8 m), subtropical, such as ixora, murraya, clipped mock orange or fern clumps, placed along wall bases, planter edges and courtyard borders, low and tidy; (b) a few potted plants; (c) a subtle climbing plant on a wall, for example a small dusty-pink bougainvillea climbing one boundary wall, not covering much of it. Shrubs must stay low and must not cover building linework heavily. Regional character of Macau, southern China, expressed subtly and tastefully, not kitschy: the sidewalk and forecourt paving in a faded, low-contrast Portuguese calçada of small black and white stone setts with gentle wave lines; a low grey granite plinth along the bottom of the boundary walls; walls in very pale cream and soft light sage lime-washed render with faint patina. Light: humid, soft, diffused subtropical summer afternoon, soft overcast, gentle shadows. Background pure white. PEOPLE: exactly 4 small semi-realistic people, fully opaque and solid (not transparent, not ghostly), at correct scale (about 1.7 m, slightly shorter than the door height), in light subtropical clothing (linen shirt, light cotton dress, pale colours): one person sitting on the patio bench in the front porch area, one person standing near the patio chairs, one adult walking on the paved inner courtyard inside the boundary wall near the car, and one child standing in the courtyard. All 4 people must stand on the ground inside the boundary wall, feet on the ground, none outside the wall, none overlapping any wall, fence or railing, none blocking the entrance doors. Low saturation, quiet, elegant collage-like mood, no text, no signage, no flags.

### 结果
- 锁定：左侧 2 棵细棕榈保持 2 棵；没有新增树木；墙、门、车在原位。
- 新增（允许范围内）：
  - 左侧院子和墙角的低矮灌木 / 蕨丛（约膝高）；
  - 右侧院墙边一丛低矮龙血树状灌木；
  - 盆栽数盆；
  - 前墙中部（车左侧）一株红粉色三角梅爬墙，较醒目；门廊柱旁另有一株较小的三角梅。
- 地域：院外人行道是黑白小碎石铺装，中间有一条**深色波浪线**；墙脚有灰花岗岩基座；墙面浅灰绿石灰洗。
- 人物 4 个，全部不透明：长椅上坐着 1、长椅旁站立 1、右侧门廊前走路的成人 1、右侧院墙后的儿童 1。儿童在墙内，但被前面的矮墙挡住下半身，只露头和肩，脚看不见。

## 确定性后处理
```
python3 landscape-collage/scripts/verify.py register examples/input/house-perspective-whitemodel.jpg tests/evidence/trial-macau-v2/base-ai-raw.jpg tests/evidence/trial-macau-v2/base-ai-registered.png
#  -> global shift [1,0], affine [1.0069,0.0013,-2.5078,0.0009,1.0196,-6.2538]
cp tests/evidence/test-T1/mask-auto.png tests/evidence/trial-macau-v2/mask-auto.png
python3 landscape-collage/scripts/verify.py pasteback examples/input/house-perspective-whitemodel.jpg tests/evidence/trial-macau-v2/base-ai-registered.png tests/evidence/trial-macau-v2/base-pasteback.png --mask tests/evidence/trial-macau-v2/mask-auto.png
bash tests/evidence/trial-macau-v2/run-collage.sh        # 第二步；复跑两次 md5 相同 ba1093c3…
```

## 验收数值

| 项目 | 数值 | 判定 |
|---|---|---|
| 偏移（底图） | 中位 1.41 px（≤2），90% 2.24 px（≤4），没有分块超 4 px；另有 2 块 >20 px 的误配在铺装处 | Pass |
| 边缘重合（底图 / 成图） | 0.932 / 0.900 | Pass（成图刚好 0.90；T1 为 0.937。AI 碎石铺装纹理和左侧抠图树拉低） |
| 人物 | 4 个，全不透明，都在墙内；儿童被矮墙挡住下半身 | Pass（儿童一项有限度） |
| 遮挡 cover_ratio_core | 0.121（≤0.25） | Pass |
| 投影（tilt.py 底图与白模差） | +0.07° / -0.02° / +0.10° | Pass |
| 分得开（底图 separate） | frac_separated 0.822，face_median 195 | Pass |
| 植物颜色（夏季） | 植物区平均色相 78.0°，绿色占比 0.95 | Pass |
| 环境层 envcheck | 线条重合差 -0.004；4 个人物保护矩形差 0；天空饱和度 p95 0.025；压暗 p99 0.081、最大 0.166；分得开 0.691/204 → 0.700/198 | Pass |

**整体判定：Pass with limitations。**

## 与 T1、澳门 v1 的差异（compare-T1-v1-v2.jpg，三联）
- 人行道：T1 光滑湿润地砖；v1 葡式黑白碎石加波浪；v2 同样是碎石，但波浪变成一条较粗的深色线，波浪感弱一些。
- 植物：v2 比 T1、v1 多了低矮灌木和盆栽，墙角有灌木；左侧棕榈仍是 2 棵。
- 人物：T1 4 个；v1 3 个（1 个半透明）；v2 4 个，全不透明。
- 拼贴层、天空块、标题：同种子同参数。
