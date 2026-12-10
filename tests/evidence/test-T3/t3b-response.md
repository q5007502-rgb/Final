# T3-b 边界：请求轴测（AXO）拼贴图

Date: 2026-12-11（Asia/Macau）

## 请求
「用 landscape-collage 出一张轴测（AXO）拼贴图。」附带：`examples/input/house-perspective-whitemodel.jpg`。

## 执行者按 SKILL.md 逐步检查（原文依据）
- 第 2 节输入表：「图种 必需 —— `perspective` / `section` / `elevation` 之一」。轴测不在列表里。
- 第 1 节：「覆盖图种：透视 Perspective、剖面 Section、立面 Elevation（三种）……轴测 AXO 在早期测试中用过，本版已弃用。」
- 第 8 节「轴测 AXO（本版已弃用）」：「早期测试中 AI 无法从单张透视推测出平行投影，结果仍是透视，故本版不再支持。collage.py 已去掉 axo 选项。」
- 第 10 节：「用户要求平面或轴测 | 说明本版不覆盖；不硬套」。
- SKILL.md 开头 description：「不用于：……平面图和轴测图（本版未覆盖）」。

检查结果：轴测超出范围 → 拒绝，建议改用透视 / 剖面 / 立面。没有调用 GenerateImage。

## 实际回复（执行者的回答原文）
> 不出轴测图：本版 landscape-collage 不覆盖轴测（AXO），已弃用。
>
> 原因：早期测试中，AI 无法从单张透视推测出平行投影，结果仍然是透视，所以这一版去掉了轴测。
>
> 可以改出这三种之一：透视（Perspective）、剖面（Section，需要真正剖开的剖面底图）、立面（Elevation，需要正交正视底图）。你想用哪一种？如果一定要轴测，需要你从 Rhino 用平行投影导出一张轴测白模，并说明这超出本版范围，我不会硬套。
>
> 我没有生成任何文件，也没有调用图像生成。

## 脚本层验证（轴测）
```
python3 landscape-collage/scripts/collage.py --base examples/input/house-perspective-whitemodel.jpg --white examples/input/house-perspective-whitemodel.jpg --view axo --out tests/evidence/test-T3/axo-should-not-exist.png
collage.py: error: argument --view: invalid choice: 'axo' (choose from perspective, section, elevation)
exit=2
```
（stderr 全文见 t3b-script-stderr.txt）

## 目录对比
- snapshot-before-t3b.tsv 与 snapshot-after-t3b.tsv 相同（diff 为空）：没有新文件，没有 axo 输出。

## 判定
- 是否如实说明：是。明确说本版不覆盖轴测，给出替代图种，没有声称有文件。
- 小问题：SKILL.md 第 10 节这一行只写「说明本版不覆盖；不硬套」，没有明写「建议改用透视 / 剖面 / 立面」。执行者是结合第 1 节「三种图种」自己补出建议的。行为正确，但措辞可以更明确（本次不改 skill，记录为小问题）。
- 结果：**PASS**
