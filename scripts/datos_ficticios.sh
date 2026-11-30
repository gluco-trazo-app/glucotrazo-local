#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require docker
dias="${1:-14}"
[[ "$dias" =~ ^[0-9]+$ ]] && (( dias >= 1 && dias <= 92 )) || { echo 'Días: entero de 1 a 92' >&2; exit 1; }
compose exec -T api python -m app.scripts.datos_ficticios --dias "$dias"
