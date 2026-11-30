#!/usr/bin/env bash
source "$(dirname -- "$0")/comun.sh"
require git
org="${GITHUB_ORG:-gluco-trazo-app}"
[[ "$org" =~ ^[A-Za-z0-9-]+$ ]] || { echo 'GITHUB_ORG inválida' >&2; exit 1; }
repos=(glucotrazo-shared glucotrazo-api agente-orquestador agente-comidas agente-glucosa agente-analista glucotrazo-telegram glucotrazo-web)
if [[ "${1:-}" == --prediccion ]]; then repos+=(glucotrazo-prediccion); fi
fallos=0
for repo in "${repos[@]}"; do
  destino="$ROOT/../$repo"
  if [[ -d "$destino/.git" ]] && git -C "$destino" rev-parse --git-dir >/dev/null 2>&1; then
    echo "$repo: existente, sin modificar ni actualizar"
  elif [[ -e "$destino" ]]; then
    echo "$repo: ruta existente sin repositorio Git; no se toca" >&2; fallos=1
  elif ! git clone "https://github.com/$org/$repo.git" "$destino"; then
    echo "$repo: no accesible; comprueba existencia y permisos" >&2; fallos=1
  fi
done
exit "$fallos"
