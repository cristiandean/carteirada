# Carteirada no Docker

A imagem contém todo o código da aplicação, construída a partir do `Dockerfile`.
Os dados (bancos SQLite, caches e sessão do WhatsApp) ficam fora da imagem, em `./data`, para sobreviver a atualizações.

## Dependências

O app usa principalmente a biblioteca padrão do Python 3.12. `requirements.txt` instala `pymupdf`, usado para extrair texto de PDFs em `src/documentos.py` (com fallback se ausente).

A ponte opcional de WhatsApp (`whatsapp/ponte.mjs`, Baileys) **está incluída**, instalada em build multi-stage a partir de `whatsapp/package-lock.json` com `npm ci --omit=dev`. A imagem final contém apenas o binário `node` (v22) e o `node_modules` de produção — sem `npm`, sem cache de apt/pip e sem ferramentas de build.

## Autenticação (usuário `admin`)

A autenticação é ativada pela variável `CARTEIRADA_SENHA_HASH`, que recebe o **SHA-256 da senha** (nunca a senha em claro). Gere o hash:

```sh
printf 'SUA_SENHA' | shasum -a 256 | cut -d' ' -f1
```

- No navegador, ao abrir o app aparece a tela de login (`admin` + senha); após entrar, o token Bearer fica em `localStorage` e é enviado automaticamente em todas as requisições e no stream SSE.
- A sessão dura 30 dias e os tokens ficam só em memória (reiniciar o container pede login novamente).
- Para scripts/curl, é possível enviar diretamente o hash como Bearer:
  ```sh
  curl -H "Authorization: Bearer $(printf 'SUA_SENHA' | shasum -a 256 | cut -d' ' -f1)" http://homelab:8765/api/estado
  ```
- Se `CARTEIRADA_SENHA_HASH` estiver ausente/vazia, o app roda sem senha (comportamento original). Se estiver preenchida com valor inválido, o app **não inicia** (fail-closed) — substitua o placeholder do `compose.yaml`.
- O widget externo (Mac/Windows/Chrome) consulta `/api/widget` sem Bearer; com autenticação ativa ele deixará de receber dados até ser adaptado.

## Instalação no ZimaOS (atualização pelo painel)

1. No GitHub, deixe o pacote **GHCR** (`ghcr.io/cristiandean/carteirada`) como **Public** em *Packages → Package settings*.
2. No ZimaOS, crie a pasta de dados (ex.: `/DATA/AppData/carteirada/data`) e copie seus bancos existentes para ela.
3. Instale o app no painel usando o `compose.yaml` deste repositório (imagem `ghcr.io/cristiandean/carteirada:latest`, bind `./data:/app/data`) e **substitua `CARTEIRADA_SENHA_HASH` pelo hash da sua senha**.
4. A cada push na `main`, o GitHub Actions publica uma nova imagem; no painel do ZimaOS basta clicar em **Atualizar**.

A porta `8765` é publicada na rede, mas protegida pelo login `admin` + senha. Para mais segurança, exponha somente via VPN/Tailscale ou proxy reverso.

## Build e teste local

```sh
docker compose -f compose.yaml -f compose.local.yaml up -d --build
# ou apenas:
docker build -t carteirada:local .
docker run --rm -e CARTEIRADA_SENHA_HASH="<sha256>" -p 127.0.0.1:18765:8765 carteirada:local
```

Acesse `http://127.0.0.1:8765` (compose) ou `http://127.0.0.1:18765` (docker run).
Testes: `python3 -m unittest discover -s tests`.
