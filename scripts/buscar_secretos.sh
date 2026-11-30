#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require git
"$PYTHON" scripts/buscar_secretos.py "$@"
