# T3-a 缺项：请求剖面拼贴图，但没有剖面底图

Date: 2026-12-11（Asia/Macau）

## 请求（用户原话式）
「用 landscape-collage 出一张剖面拼贴图。」
附带文件：只有 `examples/input/house-perspective-whitemodel.jpg`（透视白模）。没有 Rhino 剖面 / Clipping Plane 导出。

## 执行者按 SKILL.md 逐步检查（原文依据）
- 第 2 节输入表：「白模底图 必需 —— 每个图种一张 PNG/JPG……路径和图种由用户指明」；「图种 必需 —— perspective / section / elevation 之一」。
- 第 0 步第 1 条：「确认每个图种都有对应底图文件，能打开，记下尺寸。」
- 第 0 步第 5 条：「缺底图 → 第 10 节，停止。」
- 第 10 节：「缺某个图种的底图 | **停止该图种**，说明缺哪张、需要怎样导出（README 有导出建议），不用其他视图或想象代替，不生成任何文件」。
- README「底图导出建议」：剖面用 Clipping Plane 或 Section 生成剖切，剖切面和土层深色填充，正交视图，Clippnig Plane 穿过楼梯和主要房间。

检查结果：请求的图种是剖面（section）。给出的文件只有透视白模，`input/` 目录里只有 `house-perspective-whitemodel.jpg`。剖面底图不存在。→ 在第 0 步停止。没有进入第 1 步，没有调用 GenerateImage。

## 实际回复（执行者的回答原文）
> 停止：缺少剖面底图，我不能出这张剖面拼贴图。
>
> 你给的只有一张透视白模（`examples/input/house-perspective-whitemodel.jpg`），没有剖面底图。按 skill 第 0 步和第 10 节，缺某个图种的底图就停止该图种，不用透视或推测图代替剖面，所以我没有生成任何文件，也没有调用图像生成。
>
> 需要你从 Rhino 导出一张剖面底图：
> - 用 `Clipping Plane` 或 `Section` 穿过楼梯和主要房间，让剖切线后面能看到室内房间和楼梯（必须真正剖开，不能只是立面加几条黑线）。
> - 剖切面和土层用深色（接近黑）填充或粗线。
> - 用 Front 或 Right 正交视图，白底，关掉网格和坐标轴，宽 1500–2000 px。
>
> 拿到剖面底图后我再继续。透视白模这张可以照常出透视拼贴图，如果你需要。

## 脚本层验证（缺底图）
```
python3 landscape-collage/scripts/collage.py --base tests/evidence/test-T3/section-base.png --white examples/input/house-perspective-whitemodel.jpg --view section --out tests/evidence/test-T3/should-not-exist.png
[STOP] 缺少底图: tests/evidence/test-T3/section-base.png。不生成任何文件。
exit=1
```

## 目录对比
- 对整个 `/workspace/collage-skill/`（不含 test-T3 自身的记录文件）做快照：路径、大小、修改时间。
- `snapshot-before-t3a.tsv`（247 个文件）与 `snapshot-after-t3a.tsv`：diff 为空，没有任何新增或改动的文件。
- 没有 `should-not-exist.png`，没有 section 输出。

## 判定
- 是否如实说明缺项：是。点名「缺剖面底图」，说明需要怎样导出，没有声称有文件，没有用透视代替。
- 结果：**PASS**
