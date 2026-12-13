#!/bin/sh
# Copies the agents into your Claude Code agents folder. Existing files are kept.
set -e
lang="${1:-en}"
src="$(dirname "$0")/agents"; [ "$lang" = ko ] && src="$(dirname "$0")/ko/agents"
dst="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/agents"
mkdir -p "$dst"
for f in "$src"/*.md; do
  n="$(basename "$f")"
  if [ -e "$dst/$n" ]; then echo "skip (exists): $dst/$n"; else cp "$f" "$dst/$n"; echo "installed: $dst/$n"; fi
done
