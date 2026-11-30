#!/usr/bin/env bash
# Path 1 «المبيعات نزلت ليه؟» — one command: measurement QA first, then the decomposition.
# Usage:  bash run.sh                       (demo data, default periods)
#         PERIOD_A=2026-09-01:2026-09-14 PERIOD_B=2026-09-15:2026-09-28 bash run.sh
# Needs only Python 3. Writes outputs/report.md.
set -euo pipefail
cd "$(dirname "$0")"
PERIOD_A="${PERIOD_A:-2026-10-01:2026-10-14}"
PERIOD_B="${PERIOD_B:-2026-10-15:2026-10-28}"
mkdir -p outputs
python3 ../../skills/analytics-measurement/scripts/measure.py report \
  --orders data/orders.csv \
  --traffic data/traffic.csv \
  --spend data/channel_spend.csv \
  --period-a "$PERIOD_A" \
  --period-b "$PERIOD_B" \
  --out outputs/report.md > /dev/null
echo "Wrote $(pwd)/outputs/report.md"
