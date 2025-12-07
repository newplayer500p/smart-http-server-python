#!/usr/bin/env bash

# Detect script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Find Python executable
if command -v python >/dev/null 2>&1; then
    PY=python
elif command -v python3 >/dev/null 2>&1; then
    PY=python3
elif command -v py >/dev/null 2>&1; then
    PY=py
else
    echo "ERROR: Python not found in PATH" >&2
    exit 1
fi

# defaults
PORT=""
DIR=""
FORCE_FLAG=""
BIND_LOCAL=""

# parse args - simple positional: port [dir] and flags
while [[ $# -gt 0 ]]; do
    case "$1" in
        -f|--force)
            FORCE_FLAG="--force-listing"
            shift
            ;;
        --bind-local)
            BIND_LOCAL="--bind-local"
            shift
            ;;
        --)
            shift
            break
            ;;
        -*)
            # unknown option - forward as-is
            if [[ -z "$PORT" ]]; then PORT="$1"; else DIR="$1"; fi
            shift
            ;;
        *)
            if [[ -z "$PORT" ]]; then
                PORT="$1"
            elif [[ -z "$DIR" ]]; then
                DIR="$1"
            else
                # ignore extras
                :
            fi
            shift
            ;;
    esac
done

# If first positional is not numeric, treat it as DIR and use default port
if [[ -z "$PORT" ]]; then
    PORT=5000
else
    if ! [[ "$PORT" =~ ^[0-9]+$ ]]; then
        DIR="$PORT"
        PORT=5000
    fi
fi

# Build command
CMD=("$PY" "$SCRIPT_DIR/server.py" "$PORT")
[[ -n "$DIR" ]] && CMD+=("--dir" "$DIR")
[[ -n "$FORCE_FLAG" ]] && CMD+=("$FORCE_FLAG")
[[ -n "$BIND_LOCAL" ]] && CMD+=("$BIND_LOCAL")

# Exec the server
exec "${CMD[@]}"