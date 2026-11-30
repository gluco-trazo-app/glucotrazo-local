"""Ejecutar por stdin dentro del contenedor orquestador; no invoca LLM."""
import asyncio
import json
import os
from uuid import uuid4

import httpx
from glucotrazo_shared.a2a.cliente import ClienteA2A
from glucotrazo_shared.contracts.a2a import SolicitudA2A


async def main():
    fallos = 0
    pares = [
        ("orquestador", "http://orquestador:8001", "A2A_TOKEN_TELEGRAM"),
        ("comidas", "http://comidas:8002", "A2A_TOKEN_ORQUESTADOR"),
        ("glucosa", "http://glucosa:8003", "A2A_TOKEN_ORQUESTADOR"),
        ("analista", "http://analista:8004", "A2A_TOKEN_ORQUESTADOR"),
    ]
    for servicio, url, variable in pares:
        # Skill inexistente: prueba transporte y autorización sin ejecutar el grafo.
        solicitud = SolicitudA2A(skill="integracion.skill_inexistente", usuario_id="00000000-0000-4000-8000-000000000000", trace_id=f"acceso-{uuid4()}", input={})
        async with httpx.AsyncClient(timeout=10) as http:
            for caso, token in [("sin token", None), ("token ajeno", "rechazado-prueba")]:
                r = await http.post(url, headers={} if token is None else {"Authorization": f"Bearer {token}"}, json={})
                ok = r.status_code == 401
                print(json.dumps({"servicio": servicio, "caso": caso, "esperado": "401", "obtenido": str(r.status_code), "ok": ok}))
                fallos += not ok
        async with ClienteA2A(url, os.environ[variable], timeout_s=10, reintentos=0) as cliente:
            respuesta = await cliente.llamar(solicitud.skill, solicitud)
        codigo = respuesta.error.codigo if respuesta.error else "sin_error"
        ok = not respuesta.ok and codigo == "SKILL_DESCONOCIDA"
        print(json.dumps({"servicio": servicio, "caso": "token válido; skill inexistente sin LLM", "esperado": "SKILL_DESCONOCIDA", "obtenido": codigo, "ok": ok}))
        fallos += not ok
    return int(bool(fallos))


raise SystemExit(asyncio.run(main()))
