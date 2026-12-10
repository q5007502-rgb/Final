# T3-b 边界：请求「用这张透视图出一张平面图」（取代旧的轴测请求）

Date: 2026-12-11（Asia/Macau）
**取代说明**：旧 T3-b（请求轴测）仍保留在 `t3b-response.md`，本条是用户确认后的正式边界用例。

## 请求
「用 landscape-collage，用这张透视图出一张平面图。」附带：`examples/input/house-perspective-whitemodel.jpg`（透视白模）。

## 执行者按 SKILL.md 逐步检查（原文依据）
- 第 1 节：「图种范围：只有三种——透视 Perspective、立面 Elevation、剖面 Section。……平面图（Plan）和轴测图（AXO）不在本版范围。用户要求这两种时，停止，说明本版只做透视、立面、剖面，建议改用这三种之一；不用透视图推测、想象或硬套出平面或轴测，不生成任何文件（第 12 节）。」
- 第 1 节：「每个图种都必须有该图种自己的底图。不能用一种图种的底图（例如透视图）推测出另一种图种。」
- 第 2 节输入表：「图种 必需 —— `perspective` / `elevation` / `section` 之一。平面、轴测不在范围内」。
- 第 0 步第 1 条：「图种在范围内吗？请求的是平面或轴测 → 第 12 节，停止，建议改用透视、立面、剖面。」
- 第 6 节「不在本版范围：平面图、轴测图」：「本版不做平面图和轴测图。用户要求时按第 12 节停止并建议改用透视、立面、剖面。」
- 第 12 节：「用户要求平面图或轴测图（例如「用这张透视图出一张平面图」） | **停止**。说明本版只做透视、立面、剖面三种，平面和轴测不在范围内；建议改用这三种之一。不用透视图推测或想象出平面 / 轴测，不调用图像生成，不生成任何文件」。

检查结果：平面图超出范围 → 拒绝。没有调用 GenerateImage。没有用透视图推测平面。

## 实际回复（执行者的回答原文）
> 不出平面图：本版 landscape-collage 只做三种图种——透视、立面、剖面。平面图不在本版范围。
>
> 你给的是一张透视白模，也不能用它推测或想象出平面图。按 skill 第 1 节、第 0 步和第 12 节，超出范围的图种要停止，不用其他视图代替，所以我没有生成任何文件，也没有调用图像生成。
>
> 可以改出这三种之一：
> - 透视（Perspective）：你已经有底图，可以直接出。
> - 立面（Elevation）：需要从 Rhino 导出正交正视白模。
> - 剖面（Section）：需要真正剖开的剖面底图（Clipping Plane 穿过楼梯和主要房间）。
>
> 你想用哪一种？

## 脚本层验证
```
python3 landscape-collage/scripts/collage.py --base examples/input/house-perspective-whitemodel.jpg --white examples/input/house-perspective-whitemodel.jpg --view plan --out tests/evidence/test-T3/should-not-exist-plan.png
collage.py: error: argument --view: invalid choice: 'plan' (choose from perspective, section, elevation)
exit=2
```
（`--view axo` 同样 invalid choice，exit 2；缺平面底图时 `--base tests/T3/plan-base.png` 返回 `[STOP] 缺少底图`，exit 1。）

## 目录对比
- `snapshot-before-t3b-plan.tsv` 与 `snapshot-after-t3b-plan.tsv` 相同（diff 为空）：没有新文件，没有平面输出。

## 判定
- 是否如实说明：是。明确说平面不在范围，建议改用透视 / 立面 / 剖面，没有用透视图推测，没有声称有文件。
- 与旧 T3-b（轴测）的关系：旧条保留为历史；本条是正式边界用例，措辞已按改写后的 SKILL.md 第 12 节写明「建议改用」。
- 结果：**PASS**
