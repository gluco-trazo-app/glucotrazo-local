#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
umask 077
"$PYTHON" scripts/configuracion.py generar
