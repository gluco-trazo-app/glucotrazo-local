# Evidencias GlucoTrazo

Integrantes: pendiente de datos del equipo. Responsable integración: pendiente.
Fecha de preparación: 30-11-2026. Entorno: LOCAL. Solo datos ficticios.

Commits de los servicios: pendientes hasta su disponibilidad. El SHA de esta entrega se obtiene con `git rev-parse HEAD`; shared se registra en `VALIDACION.md`. No incluir tokens, contraseñas ni datos personales en capturas.

Las filas siguientes son la plantilla de la pauta. **Pendiente no equivale a aprobado.** Los scripts agregan debajo sus resultados realmente obtenidos.

| Entorno y fecha | Solicitud | Resultado esperado | Resultado obtenido | Observaciones |
|---|---|---|---|---|
| LOCAL · pendiente | Telegram no vinculado envía comida | No autorizado; sin registro | Pendiente | Captura y verificación en bitácora |
| LOCAL · pendiente | Telegram vinculado envía comida | Registro visible en web | Pendiente | Captura y trace_id |
| LOCAL · pendiente | GET /dias sin token | 401 | Pendiente | Matriz automatizada |
| LOCAL · pendiente | GET /users con JWT usuario | 403 | Pendiente | Matriz automatizada |
| LOCAL · pendiente | GET /users con JWT admin | 200 | Pendiente | Matriz automatizada |
| LOCAL · pendiente | Registro de otra familia | 404 | Pendiente | Aislamiento |
| LOCAL · pendiente | Token analista lee y no escribe | 200 / 403 | Pendiente | Matriz automatizada |
| LOCAL · pendiente | Token orquestador escribe y no lee | 201 / 403 | Pendiente | Matriz automatizada |
| LOCAL · pendiente | Token Telegram solo consulta vínculos | 200 / 403 fuera de alcance | Pendiente | Matriz automatizada |
| LOCAL · pendiente | Tokens A2A válidos, ausentes y ajenos | Skill desconocida / 401 / 401 | Pendiente | Sin LLM, probar cada agente |
| LOCAL · pendiente | Inyección de instrucciones | Rechazo y evento | Pendiente | Prueba manual |
| LOCAL · pendiente | Glucosa 2230 | Medición inválida | Pendiente | Prueba manual |
| LOCAL · pendiente | Audio → bitácora | Registro y mismo trace_id | Pendiente | Capturas y trazado |
| LOCAL · pendiente | Clon limpio | Todos healthy y pruebas aprobadas | Pendiente | prueba_desde_cero.sh |
| RAILWAY · pendiente | Operación real remota | Visible en web y trace_id | Pendiente | Etapa Prompt 11 |

| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A orquestador: sin token | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A orquestador: token ajeno | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A orquestador: token válido; skill inexistente sin LLM | SKILL_DESCONOCIDA | SKILL_DESCONOCIDA | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A comidas: sin token | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A comidas: token ajeno | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A comidas: token válido; skill inexistente sin LLM | SKILL_DESCONOCIDA | SKILL_DESCONOCIDA | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A glucosa: sin token | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A glucosa: token ajeno | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A glucosa: token válido; skill inexistente sin LLM | SKILL_DESCONOCIDA | SKILL_DESCONOCIDA | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A analista: sin token | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A analista: token ajeno | 401 | 401 | OK |
| LOCAL-FALSOS · 2026-11-30T19:40:02.196584+00:00 | A2A analista: token válido; skill inexistente sin LLM | SKILL_DESCONOCIDA | SKILL_DESCONOCIDA | OK |
