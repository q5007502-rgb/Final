# 澳门地域化试验（trial-macau）执行记录  2026-12-10（Asia/Macau）

**skill 未改动**：`landscape-collage/` 全部 31 个文件和 `landscape-collage.zip`（md5 84e8de41…）与试验前一致（md5 逐一比对）。本目录在 skill 目录之外。test-log.md 未写。

## 目的
只改第一步 AI 提示词，让它更在乎地域（澳门），看地域特征能否在不破坏拼贴氛围、不俗气的前提下出现。

## 输入与条件
- 白模：`examples/input/house-perspective-whitemodel.jpg`（1500×847，原稿未改）
- 图种：透视；第二步参数与 T1 完全相同：`--season summer --weather after-rain`，seed 7，medium，标题、小字、`--ground-quad`、环境层（默认开）都同 T1。
- 关于天气：T1 是「雨后微湿」。提示词里我写的是「humid soft diffused subtropical summer afternoon, soft overcast」，即湿润柔和的阴天。第二步的 `--weather` 为了和 T1 逐项对齐没有改（after-rain），所以副标题仍是 AFTER LIGHT RAIN。天气在拼贴层里影响很小。

## 第一步 AI 底图（GenerateImage）
参考图：只有白模；16:9；原生 1280×720。

### 生成 1 提示词（原文）
Edit the reference image only lightly. Keep the exact same camera, framing, crop, perspective and every building, wall, gate, car, palm and furniture in exactly the same position and size; do not redraw or move any architecture. Regional character: Macau, southern China, Portuguese-Chinese mix, expressed subtly and tastefully, not kitschy. Materials: pastel lime-washed render walls in very pale cream, soft light sage and warm white with faint weathered patina; a low grey granite base along the bottom of the boundary walls; light grey terrazzo on the porch and patio floor; the sidewalk and courtyard paving with a subtle Portuguese calçada of small black and white stone setts in a gentle wave pattern, desaturated and faded, low contrast. Planting is subtropical: frangipani with a few small white-yellow flowers, a modest bougainvillea in dusty pink climbing the boundary wall in one place, a banyan / fig with aerial roots at the left edge, areca palms (the two existing palms keep their position), ferns in the planters and pots. Light: humid, soft, diffused subtropical summer afternoon, soft overcast, gentle shadows, no harsh sun. Keep background pure white, no sky painting. Add 4 small semi-realistic people at correct scale (about 1.7 m, slightly shorter than the door height), in light subtropical clothing (linen shirt, light cotton dress, pale colours): one person sitting on the patio bench in the front porch area, one person standing near the patio chairs, one person walking on the paved inner courtyard inside the boundary wall near the car, one child standing in the courtyard. All people must stand inside the boundary wall on the ground, none outside the wall, none blocking the entrance doors. Low saturation, quiet, elegant collage-like mood, no text, no signage, no flags.

**生成 1 结果**（`base-ai-raw-gen1.jpg`，底图 `base-pasteback.png`）：
- 地域特征出来了：葡式碎石波浪铺装（院外人行道）、浅红粉色三角梅爬墙、鸡蛋花、左侧一丛带气生根的棕榈/榕。人穿浅色夏装。
- 但**锁定物体被改**：左侧原有的 2 棵棕榈被画成一大丛（多根树干 + 气生根）；**右侧院子里凭空多了一棵大鸡蛋花树**；右侧大门处多了 2 个人，另有 1 人在画面右缘。偏移：中位 1.41 px，90% 3 px，但有 3 块超 4 px，另有 6 块 >20 px 的误配（在新增植物处）。
- 结论：地域化让 AI 更自由地加植物和人，违反「原有物体的位置与数量不变」。

### 生成 2 = 唯一一次纠正（提示词原文）
Correct the second reference image (a previous render) so that it matches the first reference image (the white model) exactly in geometry and objects. Keep the exact same camera, framing, crop, perspective and every building, wall, gate, car and furniture in exactly the same position and size. Problems to fix: (1) Left side: the white model has exactly TWO slim palm trees with one trunk each in the left courtyard. Remove the extra palm trunks, the aerial roots and the cluster; keep only two slender palms at the original positions, with muted sage-green fronds. (2) Remove the bougainvillea climber on the wall and remove the extra frangipani shrub in front of the left palms; only small low ferns and grasses may stay in the planters. (3) Right side: remove the large frangipani tree that was added inside the right courtyard; that area must be empty wall as in the white model. Do not add any new trees or big shrubs anywhere. (4) People: keep exactly 4 people, all inside the boundary wall: one sitting on the patio bench, one standing near the patio chairs, and remove the extra people at the right gate; replace them by keeping one person walking on the paved inner courtyard near the car and one child standing in the courtyard. Light subtropical clothing in pale colours. Keep the subtle Macau character that is already good: very pale cream / soft light sage lime-washed render walls, low grey granite base at the bottom of the boundary walls, light grey terrazzo on porch and patio, faded low-contrast Portuguese calçada of small black and white stone setts with gentle wave lines on the sidewalk in front; subtropical ferns in the planters. Humid soft diffused subtropical summer afternoon light. Background pure white. Low saturation, quiet, no text.

**生成 2 结果**（`base-ai-raw-gen2-correction.jpg` → `base-ai-registered-gen2.png` → `base-pasteback-gen2.png` = `macau-base.png`）：
- 植物修好：左侧回到 2 棵细棕榈，右侧多出的鸡蛋花、三角梅都没了。
- 人物：只剩 **3 个**（要求 4）：长椅上坐着 1、长椅旁站立 1、右侧门廊前走路 1。**右侧走路的人是半透明的，下半身和腿叠在前面的围墙和栏杆上，像穿过墙。** 这是本次纠正生成引入的新问题。
- 地域特征保留：人行道的葡式波浪碎石铺装（黑白小石、波浪线，低对比）、墙脚灰花岗岩基座、浅灰绿石灰洗墙面、种植池里的蕨类。鸡蛋花、三角梅、榕树气生根在纠正时被删掉。

采用生成 2 作为正式底图（锁定物体更正确）。已用掉唯一一次纠正，不再生成。

## 确定性后处理
```
python3 landscape-collage/scripts/verify.py register examples/input/house-perspective-whitemodel.jpg tests/evidence/trial-macau/base-ai-raw-gen2-correction.jpg tests/evidence/trial-macau/base-ai-registered-gen2.png
#  -> global shift [6,2], affine [1.0019,-0.0013,-0.9255,0.0015,1.0184,-10.8703]
cp tests/evidence/test-T1/mask-auto.png tests/evidence/trial-macau/mask-auto.png
python3 landscape-collage/scripts/verify.py pasteback examples/input/house-perspective-whitemodel.jpg tests/evidence/trial-macau/base-ai-registered-gen2.png tests/evidence/trial-macau/base-pasteback-gen2.png --mask tests/evidence/trial-macau/mask-auto.png
bash tests/evidence/trial-macau/run-collage.sh          # 第二步，与 T1 同参数
```

## 验收数值（生成 2 底图 + 成图）

| 项目 | 数值 | 判定 |
|---|---|---|
| 偏移（底图 check-step1-gen2） | 中位 1.41 px（≤2），90% 3 px（≤4）；7 块 > 4 px，最大 14 px，在左侧院内种植区和左下铺装 | Pass（中位、90% 达标；个别分块需看图） |
| 边缘重合（底图 / 成图） | 0.917 / 0.898 | 成图 **略低于 0.90 → 不通过**（低于 T1 的 0.937）；原因：AI 的碎石铺装纹理、左侧抠图树和拼贴块 |
| 人物 | 3 个（规则 3–6）；右侧走路的人半透明、叠在围墙上 | **Fail（人物）** |
| 遮挡 cover_ratio_core | 0.121（≤0.25） | Pass |
| 投影（tilt.py 底图与白模差） | -0.03° / -0.01° / 0.00° | Pass |
| 分得开（底图 separate） | frac_separated 0.831（≥0.65），face_median 187（≤235） | Pass |
| 植物颜色（夏季） | 植物区平均色相 78.7°，绿色占比 0.949 | Pass |
| 环境层 envcheck | 线条重合差 +0.001；人物保护矩形差 0；天空饱和度 p95 0.022；压暗 p99 0.089、最大 0.167；分得开 0.749/193 → 0.765/187 | Pass |

**整体判定：Fail（人物），其余项 Pass 或略低于线。** 若只看地域效果：葡式铺装、花岗岩基座、石灰洗墙面三样清楚、低调，符合拼贴气质。

## 与 T1 的差异（compare-T1-vs-macau.jpg）
- 人行道：T1 是光滑湿润的大块地砖；本次是黑白小碎石波浪纹（葡式碎石路），是最明显的澳门特征。
- 墙面：T1 暖白灰；本次偏浅灰绿的石灰洗，墙脚有灰色花岗岩基座。
- 植物：基本同 T1（2 棵棕榈、种植池小植物），纠正后没有增加亚热带植物。
- 人物：T1 4 个；本次 3 个，且右侧 1 个半透明。
- 拼贴层、天空块、标题、小字：与 T1 完全相同（同种子、同参数）。
