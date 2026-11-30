#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
"$PYTHON" scripts/verificar_versiones.py "$@"
