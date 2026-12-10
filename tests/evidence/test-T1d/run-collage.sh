#!/usr/bin/env bash
# T1d：AI 推测的立面和真剖开剖面（已渲染）→ 拼贴。标题和条件与透视 T1 统一
cd "$(dirname "$0")/../../.."   # 仓库根目录
C=.agents/skills/landscape-collage/scripts/collage.py
python3 $C --base tests/evidence/test-T1d/elevation-base.png --mask tests/evidence/test-T1d/elevation-mask-auto.png --view elevation --title "A HOUSE IN THE GARDEN" \
 --subtitle "FRONT ELEVATION  /  INFERRED CONCEPT | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
 --season summer --weather after-rain --density medium --seed 7 --ground-y 706 --tree-slots=1475,706 --env-base-out tests/evidence/test-T1d/elevation-env-base.png \
 --people tests/evidence/test-T1d/elevation-people.json \
 --notes "ROOF TERRACE FRAME@560,240|UPPER GRILLE BOX@1230,200|ENTRY PORCH@1120,450|SLIDING GATE@240,600|PLANTED BOUNDARY WALL@730,620|PALM GROUP@260,300" \
 --out tests/evidence/test-T1d/elevation-collage.png
python3 $C --base tests/evidence/test-T1d/section-base.png --mask tests/evidence/test-T1d/section-mask-auto.png --view section --title "A HOUSE IN THE GARDEN" \
 --subtitle "SECTION A-A  /  INFERRED CONCEPT | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
 --season summer --weather after-rain --density medium --seed 7 --ground-y 640 --env-base-out tests/evidence/test-T1d/section-env-base.png \
 --people tests/evidence/test-T1d/section-people.json \
 --notes "CUT ROOF SLAB@1000,222@1330,150|FIRST FLOOR BEDROOM@1150,360@1330,300|STAIR TO FIRST FLOOR@800,500@560,720|LIVING ROOM@640,560@330,720|KITCHEN@1180,560@1330,720|SOIL LAYER@300,665@60,760" \
 --out tests/evidence/test-T1d/section-collage.png
