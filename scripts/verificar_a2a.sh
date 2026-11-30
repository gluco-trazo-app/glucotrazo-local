#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require docker
umask 077
mkdir -p evidencias/local
salida="$(mktemp)"
trap 'rm -f -- "$salida"' EXIT
estado=0
compose exec -T orquestador python - < scripts/verificar_a2a.py > "$salida" || estado=1
"$PYTHON" - "$salida" <<'PY'
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
filas = []
entorno = os.environ.get('ENTORNO_EVIDENCIAS', 'LOCAL')
if entorno not in {'LOCAL', 'LOCAL-FALSOS'}:
    raise SystemExit('ENTORNO_EVIDENCIAS debe ser LOCAL o LOCAL-FALSOS')
for linea in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines():
    try:
        r = json.loads(linea)
    except ValueError:
        continue  # El contenedor puede emitir logs: no persistir texto arbitrario.
    if not isinstance(r, dict) or not {'servicio','caso','esperado','obtenido','ok'} <= r.keys():
        continue
    filas.append(r)
if len(filas) != 12:
    raise SystemExit('Verificación incompleta: se esperaban doce resultados A2A')
with Path('evidencias/EVIDENCIAS.md').open('a', encoding='utf-8') as archivo:
    for r in filas:
        linea = f"| {entorno} · {datetime.now(timezone.utc).isoformat()} | A2A {r['servicio']}: {r['caso']} | {r['esperado']} | {r['obtenido']} | {'OK' if r['ok'] else 'FALLO'} |\n"
        archivo.write(linea)
        print(linea.strip())
if not all(r['ok'] for r in filas):
    raise SystemExit(1)
PY
exit "$estado"
