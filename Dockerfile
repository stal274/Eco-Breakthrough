FROM python:3.11-slim

# Установка системных библиотек для работы графического окна Pygame на Linux
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
    libfreetype6-dev libportmidi-dev x11-apps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python -m database.seed_data

ENV DISPLAY=:0
CMD ["python", "main.py"]
