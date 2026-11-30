FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "glucotrazo-shared[testing] @ git+https://github.com/gluco-trazo-app/glucotrazo-shared.git@v0.1.0"
RUN useradd --create-home falso
COPY arrancar.py /opt/falsos/arrancar.py
USER falso
CMD ["python", "/opt/falsos/arrancar.py", "comidas", "8002"]
