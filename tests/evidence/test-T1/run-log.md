# T1 执行记录（2026-12-10，Asia/Macau）

输入：`examples/input/house-perspective-whitemodel.jpg`（1500×847，原稿未改动）
条件：透视；夏至 / 雨后微湿 / 下午；密度 medium；seed 7

## 第一步 AI 底图（GenerateImage，只生成 1 次，未做纠正重试）
- 参考图：只有白模这一张；比例 16:9
- 原生输出：1280×720 → `base-ai-raw.jpg`
- 提示词（原文）：
  Edit the reference image only lightly. Keep the exact same camera, framing, crop, perspective and every building, wall, gate, car, palm and furniture in exactly the same position and size; do not redraw or move any architecture. Apply soft light materials: pale warm grey plaster walls, light beige paving, muted sage green on palms and planters, calm summer afternoon after light rain with soft diffused light. Keep background pure white. Add 4 small semi-realistic people at correct scale (about 1.7 m, slightly shorter than the door height): one person sitting on the patio bench in the front porch area, one person standing near the patio chairs, one person walking on the paved inner courtyard inside the boundary wall near the car, one child standing in the courtyard. All people must stand inside the boundary wall on the ground, none outside the wall, none blocking the entrance doors. Low saturation, quiet, no text.

## 第一步后处理（确定性）
```
python3 landscape-collage/scripts/verify.py register examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T1/base-ai-raw.jpg tests/evidence/test-T1/base-ai-registered.png
#  -> native 1280x720, resized 1500x847, global shift [7,4] px, affine [1.0044,0.0009,-4.44,-0.0007,1.0179,-9.05]
python3 -c "...verify.auto_mask(白模) -> tests/evidence/test-T1/mask-auto.png"   # 掩膜占画面 68.8%
python3 landscape-collage/scripts/verify.py pasteback examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T1/base-ai-registered.png tests/evidence/test-T1/base-pasteback.png --mask tests/evidence/test-T1/mask-auto.png
python3 landscape-collage/scripts/verify.py check examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T1/base-pasteback.png --mask tests/evidence/test-T1/mask-auto.png --overlay tests/evidence/test-T1/edge-overlay-step1.png
#  -> check-step1.json
```

## 第二步 确定性拼贴
`bash tests/evidence/test-T1/run-collage.sh`（命令见该文件）→ `perspective-collage.png` + `perspective-collage-report.json`
复跑两次 md5 相同：44d94ef9263c7eeed3789de1749afe1d

## 验收
```
python3 landscape-collage/scripts/verify.py check examples/input/house-perspective-whitemodel.jpg tests/evidence/test-T1/perspective-collage.png --mask tests/evidence/test-T1/mask-auto.png --overlay tests/evidence/test-T1/edge-overlay.png --compare tests/evidence/test-T1/compare.jpg
#  -> check-final.json
```

## 环境层重跑（2026-12-10 晚）
AI 底图不变。`bash tests/evidence/test-T1/run-collage.sh` 现在默认带环境层（天空 / 地面 / 墙面）：`--ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --protect "535,468,50,105;795,466,50,72;868,415,42,108;960,425,45,105"`。旧版 `run-collage-noenv.sh`（`--no-env`）逐像素复现旧成图（md5 44d94ef9…，保存为 perspective-collage-v-noenv.png）。验收：`verify.py envcheck`，结果 env-check.json。
