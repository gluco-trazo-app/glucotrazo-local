"""Admite JSON por línea o array (salidas de Compose v2)."""
import json
import sys

texto = sys.stdin.read().strip()
try:
    datos = json.loads(texto)
    filas = datos if isinstance(datos, list) else [datos]
except ValueError:
    filas = [json.loads(linea) for linea in texto.splitlines() if linea.strip()]
if not filas:
    raise SystemExit("No hay contenedores: verificación incompleta")
obligatorios = {"db", "api", "web", "orquestador", "comidas", "glucosa", "analista", "telegram"}
presentes = {fila["Service"] for fila in filas}
if not obligatorios <= presentes:
    raise SystemExit("Faltan servicios: " + ", ".join(sorted(obligatorios - presentes)))
vistos = set()
for fila in filas:
    servicio = fila["Service"]
    if fila.get("State") != "running" or fila.get("Health") != "healthy":
        raise SystemExit(f"{servicio}: no está running/healthy")
    for puerto in fila.get("Publishers") or []:
        if not puerto.get("PublishedPort"):
            continue  # EXPOSE de imagen no significa puerto publicado.
        esperado = {"api": 8000, "web": 8080}.get(servicio)
        if puerto.get("URL") != "127.0.0.1" or puerto["PublishedPort"] != esperado:
            raise SystemExit(f"Publicación no permitida en {servicio}")
        vistos.add(servicio)
if vistos != {"api", "web"}:
    raise SystemExit("Deben publicarse exactamente API y web")
print("Todos healthy; solo API y web publican puertos en 127.0.0.1")
