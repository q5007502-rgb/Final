# landscape-collage（景观拼贴出图 Skill）

## 用途（Purpose）
把 Rhino / Blender 导出的白模固定视图做成「景观拼贴」效果图，图中带人物。
- **本版图种只有三种：透视 Perspective、立面 Elevation、剖面 Section。** 平面图和轴测图不在本版范围；用户要求时 skill 会停下说明，并建议改用这三种之一。
- 第一步：AI 只做轻度材质和人物，每个视图正常生成 1 次、纠正最多 1 次，然后贴回原线条。
- 第二步：Python 脚本按固定种子叠加拼贴和环境层，不经过 AI，建筑不会跑位。

完整规则见 `SKILL.md`。

## 依赖（Requirements）
- Python 3.10+，安装 `pip install pillow numpy scipy`
- 图像生成工具：本次使用 Grok Bot 的 GenerateImage。换成其他可用的图像编辑工具也可以，但只能用在第一步。
- 字体：`.agents/skills/landscape-collage/assets/fonts/Barlow-*.ttf`（SIL OFL 1.1）

## Skill 位置（Skill Location）
本仓库按课程目录结构组织：

```text
landscape-collage-repo/
├── README.md                                  # 本文件：任务、依赖、使用方法、限制
├── .agents/
│   └── skills/
│       └── landscape-collage/
│           ├── SKILL.md                       # 核心规则
│           ├── scripts/                       # collage.py / verify.py / tilt.py / prep_assets.py
│           └── assets/                        # 素材库、字体、SOURCES.md
├── examples/
│   ├── input/                                 # 测试输入：透视白模
│   └── output/                                # 实际生成的成图（T1 透视、立面、剖面、三图竖排、T2 秋晴、T5 地域化）
└── tests/
    ├── test-log.md                            # T1–T3 及 T4、T5 测试记录
    ├── audit-report.md                        # 全文审核报告
    └── evidence/                              # 各测试的运行记录、检查数据和对比图
```

所有相对路径都从仓库根目录算起。

## 输入与输出（Inputs and Outputs）
- 输入：对应图种的白模底图（每个图种一张，白底 PNG/JPG）；图种 `perspective | elevation | section`；季节 `summer | autumn | winter`；天气 `clear | overcast | after-rain`；时间；可选标题、小字、地域、墙地面材料、已确认风格参考。
- 输出：`<输出目录>/<view>-collage.png` 和 `<view>-collage-report.json`，以及对比图、边缘叠图、各项检查 json（见 SKILL.md 第 13 节）。
- 测试输入：`examples/input/house-perspective-whitemodel.jpg`（透视白模）。

## 使用步骤（How to Run）
```bash
S=.agents/skills/landscape-collage/scripts
# 0) 检查输入：图种在范围内吗？该图种自己的底图在吗？季节/天气定了吗？白模有植物吗？用户点名地区了吗？（SKILL.md 第 5 节第 0 步）
# 1) AI 底图（GenerateImage，参考图只放白模）→ base-ai-raw.jpg
# 2) 对齐 + 贴回线条
python3 $S/verify.py register white.jpg base-ai-raw.jpg base-registered.png
python3 $S/verify.py pasteback white.jpg base-registered.png base.png     # 剖面加 --keep-dark
# 3) 拼贴（--season summer|autumn|winter；负数坐标要写成 --tree-slots=-20,930）
#    副标题要显式写，天气文字按对应表：clear=CLEAR SUNNY，overcast=OVERCAST，after-rain=AFTER LIGHT RAIN
python3 $S/collage.py --base base.png --white white.jpg --view perspective \
  --title "A HOUSE IN THE GARDEN" --subtitle "TWO-STOREY COURTYARD HOUSE | SUMMER / AFTER LIGHT RAIN / AFTERNOON" \
  --season summer --weather after-rain --seed 7 \
  --notes "ENTRY PORCH@1030,390|PLANTED WALL@650,650" --out out/perspective-collage.png
# 4) 验收
python3 $S/verify.py separate out/base.png --mask mask.png          # 底图分得开（建筑不要溶进白背景）
python3 $S/tilt.py --mode ref --ref white.jpg out/base.png          # 竖线倾角（透视底图和白模比；立面用 --mode elevation）
python3 $S/verify.py vegetation out/perspective-collage.png --season summer --report out/perspective-collage-report.json --base out/base.png
python3 $S/verify.py check white.jpg out/perspective-collage.png --overlay out/edge-overlay.png --compare out/compare.jpg
```
实际例子：`tests/evidence/test-T1/run-collage.sh` 和 `tests/evidence/test-T1/run-log.md`。

## 环境层（天空 / 地面 / 墙面质感）
默认开，规则和「不要俗气」上限见 SKILL.md 第 9 节。
- 天空：建筑后面一块淡的撕纸 / 水彩块，不满幅；地面：透视正确的铺装缝线（透视图要给 `--ground-quad` 4 个角点和 `--ground-size`）；墙面：很轻的灰泥 / 清水混凝土 / 石材颗粒。线条最后贴回。
- AI 底图里画好的人物和车用 `--protect "x,y,w,h;..."` 保护。
- 关掉：`--no-env`（输出和旧版逐像素相同），或 `--no-sky`、`--no-ground-texture`、`--no-wall-texture`。
- 验收：`python3 $S/verify.py envcheck white.jpg out/x-v-noenv.png out/x.png --mask mask.png --protect "..." --base-noenv out/x-env-base-noenv.png --env-base out/x-env-base.png --report out/x-report.json`。先用 `--no-env` 出一张对照成图。
- 示例：`tests/evidence/test-T1/run-collage.sh`（有环境层）和 `tests/evidence/test-T1/run-collage-noenv.sh`（旧版）。

## 地域化（可选，默认关闭）
用户点名地区（如「澳门」）时，在第一步 AI 提示词里加入地域特征；第二步脚本不变，没有新增参数。澳门预置：葡式碎石波浪铺装、花岗岩基座、石灰洗墙面、亚热带低矮灌木（龙船花 / 九里香 / 蕨丛）、盆栽、少量三角梅爬墙。
- 强锁定：原有物体（建筑、树和棕榈、墙、门、车、种植池）全部不变；允许新增只有低矮膝高灌木、盆栽、少量爬墙植物；不新增树和额外的人；人物数量准确、完全不透明、脚在地上。
- 提示词模板见 SKILL.md 第 8 节，检查见第 11 节第 16 项；试验记录见 test-log.md 的 T5。
- 天气要三处一致：提示词、`collage.py --weather`、副标题（对应表见 SKILL.md 第 7.3 节）。

## 季节与植物
- `--season summer | autumn | winter`。指定季节后，**所有植物**（AI 底图里的、拼贴植物块、抠图树）都用该季节颜色，见 SKILL.md 第 7.2 节。
- **秋季没有另备秋季素材**：`collage.py` 里的 `recolor_vegetation()` 把素材库植物照片块、抠图树和底图残留绿色像素的色相，从绿色带（约 60–170°）确定性地映射到 10–52°（暗处偏锈红，亮处偏琥珀 / 枯黄），亮度不变、没有随机数。灰、白、蓝、本来就是暖色的像素不动。冬季同理映射到灰橄榄并降饱和（只做过冒烟测试）。
- 白模里一株植物都没有时，skill 必须先问用户要不要加；不加就用 `--no-vegetation`。
- 想用自己拍的秋叶照片：放进 `.agents/skills/landscape-collage/assets/foliage/`，脚本仍会对其中的绿色像素换色，已经是暖色的像素不受影响。

## 课程五条可执行改写（写在哪里）
| 原句 | SKILL.md 位置 |
|---|---|
| 做得专业一点 → 先保留平面墙线与门洞，再用用户选定的材料表现墙地面 | 第 4.1 节（「平面墙线」= 本图种底图里的墙线，不是平面图） |
| 保持所有内容一致 → 跨图逐一对照入口、通道交点和三处树干，记录无法对应的位置 | 第 15.1 节（逐棵树干，按底图实际数量；本项目 2 棵棕榈） |
| 人物自然 → 人物支撑在地面或座椅上。姿态对应行走或停留。轮廓随图种投影 | 第 10 节 |
| 按我的风格 → 从已确认参考提取色彩、明暗和材质表现，空间位置按本项目底图 | 第 4.2 节 |
| 检查完成后交付 → 打开每张实际图片，逐项记录锁定对象、人物及图种是否通过 | 第 11.1 节 |

对应检查项：第 11 节第 17–20 项，以及第 11.1 节交付记录。

## 底图导出建议（Rhino）
- **通用设置**：
  - 白底，用 Arctic 或 Rendered 白模显示模式。
  - 关掉网格、坐标轴、世界轴图标、构造平面和对象选中高亮。
  - 用 `ViewCaptureToFile` 导出 PNG，宽 1500–2000 px，比例 16:9 或 4:3。
  - 同一项目所有视图用同一个显示模式。
- **透视**：Perspective 视图。记下相机，命名为 Named View 以便复现。
- **立面**：Front 正交视图（平行投影），白底，地坪线放在画面下方约 80% 处。确认竖线竖直、看不到侧面。
- **剖面**：
  - 用 `Clipping Plane` 或 `Section` / `ClippingDrawings` 生成剖切。
  - 剖切面和土层用深色（接近黑）填充或粗线。
  - 用 Front 或 Right 正交视图，保证有一条清楚的地坪线。
  - **剖面要真正剖开**：Clipping Plane 放在穿过楼梯和主要房间的位置，显示剖切后面的室内墙、门洞、楼梯。
- **Blender**：
  - 相机设为 Orthographic，用于立面和剖面。
  - 背景设为纯白，关掉 Overlays 再渲染。

## 限制（Limitations）
- 本版只做透视、立面、剖面；平面图和轴测图不在范围内。
- 不能用一种图种的底图推测另一种图种。现有立面和剖面测试图（test-log T1d）是 AI 根据单张透视推测的概念图，几何无法和模型核对，正式成果需要 Rhino 导出的立面、剖面底图。
- 自动掩膜和建筑主体估算靠线条密度，对线条很少的大面墙可能低估。建议自己画一张建筑掩膜（白 = 建筑）并用 `--mask` 传入。
- 小字引线的目标点需要用户给坐标（`TEXT@x,y`）。不给时只会随机指向建筑，只适合泛化说明。
- AI 底图原生分辨率约 1280×720，放大到白模尺寸后细节有限。

## 测试记录（Testing）
`test-log.md`（T1 正常、T2 变化、T3 缺项 / 边界，以及 T4 环境层、T5 地域化）。素材来源见 `.agents/skills/landscape-collage/assets/SOURCES.md`。
