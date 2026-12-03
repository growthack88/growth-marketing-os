#!/usr/bin/env bash
# Install the /ads skill for Claude Code.
#
#   ./install.sh            copy into ~/.claude/skills/ads (a snapshot; re-run to update)
#   ./install.sh --link     symlink ~/.claude/skills/ads to this folder (one live copy, for the repo owner)
#   ./install.sh --project  copy into ./.claude/skills/ads of the current project
#   ./install.sh --dir PATH copy into PATH/ads
#
# A skill already named "ads" at the target is never deleted: it is moved to
# ~/.claude/skills-backup/ads-<timestamp>. Other tools that ship a skill called
# "ads" (marketingskills, claude-ads) should be installed as plugins so their
# command is namespaced; see references/sources.md.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="copy"
TARGET_ROOT="$HOME/.claude/skills"

while [ $# -gt 0 ]; do
  case "$1" in
    --link) MODE="link" ;;
    --project) TARGET_ROOT="$PWD/.claude/skills" ;;
    --dir) shift; TARGET_ROOT="${1:?--dir needs a path}" ;;
    -h|--help) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
  shift
done

command -v python3 >/dev/null || { echo "python3 is required (3.8+)" >&2; exit 1; }

TARGET="$TARGET_ROOT/ads"
mkdir -p "$TARGET_ROOT"

if [ -L "$TARGET" ]; then
  rm "$TARGET"
elif [ -e "$TARGET" ]; then
  BACKUP="$HOME/.claude/skills-backup/ads-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$(dirname "$BACKUP")"
  mv "$TARGET" "$BACKUP"
  echo "an existing 'ads' skill was moved to $BACKUP"
fi

if [ "$MODE" = "link" ]; then
  ln -s "$HERE" "$TARGET"
  echo "linked $TARGET -> $HERE"
else
  mkdir -p "$TARGET"
  cp -R "$HERE/SKILL.md" "$HERE/references" "$HERE/scripts" "$HERE/fixtures" "$HERE/tests" "$TARGET/"
  echo "copied to $TARGET"
fi

python3 "$TARGET/scripts/ads.py" --version
echo "client data will live in \${ADS_HOME:-$HOME/.ads}, outside any repo"
echo "start a new Claude Code session, then type: /ads connect"
