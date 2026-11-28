
# Imagen base de Python
FROM python:3.13.7-slim

LABEL org.opencontainers.image.source="https://github.com/jcgonzales86/smart-parking-TIC"
LABEL org.opencontainers.image.description="Smart Parking TIC - IoT monitoring dashboard"

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PARKING_DATA_FILE=/app/data/parking.json

# Directorio de trabajo
WORKDIR /app

# Copiar e instalar dependencias
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copiar el dashboard
COPY app.py .
COPY .streamlit/ .streamlit/

# Crear directorio de datos
RUN mkdir -p /app/data

# Puerto de Streamlit
EXPOSE 8501

# Verificar el estado del servicio
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"

# Ejecutar el dashboard
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
