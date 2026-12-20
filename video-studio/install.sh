#!/usr/bin/env bash
# Install the video-studio skill for Claude Code, Codex CLI and OpenCode.
#   bash install.sh --all | --claude | --codex | --opencode [--project <dir>] [--link]
# --project installs into <dir>/.claude/skills (Claude/OpenCode) and <dir>/.agents/skills (Codex/OpenCode) instead of $HOME.
# --link symlinks instead of copying (handy while developing).
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
NAME=video-studio
DO_CLAUDE=0; DO_CODEX=0; DO_OPEN=0; PROJECT=""; LINK=0
while [ $# -gt 0 ]; do case "$1" in
  --all) DO_CLAUDE=1; DO_CODEX=1; DO_OPEN=1;; --claude) DO_CLAUDE=1;; --codex) DO_CODEX=1;; --opencode) DO_OPEN=1;;
  --project) PROJECT="$2"; shift;; --link) LINK=1;; -h|--help) sed -n 2,6p "$0"; exit 0;; *) echo "unknown $1"; exit 1;; esac; shift; done
[ $((DO_CLAUDE+DO_CODEX+DO_OPEN)) -eq 0 ] && { DO_CLAUDE=1; DO_CODEX=1; DO_OPEN=1; }
put() { # dest dir
  local d="$1/$NAME"; mkdir -p "$1"; rm -rf "$d"
  if [ $LINK -eq 1 ]; then ln -s "$SRC" "$d"; else cp -R "$SRC" "$d"; rm -f "$d/install.sh.bak"; fi
  echo "installed -> $d"
}
base="${PROJECT:-$HOME}"
if [ $DO_CLAUDE -eq 1 ]; then
  put "$base/.claude/skills"
  mkdir -p "$base/.claude/agents"; cp "$SRC"/agents/*.md "$base/.claude/agents/" && echo "sub-agents -> $base/.claude/agents"
fi
if [ $DO_CODEX -eq 1 ]; then
  put "$base/.agents/skills"            # current Codex location; older builds: also ~/.codex/skills
  [ -z "$PROJECT" ] && [ -d "$HOME/.codex" ] && put "$HOME/.codex/skills"
fi
if [ $DO_OPEN -eq 1 ]; then
  if [ -n "$PROJECT" ]; then put "$PROJECT/.opencode/skills"; else put "$HOME/.config/opencode/skills"; fi
fi
python3 "$SRC/scripts/doctor.py" || true
echo; echo "Restart the agent (or start a new session). Try: \"use video-studio to make a 30s stickman fight for shorts\"."
