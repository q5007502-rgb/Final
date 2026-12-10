#!/usr/bin/env bash
# T1 第二步的实际调用命令（可复跑，结果逐像素相同）
cd "$(dirname "$0")/../../.."   # 仓库根目录
python3 .agents/skills/landscape-collage/scripts/collage.py \
  --base tests/evidence/test-T1/base-pasteback.png --white examples/input/house-perspective-whitemodel.jpg --mask tests/evidence/test-T1/mask-auto.png \
  --view perspective --title "A HOUSE IN THE GARDEN" \
  --subtitle "TWO-STOREY COURTYARD HOUSE | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
  --season summer --weather after-rain --density medium --seed 7 --tree-slots=-20,930 \
  --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|SHADED PATIO FOR REST@830,505@1150,575|PLANTED BOUNDARY WALL@650,650|PALM GROUP / SUMMER SHADE@215,300@300,150" \
  --no-env --out tests/evidence/test-T1/perspective-collage-v-noenv.png
