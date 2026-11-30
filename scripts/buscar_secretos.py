"""Revisa archivos versionados y nuevos no ignorados; no imprime coincidencias."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PATRON = re.compile(rb"sk-[A-Za-z0-9]{20,}|[0-9]{8,}:AA[A-Za-z0-9_-]{30,}|BEGIN (?:RSA|EC|OPENSSH) PRIVATE KEY")
repos = [ROOT] if "--solo-local" in sys.argv else [ROOT] + [ROOT.parent / n for n in (
    "glucotrazo-shared", "glucotrazo-api", "agente-orquestador", "agente-comidas",
    "agente-glucosa", "agente-analista", "glucotrazo-telegram", "glucotrazo-web", "glucotrazo-prediccion",
)]
fallos = 0
for repo in repos:
    if not (repo / ".git").exists():
        if repo == ROOT:
            print("El repositorio local no está inicializado", file=sys.stderr)
            fallos += 1
        else:
            print(f"{repo.name}: ausente, no inspeccionado")
        continue
    listado = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True).stdout
    archivos = set(listado.decode("utf-8").strip("\0").split("\0")) - {""}
    for nombre in sorted(archivos):
        ruta = repo / nombre
        if not ruta.is_file() or ruta.is_symlink():
            continue
        for numero, linea in enumerate(ruta.read_bytes().splitlines(), 1):
            if PATRON.search(linea):
                print(f"POSIBLE SECRETO {repo.name}/{nombre}:{numero} (contenido oculto)")
                fallos += 1
    print(f"{repo.name}: {len(archivos)} archivos inspeccionados")
sys.exit(bool(fallos))
