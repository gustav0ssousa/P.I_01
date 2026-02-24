FROM python:3.10-slim

WORKDIR /app

# Instala dependências do sistema
RUN apt-get update --fix-missing && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-por \
    poppler-utils \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia tudo
COPY . .

EXPOSE 8501

# ATENÇÃO AQUI: O comando agora aponta para app/main.py
CMD ["streamlit", "run", "app/main.py", "--server.address=0.0.0.0"]