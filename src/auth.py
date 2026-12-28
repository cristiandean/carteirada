"""Autenticação simples via Bearer para o Carteirada quando exposto na rede.

Ativada somente com CARTEIRADA_SENHA_HASH definida no ambiente: o valor é o
SHA-256 em hexadecimal da senha do usuário ``admin`` (a senha em claro nunca
fica no código, no compose nem na imagem).

Sem a variável, o comportamento original (sem senha) é mantido. Com a variável
inválida, o acesso é negado (fail-closed) e o aviso é exibido na inicialização.
"""
import hashlib
import hmac
import os
import re
import secrets
import threading
import time

USUARIO = "admin"
_BRUTO = os.environ.get("CARTEIRADA_SENHA_HASH", "").strip()
_HASH = _BRUTO[7:].strip().lower() if _BRUTO.lower().startswith("sha256:") else _BRUTO.lower()
HASH_VALIDA = bool(re.fullmatch(r"[0-9a-f]{64}", _HASH))
_TTL = 30 * 24 * 3600  # 30 dias
_TOKENS: dict = {}
_LOCK = threading.Lock()


def ativo() -> bool:
    return bool(_BRUTO)


def verificar_senha(senha) -> bool:
    if not ativo() or not HASH_VALIDA or not isinstance(senha, str):
        return False
    return hmac.compare_digest(hashlib.sha256(senha.encode("utf-8")).hexdigest(), _HASH)


def emitir_token() -> str:
    token = secrets.token_urlsafe(32)
    agora = time.time()
    with _LOCK:
        for chave, exp in list(_TOKENS.items()):
            if exp < agora:
                del _TOKENS[chave]
        _TOKENS[token] = agora + _TTL
    return token


def autorizado(token: str) -> bool:
    """Aceita um token emitido no login ou o próprio SHA-256 da senha (para scripts/curl)."""
    if not ativo():
        return True
    if not HASH_VALIDA or not token:
        return False
    if hmac.compare_digest(token.strip().lower(), _HASH):
        return True
    agora = time.time()
    with _LOCK:
        exp = _TOKENS.get(token)
        if not exp:
            return False
        if exp < agora:
            del _TOKENS[token]
            return False
        return True
