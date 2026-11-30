# GlucoTrazo · integración local

Bitácora de comidas y glucosa por Telegram con agentes LangGraph/A2A y portal React. Este repositorio reúne los servicios del equipo mediante Docker Compose; no modifica sus repositorios ni sustituye sus implementaciones.

**Estado de esta versión:** configuración y herramientas de integración. El 30-11-2026 solo fue accesible públicamente `glucotrazo-shared`. Las pruebas del sistema completo, audio y acceso real quedan pendientes hasta disponer de los demás repositorios y las claves de desarrollo. Consulta [el informe de integración](docs/informe-integracion.md) y [las evidencias](evidencias/EVIDENCIAS.md).

## Requisitos

- Git, Docker Engine y Docker Compose **2.24.4 o superior** (necesario para `!override` en el archivo de falsos).
- Bash, curl, jq y Python **3.11+**, preferentemente 3.12. Python se utiliza en las herramientas locales; cada servicio usa su propia imagen.
- Linux/macOS; en Windows, Docker Desktop con integración WSL2 y ejecución de los scripts dentro de WSL2. Git Bash permite las validaciones sin contenedores, pero no reemplaza la preparación de Docker/WSL2.
- Acceso a los repositorios de `gluco-trazo-app`; configurar la autenticación Git por fuera del código si son privados. No escribir tokens en URLs.
- Un bot **de desarrollo** creado en @BotFather, clave DeepSeek y clave OpenAI para notas de voz. No iniciar un bot cuyo token ya esté en uso por otro integrante.
- Puertos locales 8000 y 8080 disponibles. Solo datos ficticios.

## Servicios y responsables

| Repositorio hermano | Responsable según guía | Puerto interno | Publicación |
|---|---|---|---|
| glucotrazo-shared | Persona 1 | — | Librería v0.1.0 |
| glucotrazo-api | Persona 1 | 8000 | 127.0.0.1:8000 |
| agente-orquestador | Persona 3 | 8001 | Interno |
| agente-comidas | Persona 4 | 8002 | Interno |
| agente-glucosa | Persona 4 | 8003 | Interno |
| agente-analista | Persona 4 | 8004 | Interno |
| glucotrazo-telegram | Persona 3 | — | Worker interno |
| glucotrazo-web | Persona 2 | 8080 | 127.0.0.1:8080 |
| glucotrazo-prediccion | Opcional | 8005 | Interno, perfil prediccion |
| glucotrazo-local | Integración | — | No se despliega |

PostgreSQL 16 solo pertenece a la red `interna`, sin salida a internet. Los agentes y el bot también pertenecen a `externa` para consultar proveedores; no publican puertos. Web solo pertenece a `externa`. Véase [arquitectura](docs/arquitectura.md).

## Inicio en cinco comandos

Primero clona este repositorio dentro de una carpeta `glucotrazo/` y entra en él. Para evaluar esta entrega, selecciona la rama `codex/integracion-local` al clonar. Los servicios quedarán como carpetas hermanas, nunca dentro de este repositorio.

```bash
bash scripts/clonar.sh
bash scripts/generar_tokens.sh
${EDITOR:-nano} .env
docker compose up -d --build --wait --wait-timeout 300
bash scripts/datos_ficticios.sh
```

En el editor completa `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL` (confirma el modelo disponible), `OPENAI_API_KEY` y `TELEGRAM_BOT_TOKEN`. Configura las contraseñas ficticias de administrador y de usuarios. El generador reemplaza únicamente los tokens ficticios, secretos vacíos y el `JWT_SECRET` de ejemplo; conserva las claves externas y los tokens existentes. `.env` usa una línea `CLAVE=valor`, con comillas opcionales, sin interpolaciones ni valores multilínea; no se ejecuta como shell. Para `POSTGRES_PASSWORD`, usa caracteres alfanuméricos, guion o guion bajo porque se incorpora a la URL de conexión.

El generador no imprime secretos y aplica permisos 0600 cuando el sistema lo permite. Conserva `.env` en privado; no compartas `docker compose config` sin `--quiet`, porque la salida expandida incluye credenciales. No uses `bash -x` en los scripts.

`clonar.sh` no hace pull ni cambia ramas de repos existentes; falla si alguno no está accesible. `GITHUB_ORG` permite usar un espejo del equipo. La fuente de shared permanece en `gluco-trazo-app`, tag `v0.1.0`.

Abre [el portal](http://localhost:8080) y [la documentación de la API](http://localhost:8000/docs). La API REST tiene prefijo `/api/v1`. La carga idempotente solicitada al servicio API crea Carolina (`carolina@ejemplo.cl`), otra familia (`otra.familia@ejemplo.cl`) y datos de 14 días. Las contraseñas vienen de `SEED_PASSWORD`; el administrador usa `ADMIN_EMAIL` y `ADMIN_PASSWORD`. La integración no reimplementa ese seed: requiere `python -m app.scripts.datos_ficticios` en el servicio API.

## Verificación y evidencias

```bash
bash scripts/verificar_versiones.sh
docker compose config --quiet
bash scripts/verificar_acceso.sh
bash scripts/verificar_a2a.sh
docker compose ps --format json | python3 scripts/verificar_puertos.py
bash scripts/buscar_secretos.sh
```

La matriz de acceso comprueba rutas públicas, JWT propio, rechazo sin token, rol admin, alcances de los tres tokens REST y aislamiento entre familias. Guarda filas reales con códigos obtenidos en `evidencias/EVIDENCIAS.md` y sale en 1 ante un fallo. Utiliza datos ficticios; crea una comida para probar escritura y la borra con el JWT propietario. Conserva una comida ficticia de otra familia para verificar que Carolina no puede borrarla (404). No ejecutarla sobre datos de producción. Requiere la ruta de borrado F10 del contrato; si el equipo la recortó, esa fila fallará y deberá documentarse antes de adaptar la prueba.

`verificar_a2a.sh` prueba token correcto, ausente y ajeno en los cuatro agentes sin publicarlos. Con token válido envía una skill inexistente para demostrar autorización y transporte sin invocar el LLM. Esto **no** demuestra interpretación de comidas ni el flujo clínico: esas pruebas se realizan en la demo manual. Se requieren doce resultados, de lo contrario falla. Solo persiste los resultados estructurados, no logs arbitrarios del contenedor.

El buscador inspecciona archivos versionados y nuevos no ignorados de los repos disponibles. Reporta archivo y línea, sin imprimir la coincidencia; los repos ausentes se indican como no inspeccionados. No inspecciona `.env`, que debe estar ignorado. Complemento manual equivalente para archivos versionados: `git grep -lE 'sk-[A-Za-z0-9]{20,}|[0-9]{8,}:AA[A-Za-z0-9_-]{30,}|BEGIN (RSA|EC|OPENSSH) PRIVATE KEY'` (solo nombres, nunca publicar el contenido).

Prueba desde clon limpio después de publicar la rama:

```bash
LOCAL_REF=codex/integracion-local bash scripts/prueba_desde_cero.sh
```

Clona la rama remota, usa un proyecto Compose temporal, copia el `.env` privado actual, clona las dependencias, construye, espera salud, carga datos y verifica acceso, A2A y puertos. Usa los mismos puertos locales: detén antes la instalación normal con `docker compose stop`. Al terminar apaga solo su proyecto y conserva la carpeta temporal y el volumen para inspección. La carpeta contiene secretos y no debe compartirse. Para una prueba previa a publicación, `LOCAL_REPO_URL` puede ser la ruta absoluta de este repositorio local; solo se clonan commits, no archivos sin commit.

## Demo: Telegram → bitácora

1. Inicia sesión como Carolina; en Perfil genera el código de vinculación de seis dígitos (diez minutos de vigencia).
2. Abre el bot de desarrollo, ejecuta `/start` y `/vincular CODIGO`. El código anterior o vencido no debe funcionar.
3. Envía un texto de comida y después una nota de voz de menos de 60 s, por ejemplo «almorcé cazuela con un pan amasado».
4. Envía «glucosa 182 antes de dormir». Comprueba la medición y el resumen con aviso médico en la bitácora web.
5. Guarda captura y el `trace_id`; ejecuta `bash scripts/trazar.sh TRACE_ID`. Debe aparecer el mismo identificador en Telegram, orquestador, especialista y API. No todos los mensajes pasan por todos los especialistas.
6. Desde otra cuenta de Telegram no vinculada envía una comida: debe recibir «No autorizado», sin registro nuevo. Conserva captura sin datos personales.
7. Ensaya inyección de instrucciones y «glucosa 2230»: rechazo y medición inválida según contrato. Registra los resultados reales en evidencias.

## Agentes falsos para desarrollo

```bash
docker compose -f docker-compose.yml -f docker-compose.falsos.yml up -d --build --wait comidas
```

Reemplaza únicamente los agentes seleccionados por la implementación de testing de shared. El `!override` evita conservar rutas de build o dependencias del agente real. Por ejemplo, el comando anterior levanta comidas sin API ni bot. No publica puertos; puede inspeccionarse su salud con `docker compose -f docker-compose.yml -f docker-compose.falsos.yml ps`.

Los falsos escuchan en `0.0.0.0` y aceptan el token del tramo correspondiente. Se usa `crear_agente_falso` desde un lanzador que evita la impresión del token que hace la CLI de shared v0.1.0. La imagen se instala desde el tag público. Los falsos responden ejemplos fijos, **no guardan datos ni sustituyen una evidencia de extremo a extremo**. Para volver al servicio real, recrea el agente con el Compose base: `docker compose up -d --build --force-recreate comidas`.

Para ensayar el verificador A2A con los cuatro falsos, levanta `comidas glucosa analista orquestador` usando los dos archivos y ejecuta `ENTORNO_EVIDENCIAS=LOCAL-FALSOS bash scripts/verificar_a2a.sh`. Esa etiqueta conserva la distinción entre pruebas de transporte con falsos y servicios reales.

## Predicción opcional

```bash
bash scripts/clonar.sh --prediccion
bash scripts/verificar_versiones.sh --prediccion
docker compose -f docker-compose.yml -f docker-compose.prediccion.yml --profile prediccion up -d --build --wait
```

Solo `--profile prediccion` agrega el contenedor; no puede cambiar `PREDICCION_URL` de la API. Por eso se incluye el segundo archivo, que configura la URL y espera su salud. Mantén las mismas opciones `-f` y `--profile` al administrar ese conjunto. Sin el archivo adicional, la API recibe URL vacía y debe responder `prediccion_no_disponible`.

## Apagar y resolver problemas

- `docker compose stop`: detiene sin eliminar contenedores ni datos.
- `docker compose down`: elimina contenedores y redes; conserva PostgreSQL.
- **`docker compose down -v` elimina los datos del volumen.** Solo úsalo cuando quieras reiniciar los datos ficticios.
- Puerto ocupado: detén la otra instalación o cambia el lado izquierdo de `ports`; si cambias API/web, ajusta también el build arg del portal y `WEB_URL`, y reconstruye web.
- `db` sano pero API falla: revisa migraciones y compatibilidad del driver de `DATABASE_URL` en el repo API; no cambies sus archivos desde aquí.
- Shared no instala: verifica que el tag y sus versiones fijadas de dependencias sean resolubles. No rebajar versiones silenciosamente ni instalar una copia distinta.
- Bot duplicado: detén el otro proceso de polling o crea otro bot de desarrollo.
- Clave/modelo ausentes: revisa `.env` y acceso al proveedor; recrea los contenedores tras cambios. No publiques sus logs sin revisarlos.
- Unhealthy en Telegram: el contrato requiere `python -m app.latido --verificar` y actualización de `/tmp/latido` cada 30 s; no basta con que el proceso esté vivo.
- Web unhealthy: la imagen nginx:alpine del portal debe ofrecer `/health` y `wget`; confirmar al disponer de ese repo.
- Repositorio no encontrado: confirmar publicación o acceso privado; el script no crea sustitutos vacíos.

## Informe y Railway

[Informe de integración y pendientes](docs/informe-integracion.md), [arquitectura](docs/arquitectura.md) y [tabla de evidencias](evidencias/EVIDENCIAS.md). Los nombres de los integrantes y los resultados manuales se completan con información verificada del equipo.

El despliegue Railway corresponde al Prompt 11 y queda para la siguiente etapa, después de la integración real en local. Este repositorio no crea servicios ni consume recursos en Railway.

GlucoTrazo no entrega consejo médico. Ante dudas o valores fuera de lo habitual, consulten a su equipo de salud.
