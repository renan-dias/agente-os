#!/usr/bin/python3
"""AGENTE/OS 0.2 — Aprendiz: registra localmente quais apps você usa (e, se você ligar, os comandos do terminal).
Nada sai do computador. Os dados ficam em ~/.agenteos/uso.db e geram sugestões de rotinas no painel Aprendizado."""
import os, sys, time, sqlite3, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C
from Xlib import display, X

DB = os.path.join(C.DIR, "uso.db"); LOG_CMD = os.path.join(C.DIR, "comandos.log"); FLAG_CMD = os.path.join(C.DIR, "aprender-comandos")
SENSIVEL = re.compile(r"(senha|password|passwd|token|secret|chave|api[_-]?key)", re.I)

def janela_ativa(d):
    raiz = d.screen().root
    try:
        w = raiz.get_full_property(d.intern_atom("_NET_ACTIVE_WINDOW"), X.AnyPropertyType).value[0]
        jan = d.create_resource_object("window", w)
        cls = jan.get_wm_class() or ("", "")
        nome = jan.get_full_property(d.intern_atom("_NET_WM_NAME"), 0)
        titulo = nome.value.decode("utf-8", "replace") if nome else ""
        app = (cls[0] or cls[1] or "").lower()
        if app.startswith("crx_") or "agenteos" in (cls[1] or "").lower(): app = (cls[1] or app).lower()
        return app, titulo[:120]
    except Exception:
        return None, None

def main():
    C.garantir_dirs(); con = sqlite3.connect(DB, timeout=5)
    con.execute("CREATE TABLE IF NOT EXISTS uso(ts REAL, app TEXT, titulo TEXT, seg REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS comandos(ts REAL, cmd TEXT)"); con.commit()
    d = display.Display(); acc = {}; ult_flush = time.time(); pos_log = 0; anunciado = 0
    while True:
        time.sleep(5)
        cfg = C.ler()["aprender"]
        if cfg.get("comandos"):
            if not os.path.exists(FLAG_CMD): open(FLAG_CMD, "w").close()
        elif os.path.exists(FLAG_CMD): os.remove(FLAG_CMD)
        if cfg.get("apps", True):
            app, titulo = janela_ativa(d)
            if app and app not in ("xfdesktop", "xfce4-panel", "plank", "conky"):
                a = acc.setdefault(app, [titulo, 0.0]); a[0] = titulo; a[1] += 5
        if time.time() - ult_flush >= 60:
            agora = time.time()
            for app, (titulo, seg) in acc.items(): con.execute("INSERT INTO uso VALUES(?,?,?,?)", (agora, app, titulo if not SENSIVEL.search(titulo or "") else "", seg))
            if os.path.exists(LOG_CMD):
                with open(LOG_CMD, encoding="utf-8", errors="replace") as f:
                    f.seek(pos_log if pos_log <= os.path.getsize(LOG_CMD) else 0); linhas = f.readlines(); pos_log = f.tell()
                for l in linhas:
                    cmd = re.sub(r"^\s*\d+\s+", "", l).strip()
                    if cmd and not SENSIVEL.search(cmd): con.execute("INSERT INTO comandos VALUES(?,?)", (agora, cmd[:200]))
            con.commit()
            if acc and agora - anunciado > 600:
                top = max(acc.items(), key=lambda kv: kv[1][1])[0]
                C.evento("aprendiz", "aprendendo", f"registrei {len(acc)} app(s) no último minuto (mais usado: {top})"); anunciado = agora
            acc = {}; ult_flush = agora

if __name__ == "__main__":
    main()
