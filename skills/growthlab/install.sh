#!/usr/bin/env bash
# Install the GrowthLab skill into any agent that reads SKILL.md folders.
#
#   ./install.sh                 → Claude Code, personal (~/.claude/skills)
#   ./install.sh --project       → Claude Code, this project only (./.claude/skills)
#   ./install.sh --dir PATH      → any other skills folder (Codex, Gemini CLI, Cursor, OpenCode, your own agent)
#   ./install.sh --zip           → build growthlab.zip to upload in the Claude app or a ChatGPT workspace
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

target="$HOME/.claude/skills"
mode="copy"
case "${1:-}" in
  "" ) ;;
  --project ) target="$(pwd)/.claude/skills" ;;
  --dir ) target="${2:?usage: ./install.sh --dir PATH}" ;;
  --zip ) mode="zip" ;;
  -h|--help ) sed -n '2,8p' "$0"; exit 0 ;;
  * ) echo "Unknown option: $1 (try --help)"; exit 1 ;;
esac

if [ "$mode" = "zip" ]; then
  # claude.ai accepts descriptions up to 200 characters; Claude Code and the API
  # accept 1,024. The zip carries a short description, the folder keeps the long one.
  out="$(pwd)/growthlab.zip"
  tmp="$(mktemp -d)"
  cp -R "$HERE" "$tmp/growthlab"
  rm -f "$tmp/growthlab/install.sh" "$tmp/growthlab/README.md"
  python3 - "$tmp/growthlab/SKILL.md" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
short = ("Launch & growth simulation lab: synthetic personas from your research, one-factor A/B, "
         "objections with sources, real-market experiment plan. No forecasts. محاكاة إطلاق")
assert len(short) <= 200, len(short)
text = re.sub(r"description: >\n(?:  .*\n)+", f"description: \"{short}\"\n", text, count=1)
open(path, "w", encoding="utf-8").write(text)
PY
  rm -f "$out"
  (cd "$tmp" && zip -qr "$out" growthlab -x "*/.DS_Store")
  rm -rf "$tmp"
  echo "Built $out — upload it in the Claude app: Customize → Skills → + → Create skill → Upload a skill"
  echo "(turn on Settings → Capabilities → Code execution first)."
  exit 0
fi

mkdir -p "$target"
rm -rf "${target:?}/growthlab"
cp -R "$HERE" "$target/growthlab"
rm -f "$target/growthlab/install.sh"
echo "  ✓ growthlab → $target/growthlab"
echo
echo "Done. Start a new session and type:  /growthlab start   (or just ask: \"simulate my launch\" / \"جرّب إطلاق منتجي\")"
