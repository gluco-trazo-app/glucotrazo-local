# Arquitectura de integración

```mermaid
flowchart LR
  Familia[Familia en navegador] -->|localhost:8080| Web[web React]
  Familia -->|JWT localhost:8000| API[API FastAPI]
  Usuario[Telegram] <--> Bot[telegram worker]
  Bot -->|API_TOKEN_TELEGRAM| API
  Bot -->|A2A_TOKEN_TELEGRAM| O[orquestador]
  O -->|A2A_TOKEN_ORQUESTADOR| C[comidas]
  O -->|A2A_TOKEN_ORQUESTADOR| G[glucosa]
  O -->|A2A_TOKEN_ORQUESTADOR| A[analista]
  O -->|API_TOKEN_ORQUESTADOR escritura| API
  A -->|API_TOKEN_ANALISTA lectura| API
  API --> DB[(PostgreSQL 16)]
  API -.->|PREDICCION_TOKEN opcional| P[prediccion]
  subgraph interna[Red interna: internal true]
    DB
    API
    Bot
    O
    C
    G
    A
    P
  end
```

Los agentes, bot y API pertenecen también a la red externa bridge para comunicarse con DeepSeek, OpenAI y Telegram. Web pertenece solo a la red externa. PostgreSQL y predicción pertenecen exclusivamente a la interna; no tienen salida a internet ni puertos publicados. La única conexión a PostgreSQL es la API.

Solo API y web publican puertos del host, vinculados a `127.0.0.1`. El navegador llama directamente a la API mediante el build arg público `VITE_API_URL=http://localhost:8000/api/v1`; esa dirección no es el DNS interno Docker.

El orden de inicio usa salud de PostgreSQL → API → analista/especialistas → orquestador → Telegram. El portal espera salud de API. El bot usa latido en archivo en vez de puerto HTTP. Las credenciales del frontend no se reciben desde `.env`; este archivo solo aporta sus valores explícitos de servidor y build.

## Fuentes de implementación

- [Guía GlucoTrazo, integración](https://glucotrazo-docs-production.up.railway.app/10-glucotrazo-local/).
- [Docker: dependencia por salud](https://docs.docker.com/compose/how-tos/startup-order/).
- [Docker: perfiles](https://docs.docker.com/compose/how-tos/profiles/).
- [Docker: combinación y `!override`](https://docs.docker.com/reference/compose-file/merge/).
- [Contrato y falsos de shared v0.1.0](https://github.com/gluco-trazo-app/glucotrazo-shared/tree/v0.1.0).
