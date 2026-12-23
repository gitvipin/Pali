#!/bin/sh
set -eu

CDPATH= cd -- "$(dirname -- "$0")"
exec python -I tools/release.py "$@"
