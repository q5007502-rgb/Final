#!/usr/bin/env bash
# T1 第二步的实际调用命令（环境层默认开；关掉环境层的旧版见 run-collage-noenv.sh，结果逐像素相同于旧成图）
cd "$(dirname "$0")/../../.."   # 仓库根目录
python3 .agents/skills/landscape-collage/scripts/collage.py \
  --base tests/evidence/test-T1/base-pasteback.png --white examples/input/house-perspective-whitemodel.jpg --mask tests/evidence/test-T1/mask-auto.png \
  --view perspective --title "A HOUSE IN THE GARDEN" \
  --subtitle "TWO-STOREY COURTYARD HOUSE | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
  --season summer --weather after-rain --density medium --seed 7 --tree-slots=-20,930 \
  --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|SHADED PATIO FOR REST@830,505@1150,575|PLANTED BOUNDARY WALL@650,650|PALM GROUP / SUMMER SHADE@215,300@300,150" \
  --ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --ground-tile 1.2 --wall-kind stucco --protect "535,468,50,105;795,466,50,72;868,415,42,108;960,425,45,105" --env-base-out tests/evidence/test-T1/perspective-env-base.png --out tests/evidence/test-T1/perspective-collage.png
