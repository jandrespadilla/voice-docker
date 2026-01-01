FROM python:3.9-slim

# 1. Instalar dependencias del sistema (Audio y compiladores)
# portaudio19-dev: Para PyAudio
# libmariadb-dev & gcc: Para compilar el conector de MariaDB
# alsa-utils: Utilidades de audio básicas
RUN apt-get update && apt-get install -y \
    gcc \
    portaudio19-dev \
    libmariadb-dev \
    alsa-utils \
    && rm -rf /var/lib/apt/lists/*

# 2. Configurar directorio de trabajo
WORKDIR /app

# 3. Copiar requirements e instalar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copiar el código
COPY main.py .

# 5. Comando de inicio (con output sin buffer para ver logs al instante)
CMD ["python", "-u", "main.py"]
