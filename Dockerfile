# ============================================================
# GDS - Dockerfile para la aplicación Django
# ============================================================
FROM python:3.11-slim

# Evitar que Python escriba archivos .pyc y forzar buffer de salida para logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar dependencias del sistema necesarias para compilar mysqlclient y Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copiar el código del proyecto
COPY . /app/

# Dar permisos de ejecución al script de arranque
RUN chmod +x /app/docker/entrypoint.sh

# Exponer el puerto interno de Gunicorn
EXPOSE 8000

# Punto de entrada
ENTRYPOINT ["/app/docker/entrypoint.sh"]

