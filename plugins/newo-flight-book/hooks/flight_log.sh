#!/bin/sh
# Starts flight_log.py only for a Flight Book project. Everywhere else it ends at once and says nothing.
[ "$NEWO_FLIGHT_BOOK_HOOKS" = "off" ] && exit 0
input=$(cat)
build=""
for file in build.json projects/*/build.json work/*/build.json; do [ -f "$file" ] && build=yes; done
case "$input" in
  *nfb-*|*"Implementation Log"*) ;;
  *) session=$(printf '%s' "$input" | grep -o '"session_id" *: *"[A-Za-z0-9_-]*"' | head -n 1 | sed 's/"$//; s/.*"//')
     [ -n "$build" ] || [ -f "$CLAUDE_PLUGIN_DATA/flight-log/$session.txt" ] || grep -qs "This project has a Newo Flight Book" AGENTS.md CLAUDE.md || exit 0 ;;
esac
for python in python3 python; do
  if command -v "$python" >/dev/null 2>&1; then
    printf '%s' "$input" | "$python" "$(dirname "$0")/flight_log.py" 2>/dev/null
    exit 0
  fi
done
exit 0
