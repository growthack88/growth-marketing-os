#!/usr/bin/env bash
# Run every check in the repo: repo validation, Python tests, JS tests, script self-tests, link check.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== Repo validation (manifests, skills, paths, tools) =="
python3 scripts/validate_repo.py

echo; echo "== Python tests =="
python3 -m unittest discover -s tests -p "test_*.py"

echo; echo "== JS tests =="
if command -v node >/dev/null 2>&1; then
  node --test tests/js/*.test.mjs
else
  echo "node not found — skipped JS tests"
fi

echo; echo "== Script self-tests =="
for s in skills/*/scripts/*.py paths/weekly-growth-meeting/weekly.py; do
  python3 "$s" selftest >/dev/null && echo "  ✓ $s selftest"
done
python3 scripts/build_failed_index.py --check

echo; echo "== Links =="
python3 scripts/check_links.py
echo; echo "ALL CHECKS PASSED"
