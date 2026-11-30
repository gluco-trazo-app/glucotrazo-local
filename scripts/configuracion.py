"""Lee .env como datos; nunca lo ejecuta como código shell. Sin dependencias."""
import os
from pathlib import Path
import re
import secrets
import sys

ROOT = Path(__file__).resolve().parent.parent
KEYS = (
    "JWT_SECRET", "API_TOKEN_TELEGRAM", "API_TOKEN_ORQUESTADOR", "API_TOKEN_ANALISTA",
    "A2A_TOKEN_TELEGRAM", "A2A_TOKEN_ORQUESTADOR", "PREDICCION_TOKEN",
)


def leer(ruta):
    valores = {}
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("export "):
            linea = linea[7:]
        clave, sep, valor = linea.partition("=")
        if not sep or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", clave.strip()):
            raise ValueError("Formato .env inválido: use CLAVE=valor en una sola línea")
        if clave.strip() in valores:
            raise ValueError("Clave duplicada en .env; debe existir una sola definición por variable")
        valor = valor.strip()
        if valor.startswith(("'", '"')):
            if len(valor) < 2 or valor[-1] != valor[0]:
                raise ValueError("Comillas sin cerrar en .env")
            valor = valor[1:-1]
        else:
            valor = re.split(r"\s+#", valor, maxsplit=1)[0].rstrip()
        valores[clave.strip()] = valor
    return valores


def generar(ruta):
    if not ruta.exists():
        with ruta.open("x", encoding="utf-8", newline="\n") as archivo:
            archivo.write((ROOT / ".env.example").read_text(encoding="utf-8"))
    valores = leer(ruta)
    cambios = {}
    for clave in KEYS:
        valor = valores.get(clave, "")
        if not valor or valor.startswith(("token-ficticio-", "cambia-esto-")):
            cambios[clave] = secrets.token_hex(32)
    lineas = ruta.read_text(encoding="utf-8-sig").splitlines()
    for indice, linea in enumerate(lineas):
        clave = linea.partition("=")[0].strip().removeprefix("export ")
        if clave in cambios:
            lineas[indice] = f"{clave}={cambios.pop(clave)}"
    lineas.extend(f"{k}={v}" for k, v in cambios.items())
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
    ruta.chmod(0o600)
    print(".env preparado; claves externas y tokens ya configurados conservados.")


if __name__ == "__main__":
    if sys.argv[1] == "generar":
        generar(ROOT / ".env")
    elif sys.argv[1] == "valor":
        clave = sys.argv[2]
        print(os.environ.get(clave, leer(ROOT / ".env").get(clave, "")))
    else:
        raise SystemExit("Acción desconocida")
