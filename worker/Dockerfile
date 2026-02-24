FROM python:3.9-slim

WORKDIR /app

# Instala dependências do sistema para o Postgres
RUN apt-get update && apt-get install -y \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala as bibliotecas Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o código da pasta atual para dentro do container
COPY . .