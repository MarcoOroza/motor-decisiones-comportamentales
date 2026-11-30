# =============================================================================
# Dockerfile - Motor de Decisiones Comportamentales (Mini-PowerCurve)
# Despliegue Enterprise On-Premises / Private Cloud
# Autor: Marco Antonio Oroza Ortega - TESE (División de Informática)
# =============================================================================

FROM python:3.11-slim AS base

# Metadatos institucionales OCI
LABEL maintainer="Marco Antonio Oroza Ortega <TESE Informática>"
LABEL version="5.0.0"
LABEL description="Motor de Decisiones Comportamentales, EWS, XAI, IFRS 9/RAROC y Escudo Anti-Fraude"

# Variables de entorno para Python sin buffering y optimización de pip
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Instalar curl para HEALTHCHECK y limpiar caché apt
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python primero (aprovechando caché de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente, datos base y pruebas
COPY src/ ./src/
COPY data/ ./data/
COPY tests/ ./tests/
COPY README.md CHANGELOG.md ./

# Crear usuario sin privilegios (Principio de Mínimo Privilegio en Banca)
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

# Exponer puerto estándar de Streamlit
EXPOSE 8501

# Verificación de salud del contenedor
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Comando de arranque en producción
ENTRYPOINT ["streamlit", "run", "src/app/dashboard.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
