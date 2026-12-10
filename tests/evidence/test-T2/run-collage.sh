#!/usr/bin/env bash
# T2 第二步实际命令：与 T1 相同，只有 --weather after-rain -> clear、--season summer -> autumn，副标题、PALM 小字改成秋
# v2：skill 已加 autumn（植物绿 → 锈红 / 琥珀 / 枯黄的确定性色相映射），--season autumn
cd "$(dirname "$0")/../../.."   # 仓库根目录
python3 .agents/skills/landscape-collage/scripts/collage.py \
  --base tests/evidence/test-T2/base-pasteback.png --white examples/input/house-perspective-whitemodel.jpg --mask tests/evidence/test-T2/mask-auto.png \
  --view perspective --title "A HOUSE IN THE GARDEN" \
  --subtitle "TWO-STOREY COURTYARD HOUSE | AUTUMN / CLEAR SUNNY / AFTERNOON" \
  --season autumn --weather clear --density medium --seed 7 --tree-slots=-20,930 \
  --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|SHADED PATIO FOR REST@830,505@1150,575|PLANTED BOUNDARY WALL@650,650|PALM GROUP / AUTUMN LIGHT@215,300@300,150" \
  --ground-quad "168,772;1487,615;1487,725;59,948" --ground-size 14,6 --ground-tile 1.2 --wall-kind stucco --protect "520,495,60,90;805,450,115,100" --env-base-out tests/evidence/test-T2/perspective-env-base.png --out tests/evidence/test-T2/perspective-autumn-sunny-collage.png
