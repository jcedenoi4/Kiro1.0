# ── VinoTech App ──────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# Dependencias del sistema necesarias para pyarrow y pymonetdb
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente
COPY . .

# Puerto de NiceGUI
EXPOSE 8080

# Arrancar la aplicación
CMD ["python", "-m", "app.main"]
