# Validación de esta entrega

Fecha: 30-11-2026, Chile. No se utilizaron claves LLM ni bot reales.

| Comprobación ejecutada | Resultado | Alcance |
|---|---|---|
| `python -m unittest discover -s tests -v` | 5 pruebas aprobadas | Generación idempotente, secretos conservados, .env como datos, detección sin exposición, validación de puertos y fallo ante repos ausentes |
| `bash -n` en todos los `.sh` | Aprobado | Sintaxis Bash |
| ShellCheck 0.10.0, severidad warning | Aprobado | Scripts Bash sin advertencias; se corrigió el cambio de directorio sin control de error |
| `python scripts/validar_compose.py` con Compose 2.38.1 | Aprobado | Modelos base, predicción y falsos; redes, salud, dependencias, contexto de build y publicación de puertos |
| `buscar_secretos.py --solo-local` | Sin coincidencias | Archivos de esta entrega, incluidos nuevos no ignorados; `.env` ignorado |
| Build Docker de shared v0.1.0 con extra testing | Aprobado | Python 3.12, a2a-sdk 0.3.26, LangGraph 1.2.24; versiones fijadas instalables |
| Inicio de cuatro agentes falsos en Docker | Cuatro healthy, sin puertos publicados | Solo falsos de shared; no son los servicios reales |
| `ENTORNO_EVIDENCIAS=LOCAL-FALSOS bash scripts/verificar_a2a.sh` | 12 casos aprobados | Token válido → SKILL_DESCONOCIDA sin LLM; token ausente/ajeno → 401, en cada agente. Filas obtenidas en EVIDENCIAS.md |
| `verificar_versiones.py` | Rechazo esperado: faltan seis pyproject.toml | Detecta ausencia de los repos API, orquestador, comidas, glucosa, analista y Telegram |
| Prueba completa desde clon limpio | Pendiente | Requiere repositorios de servicios reales y claves de desarrollo |
| Matriz REST con API/PostgreSQL reales | Pendiente | API no disponible |
| Audio Telegram → bitácora y trazado | Pendiente | Requiere bot y todos los servicios reales |
| Railway | Pendiente, siguiente etapa | Fuera del Prompt 10 |

Docker Engine usado: 28.3.0. Los resultados de falsos están etiquetados `LOCAL-FALSOS`; no representan una demostración del sistema completo.

El repositorio `glucotrazo-shared` fue clonado únicamente para lectura y se mantuvo sin cambios. Su tag publicado es `v0.1.0`, commit `bce63ece10cd4f910405e90ae7a10f91a3327949`. Los demás repositorios no se crean ni se modifican desde esta entrega.
