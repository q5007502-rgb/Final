# landscape-collage 审核报告

Date: 2026-12-11（Asia/Shanghai）
范围：`landscape-collage/`（SKILL.md、README.md、scripts/、test-log.md、assets/SOURCES.md）
备份：`/workspace/collage-skill/backup-before-audit/`（改前完整副本）
依据：课程 guide（T1–T3、test-log 模板、name/description 规范、自查表）+ 用户决定（图种 = 透视 / 立面 / 剖面；环境层 / 秋 / 植物规则 / 地域可选保留）

## 1. 发现的问题与处理

| # | 问题 | 处理 |
|---|---|---|
| 1 | 图种表述夹杂「轴测 AXO（本版已弃用）」专节，容易让人以为轴测还是候选 | 删专节；第 1 / 6 / 12 节写死「只有透视、立面、剖面；平面与轴测不在范围」 |
| 2 | 失败处理对平面 / 轴测只写「说明本版不覆盖；不硬套」，没写建议改用 | 第 12 节写明停止 + 建议改用三种，并举例「用这张透视图出一张平面图」 |
| 3 | 节号「9A」打断，交叉引用难跟 | 环境层改为第 9 节；全文交叉引用重排为 1–16 |
| 4 | 「每个视图只生成 1 次」与「人物落点错误可重生成不算额外次数」打架 | 统一为：正常 1 次 + 纠正最多 1 次（所有原因共用） |
| 5 | 退回方案写「脚本按区域上色加阴影」，但脚本没有这个功能 | 改为：白模当底图 + 可选 `enhance` 落影 + 剪影贴人，并写明第 9 项可能不过 |
| 6 | 副标题不写时脚本用 `--weather` 原词（如 AFTER-RAIN），和天气对应表不一致 | 第 5 / 7.3 / 16 节写明必须显式写 `--subtitle`，并给出对应表 |
| 7 | `grass_texture()` 写成「用户指明草地区域时使用」，实际未接到 CLI | 改成「函数存在但未接到命令行，目前无法调用」 |
| 8 | `axo_warp()` 未调用，仍留在 collage.py | 删除函数；`--view` help 改为「平面图、轴测图不在本版范围」 |
| 9 | 石头注释写「剖面不放；其他图种放」，实际立面也不放 | 注释改为「只有透视放」 |
| 10 | tilt.py 注释仍写「SKILL.md 第 8 节」 | 改为第 6 / 11 节 |
| 11 | README 缺课程期望的 Purpose / Skill Location / Inputs / Testing 结构；导出建议把立面放在剖面后 | README 按课程结构重写；图种顺序改为透视 → 立面 → 剖面 |
| 12 | T3-b 用「请求轴测」作边界，用户已明确轴测换成立面 | 正式 T3-b 改为「用这张透视图出一张平面图」；旧轴测条保留为历史 |
| 13 | test-log 未解决项仍写「剖面和轴测只做过冒烟」 | 改为「立面和剖面只有 AI 推测底图，缺真实 Rhino 导出」 |
| 14 | Frontmatter `name` / `description` | 已符合：`name: landscape-collage` 与文件夹一致；description 含触发与排除任务（约 282 字） |

## 2. 未改、留给你决定的事

1. **立面人物站在墙外铺装（人行道）**：T1d 立面 4 人都在墙前街道侧。规则允许「用户确认的街道人行道」，你还没明确说可以或不可以。
2. **环境层要不要再浓一点**：现在偏淡（天空饱和度约 0.02–0.07）。要加浓可以在 `ENV_CAPS` 上限内调，但接近「不要俗气」边缘。
3. **真实 Rhino 立面 / 剖面底图**：现有立面、剖面是 AI 推测概念图，正式成果需要你从 Rhino 导出后重跑。
4. **GitHub 上传与 Commit ID**：`test-log` 里 Repository / Commit 仍是「未上传」；课程要求仓库 URL + Commit ID。
5. **仓库目录结构**：课程示例是 `.agents/skills/<name>/SKILL.md` + `tests/test-log.md` + `examples/`。当前是扁平的 `landscape-collage/` 包；上传时要不要按课程路径重组，你定。
6. **冬季正式测试**：`--season winter` 只做过冒烟，没有冬季 AI 底图。
7. **`grass_texture` / `--wall-kind board|stone`**：函数或参数在，没有正式出图测过。要不要接 CLI、要不要测，你定。
8. **压缩包不含测试图和白模输入**：zip 只含 skill 文件夹（与改前一致）。测试证据在 `../test-T*`，上传仓库时要不要一并放进 `examples/` / `tests/`，你定。

## 3. 兼容性抽查（改脚本后，隔离目录重跑第二步）

未重新生成任何 AI 图。用改后的 `collage.py` 重跑已有 run 脚本，成图 md5 与改前一致：

| 文件 | md5 前 8 位 |
|---|---|
| T1 perspective-collage.png（有环境层） | `0aee9b00` |
| T1 perspective-collage-v-noenv.png | `44d94ef9` |
| T2 autumn-sunny-collage.png | `585269aa` |
| T2 autumn-sunny-collage-v-noenv.png | `22d49647` |
| T1d elevation-collage.png | `a74de412` |
| T1d section-collage.png | `f72e857a` |

`--view plan` / `--view axo` → `invalid choice`，exit 2，无输出文件。

## 4. T3-b 新结果

请求：「用这张透视图出一张平面图」。
结果：**PASS**。执行者按新版 SKILL.md 停止，说明平面不在范围，建议改用透视 / 立面 / 剖面；`collage.py --view plan` 拒绝；目录快照无新文件。
证据：`tests/evidence/test-T3/t3b-plan-response.md`；旧轴测条保留在 `tests/evidence/test-T3/t3b-response.md` 与 test-log 历史小节。

## 5. 改动文件清单

- `landscape-collage/SKILL.md`（重写）
- `landscape-collage/README.md`（重写）
- `.agents/skills/landscape-collage/scripts/collage.py`（删 `axo_warp`，改 help / 注释）
- `.agents/skills/landscape-collage/scripts/tilt.py`（节号注释）
- `landscape-collage/test-log.md`（T3-b 正式条 + Revision history）
- `tests/evidence/test-T3/t3b-plan-response.md` 及 plan 快照（skill 外）
- 本报告：`/workspace/collage-skill/audit-report.md`
