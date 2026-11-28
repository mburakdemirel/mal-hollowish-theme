#!/usr/bin/env bash
# Dev panel: starts the live preview and puts everything else one key away.
# Usage: ./dev.sh [port]   (default 8765)
exec python3 "$(dirname "$(readlink -f "$0")")/dev.py" "$@"
