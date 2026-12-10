#!/usr/bin/env bash
# 澳门地域化试验 v2：第二步与 tests/evidence/test-T1/run-collage.sh 相同，只有路径、--weather after-rain -> overcast（与提示词 soft overcast 一致）、副标题 AFTER LIGHT RAIN -> OVERCAST、--protect 换成这张底图的人物矩形
cd "$(dirname "$0")/../../.."   # 仓库根目录
python3 .agents/skills/landscape-collage/scripts/collage.py \
  --base tests/evidence/trial-macau-v2/macau-v2-base.png --white examples/input/house-perspective-whitemodel.jpg --mask tests/evidence/trial-macau-v2/mask-auto.png \
  --view perspective --title "A HOUSE IN THE GARDEN" \
  --subtitle "TWO-STOREY COURTYARD HOUSE | SUMMER SOLSTICE / OVERCAST / AFTERNOON" \
  --season summer --weather overcast --density medium --seed 7 --tree-slots=-20,930 \
  --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|SHADED PATIO FOR REST@830,505@1150,575|PLANTED BOUNDARY WALL@650,650|PALM GROUP / SUMMER SHADE@215,300@300,150" \
  --ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --ground-tile 1.2 --wall-kind stucco --protect "775,420,75,100;850,405,50,90;1030,395,60,130;1145,440,50,80" --env-base-out tests/evidence/trial-macau-v2/macau-v2-env-base.png --out tests/evidence/trial-macau-v2/macau-v2-collage.png
