"""Valida modelos Compose efectivos sin construir imágenes ni revelar el .env."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent


def cargar(*opciones):
    proceso = subprocess.run(
        ["docker", "compose", *opciones, "config", "--format", "json"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return json.loads(proceso.stdout)


def validar(modelo):
    servicios = modelo["services"]
    assert modelo["networks"]["interna"]["internal"] is True
    for nombre, servicio in servicios.items():
        assert servicio["restart"] == "unless-stopped", nombre
        assert servicio.get("healthcheck", {}).get("test"), f"{nombre}: falta healthcheck"
        puertos = servicio.get("ports", [])
        if nombre in {"api", "web"}:
            puerto = {"api": 8000, "web": 8080}[nombre]
            assert len(puertos) == 1
            assert puertos[0]["host_ip"] == "127.0.0.1"
            assert int(puertos[0]["published"]) == puerto
            assert int(puertos[0]["target"]) == puerto
        else:
            assert not puertos, nombre
        for dependencia in servicio.get("depends_on", {}).values():
            assert dependencia["condition"] == "service_healthy"
    assert set(servicios["db"]["networks"]) == {"interna"}
    assert set(servicios["web"]["networks"]) == {"externa"}
    assert servicios["web"]["environment"]["API_ORIGIN"] == "http://localhost:8000"
    assert not any(k.endswith("TOKEN") or "SECRET" in k or "PASSWORD" in k for k in servicios["web"]["environment"])
    if "prediccion" in servicios:
        assert set(servicios["prediccion"]["networks"]) == {"interna"}


if __name__ == "__main__":
    base = cargar()
    validar(base)
    assert base["services"]["api"]["environment"]["PREDICCION_URL"] == ""
    print("OK: Compose base; redes, salud, dependencias y puertos")
    opcional = cargar("-f", "docker-compose.yml", "-f", "docker-compose.prediccion.yml", "--profile", "prediccion")
    validar(opcional)
    assert opcional["services"]["api"]["environment"]["PREDICCION_URL"] == "http://prediccion:8005"
    assert "prediccion" in opcional["services"]["api"]["depends_on"]
    print("OK: perfil y URL de predicción")
    falsos = cargar("-f", "docker-compose.yml", "-f", "docker-compose.falsos.yml")
    validar(falsos)
    for nombre in ("comidas", "glucosa", "analista", "orquestador"):
        agente = falsos["services"][nombre]
        assert Path(agente["build"]["context"]).resolve() == ROOT / "falsos"
        assert agente["command"][1] == "/opt/falsos/arrancar.py"
        assert agente["environment"]["GLUCOTRAZO_FAKE_TOKEN"]
        assert not agente.get("depends_on"), f"{nombre}: dependencias reales conservadas"
    print("OK: falsos sin rutas ni dependencias de los agentes reales")
