"""Testes da autenticação Bearer (CARTEIRADA_SENHA_HASH)."""
import hashlib
import importlib
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import auth


class TestAuth(unittest.TestCase):
    def _carregar(self, valor):
        env = dict(os.environ)
        env.pop("CARTEIRADA_SENHA_HASH", None)
        if valor is not None:
            env["CARTEIRADA_SENHA_HASH"] = valor
        with patch.dict(os.environ, env, clear=True):
            return importlib.reload(auth)

    def tearDown(self):
        self._carregar(None)

    def test_sem_variavel_autenticacao_desligada(self):
        m = self._carregar(None)
        self.assertFalse(m.ativo())
        self.assertTrue(m.autorizado(""))

    def test_senha_correta_e_incorreta(self):
        h = hashlib.sha256(b"senha-forte").hexdigest()
        m = self._carregar(h)
        self.assertTrue(m.ativo())
        self.assertTrue(m.verificar_senha("senha-forte"))
        self.assertFalse(m.verificar_senha("outra"))
        self.assertFalse(m.verificar_senha(None))
        self.assertTrue(m.autorizado(h))            # Bearer direto com o hash
        self.assertFalse(m.autorizado("errado"))
        self.assertFalse(m.autorizado(""))

    def test_prefixo_sha256(self):
        h = hashlib.sha256(b"abc").hexdigest()
        m = self._carregar("sha256:" + h.upper())
        self.assertTrue(m.HASH_VALIDA)
        self.assertTrue(m.verificar_senha("abc"))

    def test_token_emitido_no_login(self):
        m = self._carregar(hashlib.sha256(b"abc").hexdigest())
        tok = m.emitir_token()
        self.assertTrue(m.autorizado(tok))
        self.assertFalse(m.autorizado(tok + "x"))

    def test_hash_invalido_nega_acesso(self):
        m = self._carregar("SUBSTITUA_PELO_SHA256_DA_SUA_SENHA")
        self.assertTrue(m.ativo())
        self.assertFalse(m.HASH_VALIDA)
        self.assertFalse(m.verificar_senha("qualquer"))
        self.assertFalse(m.autorizado("qualquer"))


if __name__ == "__main__":
    unittest.main()
