#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require curl
require jq
umask 077
API="${API_PUBLICA:-http://localhost:8000/api/v1}"
[[ "$API" =~ ^https?:// ]] || { echo 'API_PUBLICA debe ser URL HTTP(S)' >&2; exit 1; }
tmp="$(mktemp -d)"
trap 'rm -f -- "$tmp"/*; rmdir -- "$tmp"' EXIT
OUT="$tmp/respuesta.json"
EVIDENCIAS="${EVIDENCIAS:-$ROOT/evidencias/EVIDENCIAS.md}"
mkdir -p -- "$(dirname -- "$EVIDENCIAS")"
[[ -f "$EVIDENCIAS" ]] || printf '| Entorno y fecha | Solicitud | Resultado esperado | Resultado obtenido | Observaciones |\n|---|---|---|---|---|\n' > "$EVIDENCIAS"
fallos=0
fecha="$(TZ=America/Santiago date '+%Y-%m-%d %H:%M:%S %Z')"
hoy="$(TZ=America/Santiago date +%F)"

request() {
  local metodo="$1" ruta="$2" token="${3:-}" body="${4:-}"
  local args=(--silent --show-error --connect-timeout 5 --max-time 30 --request "$metodo" --output "$OUT" --write-out '%{http_code}')
  if [[ -n "$body" ]]; then args+=(--header 'Content-Type: application/json' --data-binary "@$body"); fi
  # El Bearer viaja por stdin, no como argumento visible de curl.
  if ! CODE="$(printf 'header = "Authorization: Bearer %s"\n' "$token" | curl --config - "${args[@]}" "${API%/}$ruta")"; then CODE=000; fi
}
check() {
  local caso="$1" esperado="$2" nota="${3:-Sin datos personales ni credenciales}"
  if [[ "$CODE" == "$esperado" ]]; then estado=OK; else estado=FALLO; fallos=$((fallos + 1)); fi
  printf '| LOCAL · %s | %s | %s | %s | %s · %s |\n' "$fecha" "$caso" "$esperado" "$CODE" "$estado" "$nota" >> "$EVIDENCIAS"
  printf '%s: %s (esperado %s, obtenido %s)\n' "$estado" "$caso" "$esperado" "$CODE"
}
payload_login() {
  "$PYTHON" - "$1" > "$tmp/login.json" <<'PY'
import json, sys
from scripts.configuracion import leer, ROOT
env = leer(ROOT / '.env')
admin = sys.argv[1] == 'admin'
print(json.dumps({'email': env.get('ADMIN_EMAIL', 'admin@ejemplo.cl') if admin else 'carolina@ejemplo.cl', 'password': env['ADMIN_PASSWORD' if admin else 'SEED_PASSWORD']}))
PY
}
request GET /health
check 'GET /health público' 200
request GET "/dias/$hoy"
check 'GET /dias sin token' 401
request GET /users
check 'GET /users sin token' 401
printf '{}' > "$tmp/vacio.json"
request POST /comidas '' "$tmp/vacio.json"
check 'POST /comidas sin token' 401
request GET "/dias/$hoy" token-invalido-de-prueba
check 'GET /dias token desconocido' 401

payload_login usuario
request POST /auth/login '' "$tmp/login.json"
check 'Login usuario ficticio' 200
if [[ "$CODE" != 200 ]]; then echo 'No es posible continuar: carga los datos ficticios.' >&2; exit 1; fi
USER_TOKEN="$(jq -er '.access_token' "$OUT")"
USER_ID="$(jq -er '.usuario.id' "$OUT")"
request GET "/dias/$hoy" "$USER_TOKEN"
check 'GET /dias propio con JWT' 200
request GET /users "$USER_TOKEN"
check 'GET /users sin rol admin' 403
request POST /comidas "$USER_TOKEN" "$tmp/vacio.json"
check 'POST /comidas con JWT de persona' 403

payload_login admin
request POST /auth/login '' "$tmp/login.json"
check 'Login administrador ficticio' 200
[[ "$CODE" == 200 ]] || exit 1
ADMIN_TOKEN="$(jq -er '.access_token' "$OUT")"
request GET /users "$ADMIN_TOKEN"
check 'GET /users con admin' 200
[[ "$CODE" == 200 ]] || exit 1
OTHER_ID="$(jq -er '.[] | select(.email == "otra.familia@ejemplo.cl") | .id' "$OUT")"

ANALISTA="$(env_value API_TOKEN_ANALISTA)"
ORQUESTADOR="$(env_value API_TOKEN_ORQUESTADOR)"
TELEGRAM="$(env_value API_TOKEN_TELEGRAM)"
for valor in "$ANALISTA" "$ORQUESTADOR" "$TELEGRAM"; do
  [[ "$valor" =~ ^[A-Za-z0-9_-]+$ ]] || { echo 'Token vacío o formato no seguro para curl config' >&2; exit 1; }
done
request GET "/historial/$USER_ID" "$ANALISTA"
check 'Analista lee historial' 200
# Se envía un cuerpo válido para que 403 no pueda confundirse con validación 422.
jq -n --arg uid "$USER_ID" --arg fecha "$hoy" '{usuario_id:$uid, trace_id:"prueba-acceso-local", fecha:$fecha, origen:"texto", registro:{momento:"otro",hora:"12:00",alimentos:[{nombre:"alimento ficticio",porcion:"prueba",carbohidratos_g:10,confianza:"media"}],carbohidratos_total_g:10}}' > "$tmp/comida.json"
request POST /comidas "$ANALISTA" "$tmp/comida.json"
check 'Analista no escribe comidas' 403
request POST /comidas "$TELEGRAM" "$tmp/comida.json"
check 'Telegram no escribe comidas' 403
request GET "/historial/$USER_ID" "$ORQUESTADOR"
check 'Orquestador no lee historial' 403
request GET /telegram/usuario/100000001 "$TELEGRAM"
check 'Telegram consulta vínculo ficticio' 200
request GET /telegram/usuario/100000001
check 'Vínculo sin token' 401
request GET /telegram/usuario/100000001 "$ANALISTA"
check 'Analista no consulta vínculo' 403
request GET /telegram/usuario/9223372036854775806 "$TELEGRAM"
check 'Telegram no vinculado' 404
request POST /comidas "$ORQUESTADOR" "$tmp/comida.json"
check 'Orquestador guarda comida' 201
if [[ "$CODE" == 201 ]]; then
  registro="$(jq -er '.id' "$OUT")"
  request DELETE "/registros/$registro" "$USER_TOKEN"
  check 'Usuario borra su registro de prueba' 204
fi
jq --arg uid "$OTHER_ID" '.usuario_id=$uid' "$tmp/comida.json" > "$tmp/otra.json"
request POST /comidas "$ORQUESTADOR" "$tmp/otra.json"
check 'Crear registro ficticio de otra familia' 201
if [[ "$CODE" == 201 ]]; then
  registro="$(jq -er '.id' "$OUT")"
  request DELETE "/registros/$registro" "$USER_TOKEN"
  check 'Aislamiento: borrar registro ajeno' 404 'No debe revelar que existe; registro ficticio conservado para auditoría'
fi
echo "Fallos: $fallos. Evidencias: $EVIDENCIAS"
(( fallos == 0 ))
