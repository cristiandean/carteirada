FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8765 \
    CARTEIRADA_REDE=0.0.0.0 \
    CARTEIRADA_DB_PATH=/app/data/carteirada.db \
    CARTEIRADA_BOLSA_DB_PATH=/app/data/bolsa.db

WORKDIR /app

# Dependências Python (PyMuPDF para leitura de PDFs; o resto é stdlib)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /app/data

EXPOSE 8765
CMD ["python", "app.py"]
