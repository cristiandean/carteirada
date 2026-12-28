# Etapa 1: instala só as dependências de produção da ponte de WhatsApp
FROM node:22-bookworm-slim AS whatsapp-deps
WORKDIR /build/whatsapp
COPY whatsapp/package.json whatsapp/package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

# Imagem final: Python 3.12 + PyMuPDF + binário Node e node_modules da ponte
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8765 \
    CARTEIRADA_REDE=0.0.0.0 \
    CARTEIRADA_DB_PATH=/app/data/carteirada.db \
    CARTEIRADA_BOLSA_DB_PATH=/app/data/bolsa.db

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Apenas o runtime Node (npm não é necessário em execução)
COPY --from=whatsapp-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=whatsapp-deps /build/whatsapp/node_modules /app/whatsapp/node_modules

COPY . .
RUN mkdir -p /app/data

EXPOSE 8765
CMD ["python", "app.py"]
