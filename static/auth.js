/* Autenticação Bearer do Carteirada: intercepta fetch/EventSource uma única vez,
   sem precisar alterar os outros arquivos JS. Carregado antes deles em index.html. */
(() => {
  const ATIVO = window.__CARTEIRADA_AUTH__ === true;
  const CHAVE = "carteirada_token";
  let token = "";
  try { token = localStorage.getItem(CHAVE) || ""; } catch (e) {}
  const fetchOriginal = window.fetch.bind(window);
  let telaLogin = null;
  let enviando = false;

  function mostrarLogin() {
    if (!ATIVO || telaLogin) return;
    token = "";
    try { localStorage.removeItem(CHAVE); } catch (e) {}
    const shell = document.getElementById("app-shell");
    if (shell) shell.style.display = "none";

    const overlay = document.createElement("div");
    overlay.id = "carteirada-login";
    overlay.style.cssText = "position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;background:#0d1117;color:#e6edf3;font:15px system-ui,-apple-system,sans-serif;padding:20px";
    overlay.innerHTML =
      '<form style="width:100%;max-width:340px;background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px;box-shadow:0 16px 48px #0008">' +
      '<div style="font-size:22px;font-weight:700;color:#ffb000;margin-bottom:6px">Carteirada</div>' +
      '<div style="color:#8b949e;margin-bottom:22px">Acesso restrito</div>' +
      '<label style="display:block;font-size:12px;color:#8b949e;margin-bottom:6px">Usuário</label>' +
      '<input name="usuario" value="admin" readonly style="width:100%;box-sizing:border-box;background:#0d1117;border:1px solid #30363d;border-radius:8px;color:#8b949e;padding:10px 12px;font:inherit;margin-bottom:16px">' +
      '<label style="display:block;font-size:12px;color:#8b949e;margin-bottom:6px">Senha</label>' +
      '<input name="senha" type="password" autocomplete="current-password" autofocus required style="width:100%;box-sizing:border-box;background:#0d1117;border:1px solid #30363d;border-radius:8px;color:#e6edf3;padding:10px 12px;font:inherit;margin-bottom:14px">' +
      '<div data-erro style="color:#ff7b72;font-size:13px;min-height:18px;margin-bottom:8px"></div>' +
      '<button type="submit" style="width:100%;background:#ffb000;color:#0d1117;border:0;border-radius:8px;padding:11px;font:600 15px inherit;cursor:pointer">Entrar</button>' +
      '</form>';
    document.body.appendChild(overlay);
    telaLogin = overlay;

    overlay.querySelector("form").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (enviando) return;
      enviando = true;
      const erro = overlay.querySelector("[data-erro]");
      erro.textContent = "";
      try {
        const r = await fetchOriginal("/api/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ usuario: "admin", senha: overlay.querySelector("[name=senha]").value })
        });
        const d = await r.json();
        if (!r.ok || !d.token) throw new Error(d.erro || "Não foi possível entrar.");
        try { localStorage.setItem(CHAVE, d.token); } catch (e) {}
        window.location.reload();
      } catch (e) {
        erro.textContent = e.message || "Usuário ou senha inválidos.";
        enviando = false;
      }
    });
  }

  if (ATIVO) {
    window.fetch = function (recurso, opcoes = {}) {
      const headers = new Headers(recurso instanceof Request ? recurso.headers : (opcoes.headers || undefined));
      if (token) headers.set("Authorization", "Bearer " + token);
      return fetchOriginal(recurso, Object.assign({}, opcoes, { headers })).then((resp) => {
        if (resp.status === 401) mostrarLogin();
        return resp;
      });
    };

    const EventSourceOriginal = window.EventSource;
    window.EventSource = function (url, config) {
      const sep = String(url).includes("?") ? "&" : "?";
      return new EventSourceOriginal(token ? String(url) + sep + "token=" + encodeURIComponent(token) : url, config);
    };
    window.EventSource.prototype = EventSourceOriginal.prototype;
    Object.setPrototypeOf(window.EventSource, EventSourceOriginal);

    if (!token) mostrarLogin();
  }
})();
