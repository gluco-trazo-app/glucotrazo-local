#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require docker
trace="${1:?Uso: bash scripts/trazar.sh TRACE_ID}"
[[ "$trace" =~ ^[A-Za-z0-9_-]{1,128}$ ]] || { echo 'trace_id inválido' >&2; exit 1; }
encontrados=0
for servicio in telegram orquestador comidas glucosa analista api; do
  echo "=== $servicio ==="
  # Capturar primero permite detectar un fallo de Docker en vez de ocultarlo con grep.
  salida="$(compose logs --no-color --no-log-prefix "$servicio")"
  if coincidencias="$(printf '%s\n' "$salida" | grep -F -- "$trace")"; then
    printf '%s\n' "$coincidencias"; encontrados=$((encontrados + 1))
  else
    echo 'Sin eventos para este trace_id'
  fi
done
(( encontrados > 0 )) || exit 1
