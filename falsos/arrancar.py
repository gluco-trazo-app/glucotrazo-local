"""Usa el falso de shared sin imprimir su token al arrancar la CLI."""
import os
import sys

import uvicorn
from glucotrazo_shared.testing.falsos import crear_agente_falso

if __name__ == "__main__":
    servicio, puerto = sys.argv[1], int(sys.argv[2])
    app = crear_agente_falso(
        servicio,
        token=os.environ["GLUCOTRAZO_FAKE_TOKEN"],
        url_publica=os.environ["AGENT_URL"],
    )
    uvicorn.run(app, host="0.0.0.0", port=puerto, access_log=False)
