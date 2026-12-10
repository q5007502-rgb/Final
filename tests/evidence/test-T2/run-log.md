# T2 执行记录（2026-12-10，Asia/Macau）
输入：`examples/input/house-perspective-whitemodel.jpg`（1500×847，原稿未改）
条件：透视；秋 / 晴天 / 下午（T1：夏至 / 雨后微湿 / 下午）；密度 medium；seed 7（同 T1）

## 第一步 AI 底图（GenerateImage 1 次，未重试）
参考图：白模；16:9；原生 1280×720 → base-ai-raw.jpg。提示词（与 T1 相比，只改了季节天气句和衣着）：
Edit the reference image only lightly. Keep the exact same camera, framing, crop, perspective and every building, wall, gate, car, palm and furniture in exactly the same position and size; do not redraw or move any architecture. Apply soft light materials: pale warm grey plaster walls, light beige paving, muted autumn tones on palms and planters (dry golden-yellow and ochre fronds mixed with some sage green, muted not saturated), clear sunny autumn afternoon with dry paving and gentle defined sun shadows on the ground and under the eaves. Keep background pure white. Add 4 small semi-realistic people at correct scale (about 1.7 m, slightly shorter than the door height), in light autumn clothing: one person sitting on the patio bench in the front porch area, one person standing near the patio chairs, one person walking on the paved inner courtyard inside the boundary wall near the car, one child standing in the courtyard. All people must stand inside the boundary wall on the ground, none outside the wall, none blocking the entrance doors. Low saturation, quiet, no text.
结果：只画出 3 个人。

## 确定性后处理
```
python3 landscape-collage/scripts/verify.py register examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/base-ai-raw.jpg tests/evidence/test-T2/base-ai-registered.png
#  -> global shift [2,13], affine [1.0081,-0.0051,2.0703,-0.0001,1.0215,-18.205]
cp tests/evidence/test-T1/mask-auto.png tests/evidence/test-T2/mask-auto.png     # 同一白模，同一掩膜
python3 landscape-collage/scripts/verify.py pasteback examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/base-ai-registered.png tests/evidence/test-T2/base-pasteback.png --mask tests/evidence/test-T2/mask-auto.png
python3 landscape-collage/scripts/verify.py check examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/base-pasteback.png --mask tests/evidence/test-T2/mask-auto.png --overlay tests/evidence/test-T2/edge-overlay-step1.png   # check-step1.json
python3 landscape-collage/scripts/verify.py separate tests/evidence/test-T2/base-pasteback.png --mask tests/evidence/test-T2/mask-auto.png   # separate-base.json
bash tests/evidence/test-T2/run-collage.sh          # 第二步
python3 landscape-collage/scripts/verify.py check examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/perspective-autumn-sunny-collage.png --mask tests/evidence/test-T2/mask-auto.png --overlay tests/evidence/test-T2/edge-overlay.png --compare tests/evidence/test-T2/compare.jpg   # check-final.json
python3 tests/evidence/test-T2/tilt.py              # tilt.json
```
perspective-autumn-sunny-base.png = base-pasteback.png 的副本。compare-T1-T2.jpg 由 PIL 另行拼成（T1 / T2 并排，白底）。

## v2（2026-12-10 晚）：skill 加 autumn 后重跑第二步
AI 底图沿用 v1（没有重新生成）。v1 成图、report、check、compare 保留为 `*-v1-summerlayer.*`。
```
bash tests/evidence/test-T2/run-collage.sh            # --season autumn --weather clear，seed 7，其他参数同 T1；md5 22d4964781cd11b7824168b59cb3c065（复跑两次相同）
python3 landscape-collage/scripts/verify.py check examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/perspective-autumn-sunny-collage.png --mask tests/evidence/test-T2/mask-auto.png --overlay tests/evidence/test-T2/edge-overlay.png --compare tests/evidence/test-T2/compare.jpg
python3 landscape-collage/scripts/verify.py separate tests/evidence/test-T2/base-pasteback.png --mask tests/evidence/test-T2/mask-auto.png
python3 landscape-collage/scripts/tilt.py --mode ref --ref examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T2/base-pasteback.png tests/evidence/test-T2/perspective-autumn-sunny-collage.png --json tests/evidence/test-T2/tilt.json
python3 landscape-collage/scripts/verify.py vegetation tests/evidence/test-T2/perspective-autumn-sunny-collage.png --season autumn --report tests/evidence/test-T2/perspective-autumn-sunny-collage-report.json --base tests/evidence/test-T2/base-pasteback.png
```

## v3：环境层重跑（2026-12-10 晚）
AI 底图和 v2 相同。`bash tests/evidence/test-T2/run-collage.sh` 默认带环境层，地面矩形同 T1，`--protect "520,495,60,90;805,450,115,100"`。旧版（v2，无环境层）保存为 perspective-autumn-sunny-collage-v-noenv.png（md5 22d49647…，`run-collage-noenv.sh --no-env` 复现）。验收结果 env-check.json、vegetation-check.json、check-final.json。
