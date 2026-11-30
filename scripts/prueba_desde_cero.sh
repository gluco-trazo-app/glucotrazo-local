#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
for cmd in git docker curl jq; do require "$cmd"; done
[[ -f .env ]] || { echo 'Prepara .env con claves de desarrollo antes de la prueba.' >&2; exit 1; }
# Nunca detener ni borrar contenedores ajenos: proyecto y carpeta temporal propios.
umask 077
base="$(mktemp -d "${TMPDIR:-/tmp}/glucotrazo-prueba.XXXXXX")"
proyecto="glucotrazo-prueba-$(date +%s)-$$"
rama="${LOCAL_REF:-$(git branch --show-current)}"
git clone --branch "$rama" "${LOCAL_REPO_URL:-https://github.com/gluco-trazo-app/glucotrazo-local.git}" "$base/glucotrazo-local"
cp -- .env "$base/glucotrazo-local/.env"
cd "$base/glucotrazo-local" || exit 1
export COMPOSE_PROJECT_NAME="$proyecto"
arrancado=0
cleanup() {
  if [[ "$arrancado" == 1 ]]; then
    docker compose down || true
  fi
  echo "Artefactos conservados en $base; contiene .env privado, no compartir la carpeta."
  echo "Volumen de prueba conservado; proyecto: $proyecto."
}
trap cleanup EXIT
bash scripts/clonar.sh
bash scripts/verificar_versiones.sh
bash scripts/buscar_secretos.sh
docker compose config --quiet
# Fallar antes del arranque si los puertos de la instalación normal están ocupados.
arrancado=1
docker compose up -d --build --wait --wait-timeout 300
bash scripts/datos_ficticios.sh
bash scripts/verificar_acceso.sh
bash scripts/verificar_a2a.sh
docker compose ps --format json | "$PYTHON" scripts/verificar_puertos.py
echo 'Prueba automatizada completada. Falta la operación manual Telegram → bitácora y su trace_id.'
