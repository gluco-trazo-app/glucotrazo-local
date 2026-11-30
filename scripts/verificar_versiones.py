"""Valida referencias PEP 508 a shared usando TOML real, no líneas sueltas."""
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
REPOS = ["glucotrazo-api", "agente-orquestador", "agente-comidas", "agente-glucosa", "agente-analista", "glucotrazo-telegram"]
if "--prediccion" in sys.argv:
    REPOS.append("glucotrazo-prediccion")
fallos = []
for repo in REPOS:
    ruta = ROOT / repo / "pyproject.toml"
    if not ruta.is_file():
        fallos.append(f"{repo}: falta pyproject.toml")
        continue
    try:
        contenido = tomllib.loads(ruta.read_text(encoding="utf-8"))
        deps = contenido.get("project", {}).get("dependencies", [])
        refs = [d for d in deps if re.match(r"glucotrazo[-_]shared(?:\[|\s|@|[<=>])", d, re.I)]
        if len(refs) != 1:
            raise ValueError("se requiere una dependencia directa de glucotrazo-shared")
        patron = r"glucotrazo[-_]shared(?:\[[^\]]+\])?\s*@\s*git\+https://github\.com/gluco-trazo-app/glucotrazo-shared(?:\.git)?@v0\.1\.0(?:\s*;.*)?"
        if not re.fullmatch(patron, refs[0], re.I):
            raise ValueError("shared debe apuntar al tag v0.1.0 de gluco-trazo-app")
        print(f"{repo}: shared v0.1.0")
    except (ValueError, TypeError) as exc:
        fallos.append(f"{repo}: {exc}")
for fallo in fallos:
    print(fallo, file=sys.stderr)
sys.exit(bool(fallos))
