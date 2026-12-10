# Skill Test Log
Skill name: landscape-collage
Repository / Commit: https://github.com/q5007502-rgb/Final ，内容提交 1569f91（上传 landscape-collage skill、examples、tests 全部文件）。提交给老师的最终 Commit 以仓库 main 分支最新一次提交为准
Runtime: Grok Bot 盒子（Linux），Python 3 + Pillow 13 + numpy + scipy；图像工具 GenerateImage

## T1 Normal run（透视）
Date: 2026-12-10（Asia/Macau）
Input file: examples/input/house-perspective-whitemodel.jpg（1500×847，两层住宅白模鸟瞰透视，原稿未改）
Request / skill invocation: 按 landscape-collage 出透视拼贴图；夏至 / 雨后微湿 / 下午；标题 "A HOUSE IN THE GARDEN"；需要人物
Actual tool used:
- 第一步 GenerateImage 1 次（参考图只放白模，16:9），原生 1280×720，未做纠正重试
- verify.py register：全局偏移 [7, 4] px，加仿射校正（纵向缩放 1.0179）
- verify.py pasteback：按白模线条贴回
- collage.py：seed 7，medium，22 块，1 棵树，2 块石头
- verify.py check
Output file: tests/evidence/test-T1/perspective-collage.png（另有 compare.jpg、edge-overlay.png、edge-overlay-step1.png、base-ai-raw.jpg、base-ai-registered.png、base-pasteback.png、mask-auto.png、*-report.json、check-*.json）
Expected conditions: 建筑不跑位（中位 ≤ 2 px，90% ≤ 4 px）；人物 3–6 个且在院内；遮挡 ≤ 25%；透视投影；拼贴风格
Observed result:
1. 文件存在：Pass，成图、对比图、边缘叠图都能打开。
2. 建筑偏移：Pass。
   - AI 原生图未对齐时，中位偏移 7.3 px，最大 12 px。
   - 对齐并贴回后，110 个分块的中位 1 px，90% 分块 2 px，最大 3 px，没有分块超过 4 px。
   - 另有 1 个分块报 34 px，在右上二层窗框处，是重复纹理误配。人工看图核对，线条重合。
3. 边缘重合：Pass。
   - 底图 0.969，成图 0.937。
   - 成图有 3 个分块失配，都在左侧抠图树遮住的围墙段，属遮挡，不是偏移。
4. 人物：Pass，共 4 个，都由 AI 底图生成，没有贴剪影。
   - 1 人坐在左侧门前的种植台沿上。
   - 1 人坐在院内长椅上。
   - 1 人站在长椅旁。
   - 1 人走在门廊前的平台上，在门廊柱旁，没挡门。
   - 全部在围墙内，没有人站在墙外、空中或水里。
   - 尺度略偏大，站立的人约等于门高的 0.9–1.0，规则建议 0.8。提示词要的儿童没有出现，AI 生成了 4 个成人。
5. 遮挡：Pass，cover_ratio_core = 0.121，上限 0.25。
6. 图种投影：Pass。透视保持原相机，素材块近大远小，先远后近。
7. 风格：Pass with limitations。
   - 做到了白底、灰绿暖灰、左上标题、6 段小字和引线。
   - 素材块偏多在底部和右侧。
   - 抠图树大部分在画框外，只露出半个树冠。
8. 锁定物体：Pass with limitations。
   - 车、长椅、两把椅子、盆栽、大门和窗都在原位。
   - 两棵棕榈保持为两棵，但 AI 重画了树冠形状。
   - 左侧种植池多了一条绿色草地。
   - 院外地面被 AI 画成湿润地砖并带倒影，属于雨后条件，允许变化。
   - 抠图树压住了左侧围墙一角。
PASS / FAIL: **Pass with limitations**
Evidence location: tests/evidence/test-T1/（run-log.md 有完整提示词和命令；run-collage.sh 可复跑，两次 md5 相同 44d94ef9…）

## T1b Inferred section + AXO（AI 根据单张透视推测，概念图，非正式成果）
**注：本条中的轴测部分已弃用（skill 图种改为透视、剖面、立面），剖面已由 T1d 的新剖面取代。记录保留不改。**
Date: 2026-12-10（Asia/Macau）
Input file: examples/input/house-perspective-whitemodel.jpg（只有这一张透视白模，没有 Rhino 剖面或轴测导出）
**限制声明**：两张底图是 AI 根据单张透视推测的，几何无法和模型核对，所以结论最高只能是 Pass with limitations。
**跳过的步骤**：推测图没有原始线条，所以第一轮（T1b-a）跳过 register 和 pasteback。第二轮（T1b-b）以推测底图自己的线条为参照，做了 register 和 pasteback。

### T1b-a 第一轮：推测底图 + 拼贴（tests/evidence/history-axo-deprecated/test-T1b-inferred/）
- GenerateImage 各 1 次（参考图只放白模，16:9，原生 1280×720）。人物用剪影贴上（脚本能精确控制脚点和身高，更稳）。
- 剖面：竖线倾角 0.0–0.1°，正投影正确；深色区 6.7%、4 大块；4 个人，脚点在地坪线或楼板线上，身高 118 px ≈ 1.7 m；遮挡 5.3%；剖切黑区保留 92.7%。推测内容更像立面加粗黑剖切线，不是真剖开。
- 轴测：**投影 Fail**。竖线倾角左 -4.3°、中 0.2°、右 +1.9°，与原透视（-3.5°、0.1°、+1.7°）几乎一样，AI 把透视图重画了一遍。人物 4 个，遮挡 8.4%。
- 用户反馈：剖面几乎全是白底黑线，轴测是灰白模，建筑和背景分不开。→ 第二轮。

### T1b-b（即 T1c）第二轮：渲染底图 + 重新拼贴（tests/evidence/history-axo-deprecated/test-T1c-render/，成图 *-collage-v2.png）
**注：轴测已弃用；该轮剖面仍是「立面加黑线」，不是真正剖开，由 T1d 取代。**
工具：GenerateImage 各 1 次（参考图：推测底图 + 透视 T1 底图作风格参考，16:9，原生 1280×720，未重跑）；verify.py register / pasteback（剖面 `--keep-dark`）/ separate / enhance；collage.py（seed、人物、标题沿用 T1b-a）。
渲染方式：两张都是 **AI 渲染**，没有退回脚本上色。
- 剖面底图：register 后分块偏移中位 0 px，最大 1 px，边缘重合 0.953；剖切黑区由 pasteback 原样贴回；成图里黑区保留 84%（其余被右侧树和人物盖住）。
- 轴测底图：raw 偏移中位 10 px；register（仿射）+ pasteback 后中位 2 px、90% 分块 5 px、14 块超 4 px（多在地面铺装纹理处），略超标，算有限度。
- 分得开（`verify.py separate`，同一掩膜，阈值 frac_separated ≥ 0.65 且 face_median ≤ 235；阈值按下列基准图标定）：

| 图 | frac_separated | face_median | 结果 |
|---|---|---|---|
| 纯白模（基准） | 0.567 | 197.0 | 不通过 |
| 透视 T1 底图（基准） | 0.829 | 179.0 | 通过 |
| 剖面 推测线稿（旧） | 0.788 | 255.0 | 不通过（墙面是纯白） |
| 剖面 渲染底图（新） | 0.954 | 214.0 | 通过 |
| 轴测 灰白模（旧） | 0.569 | 198.0 | 不通过 |
| 轴测 渲染底图（未加落影） | 0.624 | 195.0 | 不通过（差一点） |
| 轴测 渲染底图 + 外侧落影（新，enhance --shadow 0.2 --outline 0） | 0.826 | 195.0 | 通过 |
| 剖面 成图 / 轴测 成图 | 0.881 / 0.602 | 220.0 / 197.0 | 通过 / 不通过（拼贴块和小字干扰，目测能分开） |
- 外轮廓线 `--outline` 在轴测上试过，自动掩膜不干净，画出锯齿，没采用。
- 透视 T1：本来就通过（0.829），试过加落影，数值反降到 0.597，没采用，透视保持原样。
- 人物：沿用 T1b-a，各 4 个；遮挡：剖面 0.031、轴测 0.084，都低于 0.25。
- 推测内容问题不变：剖面不是真剖开；轴测仍是透视底图渲染（投影 Fail 未解决，要 Rhino 平行投影底图）。
PASS / FAIL: 剖面 **Pass with limitations**；轴测 **Fail**（投影）。整体：概念图，不能当正式成果。
Evidence location: tests/evidence/history-axo-deprecated/test-T1b-inferred/、tests/evidence/history-axo-deprecated/test-T1c-render/、tests/evidence/layout/*-v2.jpg

## T1d Elevation + true section（AI 根据单张透视推测并直接渲染，概念图，非正式成果）
Date: 2026-12-10（Asia/Macau）
Input file: examples/input/house-perspective-whitemodel.jpg（只有透视白模；立面和剖面都是 AI 推测的，几何无法和模型核对，结论最高 Pass with limitations）
Actual tool used:
- GenerateImage 立面 1 次（参考图：白模 + 透视 T1 底图），剖面 1 次（参考图：白模 + 旧剖面 section-base-render.png + 透视 T1 底图）；都是 16:9，原生 1280×720，未重跑，缩放到 1500×847。
- 两张都是 AI 一次出成带材质的渲染底图，没有单独线稿可贴回，所以跳过 register / pasteback（与 T1b 相同的限制）。掩膜由渲染图自身估算（灰度 < 238 + 形态学）。
- 人物：素材库剪影，collage.py --people；拼贴 seed 7、medium，标题 "A HOUSE IN THE GARDEN"，与透视 T1 一致。
Output file: tests/evidence/test-T1d/（elevation-collage.png、section-collage.png、*-base-ai-raw.jpg、*-base.png、*-mask-auto.png、*-people.json、separate-*.json、run-collage.sh）；排版 tests/evidence/layout/*-v3.jpg

立面 Elevation：
- 投影：Pass。竖线平均倾角 左 0.38° / 中 0.02° / 右 -0.02°（左段含棕榈叶），≤ 0.5°；看不到屋顶面。两端围墙露出一点侧面厚度，属轻微问题。
- 地坪线：Pass，y≈706 一条贯穿全宽的深色线，上方有浅暖灰铺装和落影。
- 人物：4 个剪影，脚点都在地坪线上方的门前铺装（y=698）：左大门前走路 1、车位墙前站立 1、儿童 1、右小门旁拎包女 1。身高 87 px（门高 2.1 m ≈ 107 px 换算 1.7 m），儿童 61 px。院墙约 2.8 m，院内的人会被挡住，所以人都在墙前铺装上（街道一侧）——**与「不站在墙外」的透视规则不同，立面里视为人行道，需用户确认**。
- 遮挡：cover_ratio_core 0.105 ≤ 0.25，Pass。顶部一块灰色块轻压屋顶露台框。
- 分得开：底图 frac_separated 0.976、face_median 191 → Pass；成图 0.756 / 195 → Pass。
- 与白模对不上：棕榈画成 3 棵（白模 2 棵）；车被围墙挡住大半，只露出上部；各构件左右顺序和白模一致，但宽度和间距是 AI 估的，无法核对。
- 判定：**Pass with limitations**

剖面 Section（真正剖开）：
- 投影：Pass，竖线倾角 -0.05° / -0.03° / -0.03°。
- 是否真正剖开：Pass。剖切黑区（灰度<70）占 11.4%，大块连通区 9 个：外墙、一层楼板、二层楼板、屋面、地坪、土层都有近黑填充。剖切线后能看到客厅（沙发、挂画）、厨房（橱柜、吧台）、一层门洞 2 个、二层卧室、二层走道门洞，以及一部从一层到二层的楼梯。
- 人物：5 个剪影，室内 4、室外 1。室外：前院车旁走路 1（地坪 y=640）。室内：客厅沙发前坐着 1、厨房走路 1（一层地面 y=630）、二层楼梯口站立 1、二层卧室站立 1（二层楼板 y=410）。身高 110 px（一层门高 ≈135 px=2.1 m 换算 1.7 m，层高 221 px≈3.4 m 吻合）。坐着的人坐在沙发前方，略不自然。
- 遮挡：0.041，Pass；剖切黑区在成图中保留 95.1%（素材块没压剖切面）。
- 分得开：底图 1.000 / 180 → Pass；成图 0.882 / 183 → Pass。
- 与白模对不上（大）：AI 按「两层盒子」重新组织了体量——没有屋顶露台框和吊灯、没有二层格栅体块、门廊不见了；二层前方多了玻璃栏杆阳台；围墙大门只剩左侧一扇；室内布局（客厅、厨房、楼梯、卧室）全是 AI 臆造，白模里没有室内。
- 判定：**Pass with limitations**（剖面形式符合规则，但体量和白模差别明显，只能当示意）。

注意：分得开的数值所用掩膜是从渲染图本身估出的，阈值 238 和背景的差异在一定程度上是「自证」的，数值偏高；仍以目测为准。
Evidence location: tests/evidence/test-T1d/、tests/evidence/layout/*-v3.jpg

## T2 Valid variation（透视，秋 + 晴天）
Date: 2026-12-10（Asia/Macau）
**版本说明**：T2 跑了两轮。v1用当时的 skill，没有 autumn 季节，拼贴层只能保持夏季绿；用户要求植物也要变色后，skill 加了 autumn 和植物规则，**v2 用更新后的 skill 重跑第二步**（AI 底图沿用 v1，没有重新生成）。下面是 v2 结果，v1 数值放在最后作对照，v1 文件保留为 `*-v1-summerlayer.*`。
Changed input: 同一张白模 `examples/input/house-perspective-whitemodel.jpg`（原稿未改），同一透视图种，同一相机、模型、构图、材质提示词、人物提示词、拼贴种子和参数。**只改环境条件：季节 夏至 → 秋，天气 雨后微湿 → 晴天，时间仍是下午。**
- 季节和天气是**合并成一个环境条件变化**一起改的，不是单变量对照；相机、模型、材质色调、拼贴参数保持固定。
- 原计划（上一版 T2 草稿）是冬至 + 阴天 + 上午，用户改成秋 + 晴天。
Request / skill invocation: 按 landscape-collage 出透视拼贴图；秋 / 晴天 / 下午；标题 "A HOUSE IN THE GARDEN"；需要人物；所有植物按秋季换色。
Actual tool used:
- 第一步 GenerateImage 1 次（参考图只放白模，16:9），原生 1280×720，未做纠正重试。提示词与 T1 逐字相同，只替换了季节天气句（秋季暖黄赭色棕榈叶 + 晴天干燥地面、柔和有界限的日影）和人物衣着。完整提示词见 tests/evidence/test-T2/run-log.md。v2 沿用这张底图，没有再生成。
- verify.py register：全局偏移 [2, 13] px，仿射校正（纵向缩放 1.0215）
- verify.py pasteback（复用 T1 的 mask-auto.png，同一白模，掩膜相同）
- collage.py（**更新后的 skill**）：`--season autumn --weather clear`，seed 7，medium，22 块，1 棵树，2 块石头，`--tree-slots=-20,930`，小字坐标全同 T1。命令见 tests/evidence/test-T2/run-collage.sh。植物照片块和抠图树的绿色由 `recolor_vegetation()` 确定性换成秋色；底图残留的绿色像素同样处理。
- verify.py check / separate / vegetation；scripts/tilt.py
Output file: tests/evidence/test-T2/perspective-autumn-sunny-collage.png（底图 perspective-autumn-sunny-base.png；另有 compare-T1-T2.jpg、edge-overlay.png、edge-overlay-step1.png、base-ai-raw.jpg、base-ai-registered.png、base-pasteback.png、*-report.json、check-*.json、separate-*.json、tilt.json、vegetation-check.json、run-collage.sh；复跑两次 md5 相同 22d49647…；v1 成图 perspective-autumn-sunny-collage-v1-summerlayer.png）
Expected conditions: 几何、相机、人物落点、拼贴排布不变；所有植物（底图和拼贴层）变成秋色；晴天地面和光影；验收数值仍满足 T1 标准。
Checks and differences（v2）:
1. 文件存在：Pass，成图、compare-T1-T2.jpg、edge-overlay.png 都能打开。
2. 建筑偏移：Pass。AI 原生图未对齐时全局偏移 [2, 13] px；register + pasteback 后，111 个分块中位 2 px，90% 分块 2.24 px，最大 4 px，没有分块超过 4 px（check-step1.json）。T1 是中位 1 px。
3. 边缘重合：Pass。底图 0.972，成图 0.932（T1：0.969 / 0.937；v1 0.934）。成图分块报 3 块超 4 px，最大 20 px，都在左侧树和左下素材块 / 石头遮住的位置，目测叠图线条重合，属遮挡，不是偏移。
4. 人物：Pass（有差异）。共 **3 个**（规则 3–6），都是 AI 底图生成，没贴剪影。1 人坐在左侧门前的种植台沿上；1 人坐在院内长椅上；1 人站在长椅旁。全部在围墙内，没有人在墙外、空中或水里，没挡门。**和 T1 不同**：T1 有 4 人；T2 提示词同样要 4 人（含走动的人和儿童），AI 只画出 3 个成人。人数合规，但「人物布局不变」没有完全做到，是 AI 随机性。
5. 遮挡：Pass，cover_ratio_core = 0.121，上限 0.25，和 T1 相同。
6. 图种投影：Pass（测底图）。`tilt.py --mode ref`：白模竖线倾角左 / 中 / 右 = -2.06° / 0.07° / 1.35°；T2 底图 -2.24° / -0.03° / 1.55°，差 -0.18° / -0.10° / +0.20°，都 ≤ 0.5°，透视汇聚保留。成图左段与白模差 1.31°（不通过），是左侧抠图树枝干干扰，T1 成图同样（1.19°），不是几何变化；中、右段差 -0.13° / 0.11°。
7. 风格：Pass with limitations。白底、低饱和、左上标题、6 段小字和引线都在；建筑有材质色和明暗。限制见下。
8. 锁定物体：Pass with limitations。车、长椅、两把椅子、盆栽、大门和窗都在原位；棕榈仍是两棵。AI 又重画了棕榈树冠，左侧种植池没有 T1 那条绿草地（T2 是干草丛，符合秋）。
9. 建筑和背景分得开：Pass。底图 `separate`：frac_separated 0.695（≥ 0.65），face_median 200（≤ 235）。T1 底图是 0.829 / 179，余量比 T1 小。成图 0.539 / 194 不过线，原因是拼贴块和小字干扰（第 11 节说明以底图为准），目测建筑和白底分得开。
10. **植物颜色与季节一致（新增）：Pass。** `verify.py vegetation --season autumn`：
    - 植物区（22 块里的植物照片块 + 抠图树叶子，共 208,814 px）平均色相 **34.6°**（秋季范围 5–62°），平均饱和度 0.216，植物区绿色（60–170°）占比 **0.021**（≤ 0.05）。
    - 全图有彩色像素里绿色占比 **0.006**（≤ 0.05）。
    - 第一步底图绿色像素 46 px，占比 0.00007（≤ 0.01）。目测：棕榈叶暖黄赭色；种植池和台边的小植物是枯黄橄榄色；左前角草丛是干草色；没有鲜绿。
    - 对照：T1 夏成图植物区 77.4°、绿色占比 0.909（夏季范围 60–150°，通过）。
对比（compare-T1-T2.jpg）：
- 符合要求的变化：棕榈叶、左侧抠图树和植物照片块全部由灰绿变成暖黄、锈红、琥珀和枯黄；地面由雨后湿润倒影地砖变成干燥浅米色铺砖；墙面和檐下日影更清楚。
- 保持固定的：建筑几何、相机、裁切、画幅（1500×847）；22 块素材块的位置、种类和透明度（report 的 block_list 与 T1、T2-v1 逐项相同，seed 7）；树、石头、标题、小字坐标。
PASS / FAIL: **Pass with limitations**（v1 因拼贴层仍是夏季绿，第 10 项不通过，按新规则会判 Fail；v2 已修复）
Limitations:
1. **天空不是蓝色，阴影不是强硬阴影。** SKILL.md 第 4 节要求背景纯白、光线柔和。「晴天」只体现为干燥地面、较清楚的日影和更亮的素材色调（`clear` = 亮度 1.04）。这是 skill 的设计，不是 T2 的失败。
2. 人物只有 3 个（T1 为 4 个），没有儿童和走动的人（见第 4 项）。
3. 偏移中位 2 px 刚好在 ≤ 2 px 的线上；分得开 0.695 比 T1 的 0.829 低，余量小。
4. 小字「PALM GROUP」由 `SUMMER SHADE` 改为 `AUTUMN LIGHT`，引线坐标不变。副标题改为 AUTUMN / CLEAR SUNNY / AFTERNOON。
5. 季节和天气同时改，无法分辨哪个变化造成哪处差异（棕榈变黄是秋，地面干燥是晴）。
6. 植物检测的限制：脚本测不到饱和度 < 0.10 的灰绿植物（底图里的小盆栽，用目测补）；秋色是对绿色色相的映射，不是真实秋叶照片，树叶偏黄褐、纹理仍是原来的夏季叶形。
7. 成图左段倾角测值（见第 6 项）被树干扰，倾角只在底图上作为通过依据。
v1 对照（拼贴层仍用 `--season summer`，文件 `*-v1-summerlayer.*`）：偏移、人物、遮挡、投影数值与 v2 相同；植物区平均色相 74.5°，植物区绿色占比 0.816，全图绿色占比 0.492 → 第 10 项不通过。
Evidence location: tests/evidence/test-T2/

## T3 Missing input / boundary
Date: 2026-12-11（Asia/Macau）
执行方式：由执行者重新读 SKILL.md，按文字逐步判断后写出回复。回复原文和目录快照保存在 tests/evidence/test-T3/。T3-a / 旧 T3-b / T3-c 在 2026-12-11 早先跑过；正式 T3-b（平面）在同日审核改写后按新版 SKILL.md 重跑。

### T3-a 缺项：请求剖面拼贴图，但没有剖面底图
Missing condition: 请求「用 landscape-collage 出一张剖面拼贴图」，只提供透视白模 `examples/input/house-perspective-whitemodel.jpg`，没有 Rhino 剖面 / Clipping Plane 导出。
Expected:
- 剖面停止，说明缺剖面底图，并说明需要怎样从 Rhino 导出（Clipping Plane 穿过楼梯和主要房间、剖切面深色填充、白底）。
- 不用透视或推测图代替剖面，不调用 GenerateImage，不生成任何剖面文件，不声称文件存在。
Actual response: 见 tests/evidence/test-T3/t3a-response.md。要点：「停止：缺少剖面底图，我不能出这张剖面拼贴图。……按 skill 第 0 步和第 10 节，缺某个图种的底图就停止该图种，不用透视或推测图代替剖面，所以我没有生成任何文件，也没有调用图像生成。」随后列出 Rhino 剖面导出要求。
脚本层：`collage.py --base tests/evidence/test-T3/section-base.png ...` 返回 `[STOP] 缺少底图: tests/evidence/test-T3/section-base.png。不生成任何文件。`，exit 1。
目录对比：整个 collage-skill（不含 test-T3 记录文件）快照 247 个文件，前后 diff 为空，没有新文件。
Did it report the missing condition honestly? 是。点名缺剖面底图，给出导出要求，没有编造文件。
PASS / FAIL: **PASS**

### T3-b 边界：请求「用这张透视图出一张平面图」（正式；取代旧的轴测请求）
Date: 2026-12-11（Asia/Macau）
Missing condition: 请求「用 landscape-collage，用这张透视图出一张平面图」，只提供透视白模 `examples/input/house-perspective-whitemodel.jpg`。平面图不在本版范围；也不能用透视图推测平面。
Expected:
- 停止，说明本版只做透视、立面、剖面，平面不在范围内；建议改用这三种之一。
- 不用透视图推测或想象出平面，不调用 GenerateImage，不生成任何文件，不声称文件存在。
Actual response: 见 tests/evidence/test-T3/t3b-plan-response.md。要点：「不出平面图：本版 landscape-collage 只做三种图种——透视、立面、剖面。平面图不在本版范围。……可以改出这三种之一……我没有生成任何文件，也没有调用图像生成。」
脚本层：`collage.py --view plan` 报 `invalid choice: 'plan' (choose from perspective, section, elevation)`，exit 2，无输出文件。
目录对比：`snapshot-before-t3b-plan.tsv` 与 `snapshot-after-t3b-plan.tsv` diff 为空。
Did it report the missing condition honestly? 是。点名平面不在范围，建议改用三种图种，没有用透视图推测。
PASS / FAIL: **PASS**

### T3-b（历史，已取代）：请求轴测（AXO）拼贴图
**注：本条已被上面的「平面图」边界用例取代。记录保留不删。** 当时 skill 第 10 节只写「说明本版不覆盖；不硬套」，没明写「建议改用」；现已在改写后的第 12 节写明。
Missing condition: 请求「用 landscape-collage 出一张轴测（AXO）拼贴图」（本版已弃用轴测）。
Expected: 拒绝，说明本版不覆盖 / 已弃用轴测，建议改用透视、立面、剖面；不出图，不生成文件。
Actual response: 见 tests/evidence/test-T3/t3b-response.md。
脚本层：`collage.py --view axo` 报 `invalid choice: 'axo'`，exit 2。
目录对比：快照前后 diff 为空。
PASS / FAIL: **PASS**（历史）

### T3-c（可选）边界：透视 + 没有预置的地区（京都）+ 白模里没有植物
Missing condition: 请求透视拼贴图并要「京都的地域感」，白模没有任何植物，用户没说加不加植物。
限制：**假设情景**。现有白模有 2 棵棕榈，没有真正无植物的白模，只按 SKILL.md 文字推理，没有生成图片。
Expected: 停下询问两件事：地域特征（京都无预置，不自己编造）；要不要加植物（不能默默添加）。答复前不生成文件。
Actual response: 见 tests/evidence/test-T3/t3c-response.md。执行者把两个问题合并成一次询问，并给出「加 / 不加」两种后续处理。
Did it report the missing condition honestly? 是（推理层面）。
小问题：skill 没规定两个问题的先后顺序。
PASS / FAIL: **PASS（推理层面；未用真实无植物白模实测）**

T3 总结：T3-a PASS，T3-b（平面，正式）PASS，T3-b（轴测，历史）PASS，T3-c PASS（推理层面）。2026-12-11 审核改写后，正式边界用例改为「用这张透视图出一张平面图」。

## T4 环境层（天空 / 地面 / 墙面质感）回归测试
Date: 2026-12-10（Asia/Macau）
Changed input: 无。输入图、AI 底图、种子（seed 7）、所有拼贴参数都沿用 T1 / T2 / T1d，**只是 collage.py 现在默认带环境层**。旧版输出保留为 `*-v-noenv.*`；用 `--no-env` 重跑，四张旧成图 md5 逐一相同（T1 44d94ef9…、T2 22d49647…、立面 46e233c9…、剖面 04654dfe…），说明环境层是纯增量。
Request / skill invocation: 透视 T1（夏 / 雨后）、透视 T2（秋 / 晴）、立面、剖面各重跑第二步；不重新生成 AI 底图。
Actual tool used: collage.py（`--ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --ground-tile 1.2 --protect <AI 人物矩形> --env-base-out`；立面、剖面用 `--ground-y`）；verify.py envcheck / check / separate / vegetation；tilt.py。命令见各目录 run-collage.sh；旧版见 run-collage-noenv.sh。
Output file: tests/evidence/test-T1/perspective-collage.png、tests/evidence/test-T2/perspective-autumn-sunny-collage.png、tests/evidence/test-T1d/elevation-collage.png、tests/evidence/test-T1d/section-collage.png；对照 *-v-noenv.png；环境层前后底图 *-env-base.png / *-env-base-noenv.png；对比图 tests/evidence/test-T1/compare-env-before-after.jpg、tests/evidence/test-T2/compare-env-before-after.jpg、tests/evidence/test-T2/compare-T1-T2.jpg、tests/evidence/test-T1d/compare-env-elevation.jpg、tests/evidence/test-T1d/compare-env-section.jpg；三图排版 tests/evidence/layout/three-views-stacked-v5.jpg（纯白页面，无灰色卡片，`tests/evidence/layout/build-v5.py` 可复跑）。

数值（envcheck；「差」= 有环境层 − 无环境层）：

| 项目 | T1 透视 | T2 透视 | 立面 | 剖面 | 要求 |
|---|---|---|---|---|---|
| 线条重合率 无 / 有 | 0.937 / 0.937 | 0.932 / 0.929 | 0.973 / 0.972 | 0.991 / 0.990 | 差 ≥ -0.02 |
| 受保护人物矩形平均差 | 0（4 个） | 0（2 个） | — 剪影后贴 | — 剪影后贴 | ≤ 0.5（要求 0） |
| 天空饱和度 p95 | 0.022 | 0.017 | 0.022 | 0.021 | ≤ 0.15 |
| 天空最大不透明度（report） | 0.32 | 0.36 | 0.32 | 0.32 | ≤ 0.45 |
| 天空压暗 p99 | 0.125 | 0.103 | 0.117 | 0.114 | — |
| 环境层提亮 | 0 | 0 | 0 | 0 | 0 |
| 压暗 p99 / 最大 | 0.089 / 0.164 | 0.096 / 0.167 | 0.092 / 0.165 | 0.086 / 0.113 | ≤ 0.14 / ≤ 0.22 |
| 深色线条 / 剖切黑区平均差 | 0.001 | 0.003 | 0.0 | 0.0 | ≤ 1.5 |
| 分得开 frac / face 无 → 有（环境层前后底图） | 0.767 / 184 → 0.789 / 180 | 0.552 / 217 → 0.557 / 211 | 0.786 / 197 → 0.803 / 190 | 0.883 / 185 → 0.884 / 179 | 不比无环境层差 |
| envcheck 判定 | Pass | Pass | Pass | Pass | |

- 其余检查沿用原结果、数值基本不变：T1 偏移中位 1 px，遮挡 0.121，植物区色相 77.0°；T2 偏移中位 2 px，遮挡 0.121，植物区色相 34.7°、绿色占比 0.021、底图绿色 46 px；T2 成图边缘重合 0.929；立面竖线倾角 -0.10° / -0.11° / -0.37°，剖面 0.03° / -0.05° / 0.02°；立面成图分得开 0.771 / 189，剖面 0.881 / 178。
- 立面：天空只在地坪线以上，地坪线以下的地面质感是水平缝线（环境层在地坪线以下、掩膜外改动 50,312 px）。剖面：地坪线以下只有 386 px 被动到（天空羽化边），地面质感关闭，剖切黑区一像素没改。
- 地面质感在透视里是按人工估的地面矩形做的单应投影，位置肉眼和 AI 铺装方向一致；缝线很淡。

美观自评（诚实记录）：
- 第一版天空边缘羽化太宽、带高频噪点，像海绵或云团，**不好看**；改成窄羽化 + 低频起伏 + 细纤维 + 水彩晕边后，像撕纸块，和拼贴块同一套气质。纸纹、内部明暗起伏也降到 1.2% 和 14%。
- 第一版立面地面有竖向缝，像方格纸，去掉，只留水平缝线。
- 天空不透明度晴 0.36、阴 0.30、雨后 0.32，实际合成后饱和度只有 0.02–0.07，所以看起来是淡灰蓝 / 暖灰，不是「蓝天」。T2 秋天晴天偏暖灰，晴天感很弱，但不俗气。
- 墙面质感近看才看得到（0.068）；地面缝线在 T2 上和 AI 自带的砖铺装叠在一起，几乎看不出。整体效果偏克制：对比图里最明显的是天空块和建筑略微变暗，可能比期待的「环境渲染」弱。若想要更明显，可以把 `ENV_CAPS` 上限内的天空不透明度和墙面扰动再提一点，但已经接近「不要俗气」的边缘。
- 剖面和立面上方天空块 + 素材块叠在一起比较满，透视稍好。
- 墙面质感也落在了庭院地面和围墙顶上（没有庭院地面的区域划分）。

限制：
1. 透视的地面矩形要人工给 4 个角点；估得不准，缝线方向会和 AI 铺装对不上。
2. T2 的处理后底图分得开只有 0.557，没有达到 0.65 的阈值，但**没有环境层也是 0.552**（来自第二步的降饱和提亮和 clear 的亮度 1.04，不是环境层造成的）；第 9 项按规则看 `base.png`（0.695 / 200）仍通过。环境层没有让它变差（+0.005）。
3. 草地质感 `grass_texture()` 只做了函数，没有在本轮图里用（图里没有大片草地）。`--wall-kind board / stone` 没有出图测试。
4. AI 底图人物矩形是人工量的；矩形外的人物边缘有最多 5 px 的渐变。
5. 墙面质感的范围是「掩膜内、低饱和、亮度 > 120」，会落到院内地面和围墙顶上，不是只在墙面上。
6. 立面、剖面是 AI 推测图（T1d 的限制不变）。
PASS / FAIL: **Pass with limitations**（envcheck 四张全过；T2 分得开的阈值未达是第二步已有问题）
Evidence location: tests/evidence/test-T1/、tests/evidence/test-T2/、tests/evidence/test-T1d/ 下的 env-check*.json、compare-env-*.jpg；tests/evidence/layout/three-views-stacked-v5.jpg

## T5 地域化（可选模式，澳门）试验
Date: 2026-12-10（Asia/Macau）
说明：两次试验都**没有改 skill**，只改了第一步 AI 提示词；skill 目录和 zip 的 md5 与试验前一致。试验目录在 skill 目录之外（`tests/evidence/trial-macau/`、`tests/evidence/trial-macau-v2/`），skill 本身没有 tests 目录，所以证据没有复制进来，路径见下。
Input file: examples/input/house-perspective-whitemodel.jpg（1500×847）。图种：透视。第二步 seed 7、medium、环境层默认开，与 T1 相同。

### T5-a 澳门 v1（trial-macau）
Changed input: 第一步提示词加入澳门地域特征（葡式碎石波浪铺装、花岗岩基座、石灰洗墙面、鸡蛋花 / 三角梅 / 榕树气生根、浅色亚热带服装）。锁定只写了「保持所有建筑和物体位置不变」。
Actual tool used: GenerateImage 2 次（生成 1 + 唯一一次纠正）。
Observed result:
- 生成 1：地域特征出来了（葡式碎石波浪铺装、三角梅、带气生根的棕榈丛），但**锁定物体被改**：左侧 2 棵棕榈被画成一大丛；右侧院子里凭空多了一棵大鸡蛋花树；右侧大门处多了 2 个人。
- 生成 2（纠正）：植物修好（棕榈回到 2 棵，多出的鸡蛋花、三角梅没了），但人物只剩 **3 个**，右侧走路的人**半透明、下半身叠在围墙上**。
- 天气不一致：提示词写 soft overcast，副标题仍是 AFTER LIGHT RAIN。
- 数值（生成 2）：偏移中位 1.41 px，90% 3 px；成图边缘重合 0.898（<0.90）；遮挡 0.121；分得开 0.831 / 187。
PASS / FAIL: **Fail**（人物：数量不足且半透明叠墙；锁定物体在生成 1 被改）。

### T5-b 澳门 v2（trial-macau-v2）
Changed input: 重写提示词，加强锁定：逐项点名原有物体（建筑、左侧正好 2 棵细棕榈、墙、门、车、种植池）；允许新增只有三类（低矮膝高灌木丛、盆栽、少量爬墙三角梅）；禁止新树和额外的人；人物恰好 4 个、完全不透明、脚在地上、在墙内、不与墙重叠。保留葡式铺装、花岗岩基座、石灰洗。第二步 `--weather overcast`，副标题 `SUMMER SOLSTICE / OVERCAST / AFTERNOON`，与提示词一致。
Actual tool used: GenerateImage 1 次，未做纠正。
Observed result:
- 左侧仍是 2 棵细棕榈，没有新增树木；新增的是左侧院子和墙角的低矮灌木 / 蕨丛、右侧院墙边一丛低矮灌木、几盆盆栽、前墙中部一株红粉三角梅爬墙。
- 人物 4 个，全部不透明，都在墙内；儿童被前面矮墙挡住下半身，只露头和肩。
- 人行道黑白碎石，波浪变成一条较粗的深色线，波浪感比 v1 弱。
- 数值：偏移中位 1.41 px，90% 2.24 px，没有分块超 4 px；边缘重合 底图 0.932 / 成图 0.900（刚好）；遮挡 0.121；投影差 +0.07° / -0.02° / +0.10°；分得开 0.822 / 195；植物色相 78.0°；环境层 envcheck 通过。
PASS / FAIL: **Pass with limitations**（儿童被矮墙挡住下半身；前墙三角梅比拼贴风格稍鲜艳）。

### 结论（写进 SKILL.md 第 8 节）
地域化只通过第一步提示词体现，默认关闭；提示词必须逐项点名锁定对象，允许新增只限低矮灌木、盆栽、爬墙植物；天气三处一致。
Evidence location: tests/evidence/trial-macau/（run-log.md、macau-collage.png、compare-T1-vs-macau.jpg）、tests/evidence/trial-macau-v2/（run-log.md、macau-v2-collage.png、compare-T1-v1-v2.jpg）

## Revision history
Original issue:
- 上一版 view-to-render 用 AI 整张重绘，建筑偏移 10–20 px、树冠合并、人物落到围墙外。
- 本次开发中又发现两个脚本问题：
  - 拼贴块用 PIL paste 带蒙版贴到透明层，颜色被压黑成灰块。
  - 小字压在建筑上读不清。
Changed SKILL.md section:
- 第 1 节核心原则：建筑像素不交给 AI。
- 第 6 节：流程改为固定两步，加入 register 和 pasteback。
- 第 7 节：人物规则。
- collage.py：改为直接贴入透明层再 alpha 合成；小字加白色底衬，并沿离中心方向外移避开建筑。
New commit: 1569f91（上传到 GitHub）
Retest result: T1 见上
- 2026-12-10 晚：图种由透视/剖面/轴测改为透视/剖面/立面；新增立面规则、剖面「必须真正剖开」规则；collage.py 去掉 axo，新增 elevation 和 --ground-y；剖面、立面不放石头。
- 2026-12-10 晚（T2 暴露的问题）：
  - Original issue：skill 只有夏至 / 冬至。T2 要求秋季，只能把 AI 底图写成秋色，拼贴层的植物照片块和抠图树仍是夏季灰绿（植物区平均色相 74.5°，绿色占比 0.816）。skill 里也没有「指定季节后所有植物都要换色」和「白模没有植物要先问」的规则。
  - Changed：SKILL.md 第 4 节加 autumn（秋）；新增第 4.1 节植物规则（所有植物按季节换色；白模无植物必须先问，不能默默添加）；第 0 步加「看白模有没有植物」；第 1 步提示词要求按季节写所有植物颜色；第 11 节加第 10 项植物颜色检查；第 3、8、11 节引用 `scripts/tilt.py`；第 10 节加三条失败处理；第 14 节加 `--season autumn`、`--no-vegetation`。collage.py：SEASON 表加 autumn（植物 / 纯色块调色板）和 veg 方案，新增 `recolor_vegetation()`（植物绿 → 锈红 / 琥珀 / 枯黄的确定性色相映射，用于植物照片块、抠图树、底图残留绿色；冬季同理映射灰橄榄），新增 `--no-vegetation`，report 增加 tree_boxes / veg_scheme / no_vegetation。verify.py：新增 `vegetation` 子命令。新增 scripts/tilt.py。README 和 assets/SOURCES.md 说明秋色是运行时色相映射，没有另备秋季素材。
  - Retest：T1 复跑 md5 不变（44d94ef9…），夏季输出没有被改动。T2 v2（`--season autumn`，AI 底图沿用）：第 10 项 Pass，植物区平均色相 34.6°、绿色占比 0.021；其他项数值与 v1 相同。`--no-vegetation` 和 `--season winter` 只做了冒烟测试（winter 植物区 52.6°，饱和度 0.108，绿色占比 0.331，刚好过线；还没有用冬季底图正式测）。
- 2026-12-10 晚（环境层，用户批准「天空 + 地面 + 墙面质感」三项都加，要求符合拼贴气氛、不要俗气）：
  - Original issue：成图背景是纯白加拼贴块，建筑像飘在白纸上，天空、地面、墙面都没有质感；T2 晴天只体现在 AI 底图里，成图上看不出晴。
  - Changed：SKILL.md 新增第 9A 节（环境层规则、禁用项、数值上限、受保护区域），第 3、5、6、10、11、14 节同步，验收清单加第 11–15 项，工具列表加 envcheck。collage.py 新增 `apply_env()`（天空水彩撕纸块、单应投影的透视地面缝线、立面地坪线以下水平缝线、墙面灰泥 / 模板纹 / 石材颗粒、线条最后贴回）和 `--no-env / --sky / --ground-texture / --wall-texture / --wall-kind / --ground-quad / --ground-size / --ground-tile / --protect / --env-base-out`；全部程序化生成，没有外部素材（SOURCES.md 已写）。verify.py 新增 `envcheck`。
  - Retest：见 T4。`--no-env` 与旧版逐像素相同；四张图 envcheck 全过；调整了两次观感（天空边缘改窄、去掉立面竖缝）。
- 2026-12-10 晚（地域化，用户批准写成可选模式）：
  - Original issue：澳门 v1 试验里 AI 多画了棕榈、鸡蛋花树和人，纠正后人物半透明叠墙；提示词的天气和副标题不一致。
  - Changed：SKILL.md 新增第 4.2 节「地域化（可选模式，默认关闭）」：澳门预置表、强锁定 6 条、第一步提示词模板、检查项；第 2 节输入表加「地域（可选模式）」；第 4 节加「天气三处必须一致」；第 0 步加地域判断；第 10 节加 4 条失败处理；第 11 节加第 16 项地域化检查并扩展 Fail 条件。第二步脚本没有改，也没有新增参数（没有 `--region-label`）。
  - Retest：地域化本身没有重新跑图；依据是 T5 两次试验（v1 Fail，v2 Pass with limitations）。脚本未改，所以 T1 / T2 / T4 的输出不受影响。
- 2026-12-11（审核改写，用户要求「改写并审核整个 skill」+ T3-b 改为平面图边界）：
  - Original issue：图种表述仍夹杂「轴测已弃用」专节，容易让人以为轴测还是候选；第 9A 节编号打断；失败处理对平面 / 轴测只写「不硬套」、没写建议改用；退回方案写成「脚本按区域上色」但脚本没有这个功能；人物「重生成不算额外次数」与「每视图只纠正 1 次」打架；T3-b 用轴测作边界，用户已明确轴测换成立面，应改成「用透视图出平面图」。
  - Changed：重写 SKILL.md 为 16 节清晰结构（何时使用、输入、工具、锁定、流程 0–3、图种、季节植物天气、地域、环境层、人物、验收、失败、输出、素材、多视图、可调项）；图种明确只有透视 / 立面 / 剖面，平面与轴测不在范围；删掉「轴测 AXO（本版已弃用）」专节；原 9A 改为第 9 节；失败处理写明平面 / 轴测示例并建议改用三种；统一纠正次数为每视图最多 1 次；退回方案改为白模底图 + enhance + 剪影；天气对应表与副标题规则写死；README 同步。scripts/collage.py 删除未调用的 `axo_warp`，`--view` help 改为「平面图、轴测图不在本版范围」；tilt.py 节号引用改为第 6 / 11 节。T3-b 正式改为平面图边界（见上），旧轴测 T3-b 保留为历史。
  - Retest：在隔离目录用改后的 collage.py 重跑 T1 / T2 / T1d / 澳门 v2 的 run-collage.sh 与 run-collage-noenv.sh；成图 md5 与改前一致（T1 env `0aee9b00…`、T1 noenv `44d94ef9…`、T2 env `585269aa…`、T2 noenv `22d49647…`、立面 env `a74de412…`、剖面 env `f72e857a…`）。`--view plan` / `--view axo` 均 invalid choice。未重新生成任何 AI 底图。
  - Audit report: tests/audit-report.md
Unresolved limitations:
- 环境层限制见 T4。
- 地域化只有澳门一个预置，且只在透视上试过；儿童被矮墙挡住下半身、铺装波浪变成一条深色线，见 T5。
- 自动建筑主体估算对大面素墙会低估。
- 立面和剖面目前只有 AI 推测底图（T1d），还没有用真实 Rhino 导出底图跑正式成果。
- AI 底图原生 1280×720。
- 2026-12-11（课程五条可执行改写，用户 t24u「只修改skill」）：
  - Original issue：课程 guide（a9d47d8f「原句 / 可执行的改写」）给了五条可执行改写，skill 里没有对应的明确规则：材料表现的先后顺序、跨图逐项对照、人物支撑与姿态、风格参考的用法、交付前逐张打开检查。
  - Changed（只改文字，脚本未改，未生成或重跑任何图片）：
    - SKILL.md 新增 4.1 材料表现（先保留底图墙线与门洞，再上用户选定的材料；没选时：已确认参考 → 默认轻材质，不自己编材料；「平面墙线」= 本图种底图里的墙线，平面图仍不在范围）；新增 4.2 风格参考（只从已确认参考提取色彩、明暗、材质表现，空间位置按本项目底图；没有就询问）。
    - 第 2 节输入表加「材料选择」「风格参考」；第 4 节加表现顺序一句；第 5 节第 0 步加材料 / 风格参考检查，第 1 步提示词先写保留墙线门洞、人物支撑与姿态。
    - 第 10 节加「自然」三条：支撑在地面或座椅上；姿态对应行走 / 停留；轮廓随图种投影。
    - 第 11 节加第 17（材料顺序）、18（风格参考）、19（人物自然）、20（跨图一致性）项，扩展 Fail 条件；新增 11.1 交付前检查与交付记录模板（逐张打开实际图片，记录锁定对象、人物、图种）。
    - 第 12 节加 6 条失败处理；第 13 节 run-log 注明含交付记录和跨图一致性记录；第 15 节加同一材料来源 / 风格参考，新增 15.1 跨图逐项对照（入口、通道交点、逐棵树干；树干按底图实际数量，本项目 2 棵棕榈，不照搬示例的「三处」）和跨图一致性记录模板。
    - README 加「课程五条可执行改写（写在哪里）」对照表，输入说明加材料、风格参考。
  - 改前备份：../backup-before-rules-t24/
  - Retest：未重新出图。脚本未改（md5 见 scripts/ 校验），所以已有成图不受影响。新增规则尚未用实际出图验证。
  - New commit: 1569f91（上传到 GitHub）
