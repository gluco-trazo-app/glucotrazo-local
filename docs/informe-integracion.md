# Informe · Parte 7, Prompt 10

Fecha de preparación: 30 de noviembre de 2026 (Chile).

## Objetivo y alcance

Entregar un repositorio independiente `gluco-trazo-app/glucotrazo-local` que conecte los servicios existentes sin modificarlos. La versión de trabajo se conserva en `codex/integracion-local`. Se implementa integración local; Railway se prepara en la etapa siguiente.

## Entregables

Compose principal con PostgreSQL 16, API, cuatro agentes, bot y portal; dos redes; persistencia; salud y orden de arranque. Perfil opcional de predicción y archivo adicional que configura su URL. Override de falsos que usa el contrato público v0.1.0 sin imprimir su token.

Scripts de clonación sin alterar repos existentes, generación idempotente de tokens, carga de datos ficticios mediante la API, verificación de versiones compartidas, detección de posibles secretos, matriz REST, autorización A2A, comprobación de puertos/salud, trazado y prueba desde clon limpio. README y plantilla de evidencias para el informe del equipo.

## Contratos usados y ajustes necesarios

La guía exige carpetas hermanas, puertos internos 8000–8005 y 8080, rutas REST bajo `/api/v1`, Agent Cards públicas dentro de la red y Bearer para mensajes A2A. La referencia única del contrato es shared v0.1.0.

Un perfil Compose selecciona contenedores, pero no modifica variables de la API. Se añadió `docker-compose.prediccion.yml` para configurar `PREDICCION_URL` y su dependencia saludable. Los falsos se inician mediante su función pública, con bind `0.0.0.0`, porque la CLI publicada de shared usa localhost e imprime el token.

## Supuestos por verificar

- Al consultar la organización solo fue visible públicamente `glucotrazo-shared`; falta contrastar Dockerfiles, contratos REST, variables, migraciones y seed con las implementaciones finales de API, agentes, bot y portal.
- Los Dockerfiles reales deben usar `HOST`/`PORT`. El portal nginx:alpine debe escuchar en 8080, ofrecer `/health` y disponer de `wget`; el bot debe implementar `app.latido --verificar`.
- Las versiones exactas fijadas por shared deben instalarse desde PyPI en la imagen Python 3.12; no se cambian desde integración.
- El seed de la API debe crear los usuarios ficticios y la vinculación 100000001, aceptar `SEED_PASSWORD` y ejecutar `app.scripts.datos_ficticios --dias 14`.
- El aislamiento se comprueba intentando borrar un registro de otra familia; requiere la ruta DELETE del contrato. Si F10 fue recortada, adaptar de común acuerdo el caso de acceso sin eliminar la evidencia de aislamiento.
- Deben completarse los nombres de integrantes y commits de los repos cuando estén disponibles.

## Validación

Los resultados ejecutados se registran en `evidencias/VALIDACION.md`. La plantilla `EVIDENCIAS.md` conserva como pendientes las pruebas reales de servicios ausentes, Telegram y Railway. Los scripts nunca rellenan una prueba no ejecutada como exitosa. Validar YAML o utilizar un agente falso no demuestra el flujo Telegram → bitácora.

## Demostración y siguiente etapa

Con los servicios disponibles, ejecutar desde clon limpio, cargar los datos ficticios, completar la matriz de acceso y realizar una comida por audio seguida de la medición nocturna. El mismo `trace_id` debe aparecer en canal, orquestador, especialista y API. Guardar capturas y salidas depuradas en evidencias. Railway comienza después de que esa demostración funcione, siguiendo el Prompt 11.

GlucoTrazo no entrega consejo médico. Ante dudas o valores fuera de lo habitual, consulten a su equipo de salud.
