#!/usr/bin/env bash
# 澳门地域化试验：第二步命令与 tests/evidence/test-T1/run-collage.sh 完全相同，只有 --base/--mask/--out 路径换成 trial-macau
cd "$(dirname "$0")/../../.."   # 仓库根目录
python3 .agents/skills/landscape-collage/scripts/collage.py \
  --base tests/evidence/trial-macau/macau-base.png --white examples/input/house-perspective-whitemodel.jpg --mask tests/evidence/trial-macau/mask-auto.png \
  --view perspective --title "A HOUSE IN THE GARDEN" \
  --subtitle "TWO-STOREY COURTYARD HOUSE | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
  --season summer --weather after-rain --density medium --seed 7 --tree-slots=-20,930 \
  --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|SHADED PATIO FOR REST@830,505@1150,575|PLANTED BOUNDARY WALL@650,650|PALM GROUP / SUMMER SHADE@215,300@300,150" \
  --ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --ground-tile 1.2 --wall-kind stucco --protect "790,410,70,90;870,400,45,90;1030,415,70,140" --env-base-out tests/evidence/trial-macau/macau-env-base.png --out tests/evidence/trial-macau/macau-collage.png
