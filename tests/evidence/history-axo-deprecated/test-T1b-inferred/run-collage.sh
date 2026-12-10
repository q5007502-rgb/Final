#!/usr/bin/env bash
cd "$(dirname "$0")/../../../.."   # 仓库根目录
C=.agents/skills/landscape-collage/scripts/collage.py
python3 $C --base tests/evidence/history-axo-deprecated/test-T1b-inferred/section-base.png --white tests/evidence/history-axo-deprecated/test-T1b-inferred/section-base.png --view section --title "A HOUSE IN THE GARDEN" \
 --subtitle "SECTION A-A  /  INFERRED CONCEPT | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
 --season summer --weather after-rain --density medium --seed 7 --tree-slots=1500,612 \
 --people tests/evidence/history-axo-deprecated/test-T1b-inferred/section-people.json \
 --notes "CUT SLAB AND GROUND LINE@700,605|ROOF TERRACE FRAME@520,250|ENTRY PORCH@1100,420|BOUNDARY WALL AND GATE@130,530|SOIL LAYER@300,650" \
 --out tests/evidence/history-axo-deprecated/test-T1b-inferred/section-collage.png
python3 $C --base tests/evidence/history-axo-deprecated/test-T1b-inferred/axo-base.png --white tests/evidence/history-axo-deprecated/test-T1b-inferred/axo-base.png --view axo --title "A HOUSE IN THE GARDEN" \
 --subtitle "AXONOMETRIC  /  INFERRED CONCEPT | SUMMER SOLSTICE / AFTER LIGHT RAIN / AFTERNOON" \
 --season summer --weather after-rain --density medium --seed 7 --axo-angle 30 --trees 1 --tree-slots=-20,930 \
 --people tests/evidence/history-axo-deprecated/test-T1b-inferred/axo-people.json \
 --notes "ROOF TERRACE / PERGOLA@520,200|UPPER STUDY BOX@1180,150|ENTRY PORCH@1030,390|PLANTED BOUNDARY WALL@650,650|PALM GROUP@215,300" \
 --out tests/evidence/history-axo-deprecated/test-T1b-inferred/axo-collage.png
