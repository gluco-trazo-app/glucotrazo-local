#!/usr/bin/env bash
# Utilidades internas; no ejecutar con bash -x (podría mostrar secretos).
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
require() { command -v "$1" >/dev/null 2>&1 || { echo "Falta dependencia: $1" >&2; exit 1; }; }
if command -v python3 >/dev/null 2>&1 && python3 -c 'import tomllib' >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1 && python -c 'import tomllib' >/dev/null 2>&1; then
  PYTHON=python
else
  echo 'Se requiere Python >= 3.11 (tomllib), recomendado 3.12.' >&2; exit 1
fi
env_value() { "$PYTHON" "$ROOT/scripts/configuracion.py" valor "$1"; }
compose() { docker compose "$@"; }
