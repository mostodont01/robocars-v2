#!/bin/bash
# full pipeline for one board: place -> DSN -> Freerouting -> SES + pours -> DRC
set -e
cd "$(dirname "$0")"; b=${1:-main}; PCB=$PWD/robocars-v2-$b.kicad_pcb
KPY="flatpak run --command=python3 org.kicad.KiCad"
$KPY gen_board.py $b
$KPY route.py export $PCB $PWD/out/$b.dsn
java -jar ~/.local/opt/freerouting/freerouting-2.6.0.jar -de $PWD/out/$b.dsn -do $PWD/out/$b.ses -mp ${PASSES:-60} 2>&1 \
  | grep -E "Auto-routing stage completed|neck_width|Optimization stage completed" | sed 's/.*INFO\|.*WARN//'
$KPY route.py import $PCB $PWD/out/$b.ses
flatpak run --command=kicad-cli org.kicad.KiCad pcb drc --format json --severity-all -o $PWD/out/drc-$b.json $PCB >/dev/null 2>&1 || true
python3 drc_summary.py out/drc-$b.json
