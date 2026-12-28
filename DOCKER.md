# Carteirada no Docker

A imagem contém todo o código da aplicação, construída a partir do `Dockerfile`.
Os dados (bancos SQLite, caches e sessão do WhatsApp) ficam fora da imagem, em `./data`, para sobreviver a atualizações.

## Dependências

O app usa principalmente a biblioteca padrão do Python 3.12. `requirements.txt` instala `pymupdf`, usado para extrair texto de PDFs em `src/documentos.py` (com fallback se ausente).

A ponte opcional de WhatsApp (`whatsapp/ponte.mjs`, Baileys) **está incluída**, instalada em build multi-stage a partir de `whatsapp/package-lock.json` com `npm ci --omit=dev`. A imagem final contém apenas o binário `node` (v22) e o `node_modules` de produção — sem `npm`, sem cache de apt/pip e sem ferramentas de build.

## Instalação no ZimaOS (atualização pelo painel)

1. No GitHub, deixe o pacote **GHCR** (`ghcr.io/cristiandean/carteirada`) como **Public** em *Packages → Package settings*.
2. No ZimaOS, crie a pasta de dados (ex.: `/DATA/AppData/carteirada/data`) e copie seus bancos existentes para ela.
3. Instale o app no painel usando o `compose.yaml` deste repositório (imagem `ghcr.io/cristiandean/carteirada:latest`, bind `./data:/app/data`).
4. A cada push na `main`, o GitHub Actions publica uma nova imagem; no painel do ZimaOS basta clicar em **Atualizar**.

A porta `8765` fica presa a `127.0.0.1` porque o app não tem senha. Para acessar de outros aparelhos, use VPN/Tailscale ou proxy reverso com autenticação antes de alterar o bind.

## Build e teste local

```sh
docker compose -f compose.yaml -f compose.local.yaml up -d --build
# ou apenas:
docker build -t carteirada:local .
docker run --rm -p 127.0.0.1:18765:8765 carteirada:local
```

Acesse `http://127.0.0.1:8765` (compose) ou `http://127.0.0.1:18765` (docker run).
