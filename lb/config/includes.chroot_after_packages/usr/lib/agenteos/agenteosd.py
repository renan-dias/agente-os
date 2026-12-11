#!/usr/bin/python3
"""AGENTE/OS 0.3 — agenteosd: serviço do usuário que liga tudo.
Serve a interface (painéis, OOBE, gerenciador de modelos, Pixel Agents) em http://127.0.0.1:7700 e a API
usada pelo Núcleo (fork do OpenClaw), pela barra do chacoalhar, pelo Aprendiz e pelo cron."""
import os, sys, json, time, threading, queue, subprocess, shutil, socket, re, uuid, sqlite3, glob, collections
import urllib.request, urllib.parse, urllib.error, secrets, datetime, mimetypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C
import v03

C.garantir_dirs()
EVENTOS = collections.deque(maxlen=600)
ASSINANTES = []
DOWNLOADS = {}
PERFIL_JOBS = {}
CPU = {"pct": 0.0}

# ------------------------------------------------------------------ eventos
def publicar(ev):
    ev.setdefault("ts", time.time()); ev.setdefault("id", uuid.uuid4().hex[:10])
    EVENTOS.append(ev)
    try:
        with open(C.EVENTOS, "a", encoding="utf-8") as f: f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    except Exception: pass
    for q in list(ASSINANTES):
        try: q.put_nowait(ev)
        except Exception: pass

def carregar_eventos():
    try:
        with open(C.EVENTOS, encoding="utf-8") as f: linhas = f.readlines()[-400:]
        for l in linhas:
            try: EVENTOS.append(json.loads(l))
            except Exception: pass
        if os.path.getsize(C.EVENTOS) > 4_000_000:
            with open(C.EVENTOS, "w", encoding="utf-8") as f: f.writelines(linhas)
    except Exception: pass

def ev(agente, tipo, texto="", **kw):
    d = {"agente": agente, "tipo": tipo, "texto": str(texto)[:400]}; d.update(kw); publicar(d)

# ------------------------------------------------------------------ utilitários
def http_json(url, dados=None, headers=None, timeout=10, metodo=None):
    h = {"Content-Type": "application/json", "User-Agent": "AGENTE-OS/0.2"}; h.update(headers or {})
    req = urllib.request.Request(url, data=json.dumps(dados).encode() if dados is not None else None, headers=h, method=metodo)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode() or "null")

def vivo(url, timeout=1.2):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r: return r.status < 500
    except urllib.error.HTTPError as e: return e.code < 500
    except Exception: return False

def systemctl(*args, t=20):
    return C.sh(["systemctl", "--user"] + list(args), t=t)

def unidade_ativa(u):
    return systemctl("is-active", u, t=4) == "active"

def amostrar_cpu():
    def ler():
        v = [int(x) for x in open("/proc/stat").readline().split()[1:]]
        return sum(v), v[3] + v[4]
    a = ler()
    while True:
        time.sleep(2)
        try:
            b = ler(); tot, idle = b[0] - a[0], b[1] - a[1]
            CPU["pct"] = round(100 * (1 - idle / tot), 1) if tot else 0; a = b
        except Exception: pass

def meminfo():
    m = {}
    for l in open("/proc/meminfo"):
        k, v = l.split(":"); m[k] = int(v.split()[0]) * 1024
    return m

def gpu():
    s = C.sh("lspci 2>/dev/null | grep -Ei 'vga|3d|display'", t=3)
    return s or "não detectada"

# ------------------------------------------------------------------ agentes
AGENTES = [
    {"id": "nucleo", "nome": "Núcleo", "papel": "agente principal (fork do OpenClaw)", "unidade": "agenteos-nucleo.service"},
    {"id": "escritor", "nome": "Escritor", "papel": "LLM local para escrita e conversa", "unidade": "agenteos-llm.service"},
    {"id": "navegador", "nome": "Navegador", "papel": "web agêntica pelo CDP"},
    {"id": "olho", "nome": "Olho", "papel": "recorte, OCR e blocos da tela"},
    {"id": "maos", "nome": "Mãos", "papel": "mouse e teclado"},
    {"id": "voz", "nome": "Voz", "papel": "fala (Piper)"},
    {"id": "ouvido", "nome": "Ouvido", "papel": "escuta (whisper.cpp)"},
    {"id": "agendador", "nome": "Agendador", "papel": "cron, agenda e rotinas"},
    {"id": "aprendiz", "nome": "Aprendiz", "papel": "aprende com o seu uso"},
]

def estado_agentes():
    agora = time.time(); ult = {}
    for e in EVENTOS: ult[e.get("agente")] = e
    out = []
    for a in AGENTES:
        e = ult.get(a["id"]); d = dict(a)
        d["ultimo"] = e
        trabalhando = bool(e and agora - e.get("ts", 0) < 12 and e.get("tipo") not in ("fim", "erro", "pronto"))
        d["estado"] = "trabalhando" if trabalhando else "ocioso"
        if a.get("unidade"):
            d["servico"] = "ativo" if unidade_ativa(a["unidade"]) else "parado"
        out.append(d)
    return out

def estado():
    c = C.ler(); m = meminfo()
    st = os.statvfs(os.path.expanduser("~"))
    llm_ok = vivo(f"http://127.0.0.1:{C.PORTA_LLM}/health")
    nuc_ok = vivo(f"http://127.0.0.1:{C.PORTA_NUCLEO}/healthz") or vivo(f"http://127.0.0.1:{C.PORTA_NUCLEO}/")
    cdp_ok = vivo(f"http://127.0.0.1:{C.PORTA_CDP}/json/version")
    return {
        "versao": C.VERSAO, "live": C.eh_live(), "oobe": os.path.exists(C.OOBE_FEITO),
        "agente": {"nome": c["nome"], "logo": c["logo"]}, "usuario": c.get("usuario") or os.environ.get("USER", ""),
        "cpu": CPU["pct"], "nucleos": os.cpu_count(),
        "ram": {"total": m["MemTotal"], "livre": m["MemAvailable"]},
        "disco": {"total": st.f_blocks * st.f_frsize, "livre": st.f_bavail * st.f_frsize},
        "uptime": float(open("/proc/uptime").read().split()[0]),
        "llm": {"ok": llm_ok, "modo": c["llm"]["modo"], "modelo": c["llm"]["modelo"], "nuvem": c["llm"]["nuvem"]},
        "nucleo": {"ok": nuc_ok, "ativo": c["nucleo"]["ativo"]},
        "navegador_agentico": cdp_ok,
        "voz": {"ok": os.path.exists(C.PIPER) and bool(C.voz_caminho(c["voz"]["voz"])), "voz": c["voz"]["voz"]},
        "ouvido": {"ok": os.path.exists(C.WHISPER_CLI) and bool(modelo_whisper())},
        "gpu": gpu(), "hora": time.time(),
    }

# ------------------------------------------------------------------ provedores de nuvem
PROVEDORES = {
    "openai": {"nome": "OpenAI", "base": "https://api.openai.com/v1", "modelo": "gpt-5-mini", "env": "OPENAI_API_KEY", "oc": "openai"},
    "anthropic": {"nome": "Anthropic", "base": "https://api.anthropic.com/v1", "modelo": "claude-sonnet-4-5", "env": "ANTHROPIC_API_KEY", "oc": "anthropic"},
    "gemini": {"nome": "Google Gemini", "base": "https://generativelanguage.googleapis.com/v1beta/openai", "modelo": "gemini-2.5-flash", "env": "GEMINI_API_KEY", "oc": "google"},
    "openrouter": {"nome": "OpenRouter", "base": "https://openrouter.ai/api/v1", "modelo": "openrouter/auto", "env": "OPENROUTER_API_KEY", "oc": "openrouter"},
}

def provedores():
    return C.ler_json(C.PROVEDORES, {})

def provedores_publico():
    p = provedores(); out = {}
    for k, info in PROVEDORES.items():
        d = dict(info); v = p.get(k, {})
        d["configurado"] = bool(v.get("chave")); d["modelo_escolhido"] = v.get("modelo") or info["modelo"]
        d["chave_fim"] = ("…" + v["chave"][-4:]) if v.get("chave") else ""
        out[k] = d
    return out

def salvar_provedor(k, chave=None, modelo=None, remover=False):
    p = provedores()
    if remover: p.pop(k, None)
    else:
        d = p.get(k, {})
        if chave: d["chave"] = chave.strip()
        if modelo: d["modelo"] = modelo.strip()
        p[k] = d
    C.gravar_json(C.PROVEDORES, p, modo=0o600)
    gerar_config_nucleo(reiniciar=True)

# ------------------------------------------------------------------ conversa
SISTEMA_RAPIDO = ("Você é {nome}, o agente do sistema AGENTE/OS, no computador de {usuario}. Personalidade: {pers}. "
                  "Responda sempre em português do Brasil, de forma clara e curta. Você ajuda a escrever, revisar, resumir, "
                  "traduzir e responder mensagens. Quando receber um TEXTO DA TELA, use-o como contexto.")

def destino_rapido():
    c = C.ler(); l = c["llm"]
    if l["modo"] == "nuvem" and l["nuvem"].get("provedor") in PROVEDORES:
        k = l["nuvem"]["provedor"]; info = PROVEDORES[k]; p = provedores().get(k, {})
        if p.get("chave"):
            return info["base"] + "/chat/completions", {"Authorization": "Bearer " + p["chave"]}, l["nuvem"].get("modelo") or p.get("modelo") or info["modelo"], info["nome"]
    return f"http://127.0.0.1:{C.PORTA_LLM}/v1/chat/completions", {}, "local", "LLM local"

def token_nucleo():
    try: return open(os.path.join(C.NUCLEO_DIR, "token")).read().strip()
    except Exception: return ""

def conversar(mensagens, modo="rapido", contexto=None, timeout=300):
    c = C.ler()
    sistema = SISTEMA_RAPIDO.format(nome=c["nome"], usuario=c.get("usuario") or "você", pers=c["personalidade"])
    msgs = [{"role": "system", "content": sistema}] + list(mensagens)
    if contexto:
        msgs[-1] = {"role": "user", "content": f"TEXTO DA TELA:\n\"\"\"\n{contexto[:6000]}\n\"\"\"\n\n{msgs[-1]['content']}"}
    t0 = time.time()
    if modo == "agente" and vivo(f"http://127.0.0.1:{C.PORTA_NUCLEO}/healthz"):
        ev("nucleo", "pensando", msgs[-1]["content"][:120])
        try:
            r = http_json(f"http://127.0.0.1:{C.PORTA_NUCLEO}/v1/chat/completions",
                          {"model": "openclaw", "messages": [m for m in msgs if m["role"] != "system"], "user": "agenteos-barra"},
                          headers={"Authorization": "Bearer " + token_nucleo()}, timeout=timeout)
            txt = re.sub(r"<think>.*?</think>", "", r["choices"][0]["message"].get("content") or "", flags=re.S).strip()
            if not txt: raise RuntimeError("resposta vazia do Núcleo")
            ev("nucleo", "fim", txt[:160], duracao=round(time.time() - t0, 1)); return {"texto": txt, "via": "Núcleo"}
        except Exception as e:
            ev("nucleo", "erro", f"Núcleo indisponível ({e}); usando o modo rápido")
    url, hdr, modelo, nome = destino_rapido()
    ev("escritor", "pensando", msgs[-1]["content"][:120], via=nome)
    try:
        r = http_json(url, {"model": modelo, "messages": msgs, "temperature": c["llm"]["temperatura"], "max_tokens": 900}, headers=hdr, timeout=timeout)
        txt = r["choices"][0]["message"].get("content") or ""
        txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
        ev("escritor", "fim", txt[:160], duracao=round(time.time() - t0, 1), via=nome)
        return {"texto": txt, "via": nome}
    except Exception as e:
        ev("escritor", "erro", str(e))
        return {"erro": f"Não consegui falar com o modelo ({nome}): {e}"}

# ------------------------------------------------------------------ modelos (estilo LM Studio)
def catalogo_modelos():
    return C.ler_json(os.path.join(C.SHARE, "catalogo-modelos.json"), {"modelos": []})["modelos"]

def modelos_locais():
    c = C.ler(); out = []
    for d, origem in ((C.MODELOS_SYS, "sistema"), (C.MODELOS_USER, "baixado")):
        for p in sorted(glob.glob(os.path.join(d, "*.gguf"))):
            out.append({"arquivo": os.path.basename(p), "tamanho": os.path.getsize(p), "origem": origem,
                        "ativo": c["llm"]["modo"] == "local" and c["llm"]["modelo"] == os.path.basename(p)})
    return out

def hf_buscar(q):
    url = "https://huggingface.co/api/models?" + urllib.parse.urlencode({"search": q, "filter": "gguf", "sort": "downloads", "direction": "-1", "limit": "24"})
    r = http_json(url, timeout=20)
    return [{"id": m["id"], "downloads": m.get("downloads", 0), "likes": m.get("likes", 0), "atualizado": m.get("lastModified", "")} for m in r]

def hf_arquivos(repo):
    r = http_json(f"https://huggingface.co/api/models/{urllib.parse.quote(repo, safe='/')}/tree/main", timeout=20)
    out = []
    for f in r:
        if f.get("type") == "file" and f["path"].endswith(".gguf"):
            tam = (f.get("lfs") or {}).get("size") or f.get("size", 0)
            q = re.search(r"(IQ\d_\w+|Q\d_K_[SML]|Q\d_K|Q\d_\d|Q\d|F16|BF16|F32)", f["path"], re.I)
            out.append({"arquivo": f["path"], "tamanho": tam, "quant": q.group(1).upper() if q else "", "mmproj": "mmproj" in f["path"].lower()})
    return sorted(out, key=lambda x: x["tamanho"])

def baixar_modelo(repo, arquivo, ativar=False):
    nome = os.path.basename(arquivo); did = re.sub(r"[^\w.-]", "_", nome)
    if did in DOWNLOADS and DOWNLOADS[did]["estado"] == "baixando": return did
    DOWNLOADS[did] = {"id": did, "repo": repo, "arquivo": nome, "baixado": 0, "total": 0, "estado": "baixando", "vel": 0}
    def run():
        d = DOWNLOADS[did]; destino = os.path.join(C.MODELOS_USER, nome); parte = destino + ".part"
        url = f"https://huggingface.co/{repo}/resolve/main/{urllib.parse.quote(arquivo)}"
        ev("escritor", "baixando", f"{repo} · {nome}")
        try:
            ini = os.path.getsize(parte) if os.path.exists(parte) else 0
            req = urllib.request.Request(url, headers={"User-Agent": "AGENTE-OS/0.2", **({"Range": f"bytes={ini}-"} if ini else {})})
            with urllib.request.urlopen(req, timeout=60) as r, open(parte, "ab" if ini and r.status == 206 else "wb") as f:
                if r.status != 206: ini = 0
                d["total"] = ini + int(r.headers.get("Content-Length", 0)); d["baixado"] = ini; t0 = time.time(); b0 = ini
                while True:
                    if d.get("cancelar"): raise RuntimeError("cancelado")
                    bloco = r.read(1 << 20)
                    if not bloco: break
                    f.write(bloco); d["baixado"] += len(bloco)
                    dt = time.time() - t0
                    if dt > 1: d["vel"] = (d["baixado"] - b0) / dt; t0 = time.time(); b0 = d["baixado"]
            os.replace(parte, destino); d["estado"] = "pronto"
            ev("escritor", "pronto", f"modelo baixado: {nome}")
            if ativar: ativar_modelo(nome)
        except Exception as e:
            d["estado"] = "erro"; d["erro"] = str(e); ev("escritor", "erro", f"download falhou: {e}")
    threading.Thread(target=run, daemon=True).start()
    return did

def ativar_modelo(nome, contexto=None, threads=None):
    if not C.modelo_caminho(nome): raise ValueError("modelo não encontrado")
    l = C.ler()["llm"]; l.update({"modo": "local", "modelo": nome})
    if contexto: l["contexto"] = int(contexto)
    if threads is not None: l["threads"] = int(threads)
    C.salvar({"llm": l})
    systemctl("restart", "agenteos-llm.service")
    gerar_config_nucleo(reiniciar=True)
    ev("escritor", "info", f"modelo ativo: {nome}")

def usar_nuvem(provedor, modelo):
    l = C.ler()["llm"]; l.update({"modo": "nuvem", "nuvem": {"provedor": provedor, "modelo": modelo}})
    C.salvar({"llm": l}); gerar_config_nucleo(reiniciar=True)
    ev("escritor", "info", f"usando nuvem: {provedor}/{modelo}")

# ------------------------------------------------------------------ Núcleo (OpenClaw nativo)
def gerar_config_nucleo(reiniciar=False):
    """Escreve ~/.agenteos/nucleo/openclaw.json a partir da configuração do AGENTE/OS."""
    c = C.ler(); os.makedirs(C.NUCLEO_DIR, mode=0o700, exist_ok=True); os.chmod(C.NUCLEO_DIR, 0o700)
    tok_p = os.path.join(C.NUCLEO_DIR, "token")
    if not os.path.exists(tok_p):
        with open(tok_p, "w") as f: f.write(secrets.token_urlsafe(24))
        os.chmod(tok_p, 0o600)
    tok = token_nucleo(); ws = os.path.join(C.NUCLEO_DIR, "workspace"); os.makedirs(ws, exist_ok=True)
    provs = provedores(); env = {}
    for k, v in provs.items():
        if v.get("chave") and k in PROVEDORES: env[PROVEDORES[k]["env"]] = v["chave"]
    ctx = int(c["llm"].get("contexto", 8192))
    primario = "local/local"; fallbacks = []
    if c["llm"]["modo"] == "nuvem" and c["llm"]["nuvem"].get("provedor") in PROVEDORES:
        k = c["llm"]["nuvem"]["provedor"]; primario = f"{PROVEDORES[k]['oc']}/{c['llm']['nuvem'].get('modelo') or PROVEDORES[k]['modelo']}"
        fallbacks = ["local/local"]
    cfg = {
        "gateway": {"mode": "local", "port": C.PORTA_NUCLEO, "bind": "loopback", "auth": {"mode": "token", "token": tok},
                    "http": {"endpoints": {"chatCompletions": {"enabled": True}}}},
        "env": {"vars": env},
        "agents": {"defaults": {"workspace": ws, "skipBootstrap": True, "model": {"primary": primario, "fallbacks": fallbacks}},
                   "entries": {"main": {"identity": {"name": c["nome"], "theme": c["personalidade"], "emoji": "●"}}}},
        "models": {"mode": "merge", "providers": {"local": {
            "baseUrl": f"http://127.0.0.1:{C.PORTA_LLM}/v1", "apiKey": "sem-chave", "api": "openai-completions",
            "request": {"allowPrivateNetwork": True},
            "models": [{"id": "local", "name": f"LLM local ({c['llm']['modelo']})", "contextWindow": ctx, "maxTokens": 1024,
                        "compat": {"supportsTools": True, "toolSchemaProfile": "llamacpp"}}]}}},
        "browser": {"enabled": True, "defaultProfile": "agentico",
                    "profiles": {"agentico": {"cdpUrl": f"http://127.0.0.1:{C.PORTA_CDP}"}},
                    **({"ssrfPolicy": {"allowedHostnames": c["navegador"]["hosts_permitidos"]}} if c.get("navegador", {}).get("hosts_permitidos") else {})},
        "plugins": {"allow": ["agenteos"], "load": {"paths": [C.P("/usr/lib/agenteos/nucleo-plugin")]},
                    "entries": {"agenteos": {"enabled": True, "hooks": {"allowConversationAccess": True}}}},
        "logging": {"level": "info"},
        # LLM local pequeno: só as ferramentas do AGENTE/OS + navegador (o prompt cabe no contexto);
        # modelos de nuvem recebem o catálogo completo do OpenClaw.
        "tools": {"profile": "full", "byProvider": {"local": {"profile": "minimal", "alsoAllow": [
            "agenteos_tela", "agenteos_mouse_teclado", "agenteos_falar", "agenteos_agenda", "agenteos_rotinas", "browser"]}}},
    }
    with open(os.path.join(C.NUCLEO_DIR, "openclaw.json"), "w", encoding="utf-8") as f: json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.chmod(os.path.join(C.NUCLEO_DIR, "openclaw.json"), 0o600)
    # arquivos de identidade do workspace (lidos pelo OpenClaw a cada sessão)
    ident = (f"# Identidade\n\nNome: {c['nome']}\nSistema: AGENTE/OS {C.VERSAO} (Linux, Debian 13)\nPersonalidade: {c['personalidade']}\n"
             f"Usuário: {c.get('usuario') or 'dono deste computador'}\nIdioma: português do Brasil\n")
    with open(os.path.join(ws, "IDENTITY.md"), "w", encoding="utf-8") as f: f.write(ident)
    agentes_md = os.path.join(ws, "AGENTS.md")
    modelo = C.P("/usr/share/agenteos/nucleo/AGENTS.md")
    if os.path.exists(modelo): shutil.copy(modelo, agentes_md)
    extras = {"SOUL.md": f"# Alma\n\nVocê é {c['nome']}, o agente nativo do AGENTE/OS. Seja {c['personalidade']}. Responda sempre em português do Brasil, curto e claro.\n",
              "USER.md": f"# Usuário\n\nNome: {c.get('usuario') or 'dono deste computador'}\nFuso: America/Sao_Paulo\n",
              "TOOLS.md": "# Ferramentas\n\nUse as ferramentas agenteos_* para tela, mouse/teclado, voz, agenda e rotinas; o navegador agêntico para a web.\n"}
    for nome, txt in extras.items():
        with open(os.path.join(ws, nome), "w", encoding="utf-8") as f: f.write(txt)
    if reiniciar and unidade_ativa("agenteos-nucleo.service"):
        systemctl("restart", "agenteos-nucleo.service")
    return cfg

def nucleo_painel_url():
    return f"http://127.0.0.1:{C.PORTA_NUCLEO}/#token={urllib.parse.quote(token_nucleo())}"

# ------------------------------------------------------------------ voz e escuta
VOZES_CATALOGO = [
    {"id": "pt_BR-faber-medium", "nome": "Faber (masculina, média)", "caminho": "pt/pt_BR/faber/medium"},
    {"id": "pt_BR-cadu-medium", "nome": "Cadu (masculina, média)", "caminho": "pt/pt_BR/cadu/medium"},
    {"id": "pt_BR-jeff-medium", "nome": "Jeff (masculina, média)", "caminho": "pt/pt_BR/jeff/medium"},
    {"id": "pt_BR-edresson-low", "nome": "Edresson (masculina, leve)", "caminho": "pt/pt_BR/edresson/low"},
]

def vozes():
    return [dict(v, pronta=bool(C.voz_caminho(v["id"]))) for v in VOZES_CATALOGO]

def baixar_voz(vid):
    v = [x for x in VOZES_CATALOGO if x["id"] == vid][0]; d = os.path.join(C.DIR, "vozes"); os.makedirs(d, exist_ok=True)
    for ext in ("onnx.json", "onnx"):
        url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{v['caminho']}/{vid}.{ext}"
        urllib.request.urlretrieve(url, os.path.join(d, f"{vid}.{ext}.part")); os.replace(os.path.join(d, f"{vid}.{ext}.part"), os.path.join(d, f"{vid}.{ext}"))

FALA_LOCK = threading.Lock()
def falar(texto, voz=None, esperar=False):
    def run():
        c = C.ler(); vz = C.voz_caminho(voz or c["voz"]["voz"]); txt = re.sub(r"[*_#`>]", "", texto)[:1500]
        ev("voz", "falando", txt[:120])
        with FALA_LOCK:
            wav = f"/tmp/agenteos-fala-{os.getuid()}.wav"
            try:
                if os.path.exists(C.PIPER) and vz:
                    esc = 1.0 / max(0.5, float(c["voz"].get("velocidade", 1.0)))
                    subprocess.run([C.PIPER, "-m", vz, "-f", wav, "--length-scale", str(esc)], input=txt.encode(), capture_output=True, timeout=120, check=True)
                else:
                    subprocess.run(["espeak-ng", "-v", "pt-br", "-w", wav, txt], capture_output=True, timeout=60)
                tocador = shutil.which("pw-play") or shutil.which("paplay") or shutil.which("aplay")
                if tocador: subprocess.run([tocador, wav], capture_output=True, timeout=180)
                ev("voz", "fim", "")
            except Exception as e:
                ev("voz", "erro", str(e))
    if esperar: run()
    else: threading.Thread(target=run, daemon=True).start()

def sintetizar_arquivo(texto, destino):
    c = C.ler(); vz = C.voz_caminho(c["voz"]["voz"])
    subprocess.run([C.PIPER, "-m", vz, "-f", destino], input=texto.encode(), capture_output=True, timeout=120, check=True)
    return destino

def modelo_whisper():
    nome = C.ler()["voz"].get("whisper", "ggml-tiny.bin")
    for d in (os.path.join(C.DIR, "whisper"), os.path.join(C.SHARE, "whisper")):
        if os.path.exists(os.path.join(d, nome)): return os.path.join(d, nome)
    return None

def transcrever(wav):
    m = modelo_whisper()
    if not (m and os.path.exists(C.WHISPER_CLI)): raise RuntimeError("whisper.cpp ou modelo ausente")
    ev("ouvido", "ouvindo", "transcrevendo")
    r = subprocess.run([C.WHISPER_CLI, "-m", m, "-l", "pt", "-nt", "-np", "-t", str(max(1, (os.cpu_count() or 2) - 1)), "-f", wav],
                       capture_output=True, text=True, timeout=300)
    txt = " ".join(r.stdout.split()).strip(); ev("ouvido", "fim", txt[:120]); return txt

def ouvir(segundos=5):
    wav = f"/tmp/agenteos-ouvir-{os.getuid()}.wav"
    ev("ouvido", "ouvindo", f"gravando {segundos}s")
    rec = shutil.which("arecord")
    subprocess.run([rec, "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", "-d", str(int(segundos)), wav], timeout=segundos + 10)
    return transcrever(wav)

# ------------------------------------------------------------------ tarefas (cron) e rotinas
TAREFAS = os.path.join(C.DIR, "tarefas.json"); ROTINAS = os.path.join(C.DIR, "rotinas.json")
AGENDA = os.path.join(C.DIR, "agenda.json"); HIST = os.path.join(C.DIR, "historico.jsonl")

def sincronizar_cron():
    """Mantém um bloco do AGENTE/OS no crontab do usuário (o resto do crontab não é tocado)."""
    atual = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout if shutil.which("crontab") else ""
    fora = []; dentro = False
    for l in atual.splitlines():
        if l.startswith("# >>> AGENTE/OS"): dentro = True; continue
        if l.startswith("# <<< AGENTE/OS"): dentro = False; continue
        if not dentro: fora.append(l)
    bloco = ["# >>> AGENTE/OS (gerado pelo painel Tarefas; edite pelo painel)",
             "SHELL=/bin/bash", "PATH=/usr/local/bin:/usr/bin:/bin"]
    for t in C.ler_json(TAREFAS, []):
        if t.get("ativa", True): bloco.append(f"{t['quando']} /usr/bin/agenteos-executar tarefa {t['id']}")
    for r in C.ler_json(ROTINAS, []):
        g = r.get("gatilho", {})
        if r.get("ativa", True) and g.get("tipo") == "horario":
            bloco.append(f"{horario_para_cron(g.get('valor', '08:00'), g.get('dias', 'todos'))} /usr/bin/agenteos-executar rotina {r['id']}")
    bloco.append("# <<< AGENTE/OS")
    novo = "\n".join([l for l in fora if l.strip()] + bloco) + "\n"
    if shutil.which("crontab"):
        subprocess.run(["crontab", "-"], input=novo, text=True)
    return novo

def horario_para_cron(hhmm, dias="todos"):
    h, m = (hhmm.split(":") + ["0"])[:2]
    dow = {"todos": "*", "uteis": "1-5", "fds": "0,6"}.get(dias, dias)
    return f"{int(m)} {int(h)} * * {dow}"

def cron_valido(expr):
    return bool(re.fullmatch(r"(@(reboot|hourly|daily|weekly|monthly))|(([\d*/,\-]+\s+){4}[\d*/,\-a-zA-Z]+)", expr.strip()))

def executar_acao(a, origem=""):
    tipo, valor = a.get("tipo"), a.get("valor", "")
    if tipo == "comando":
        r = subprocess.run(valor, shell=True, capture_output=True, text=True, timeout=600); return (r.stdout + r.stderr)[-2000:]
    if tipo == "abrir":
        subprocess.Popen(["setsid", "-f", "sh", "-c", valor if " " in valor or "/" in valor else f"gtk-launch {valor} || {valor}"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return "aberto"
    if tipo == "falar": falar(valor, esperar=True); return "falado"
    if tipo == "notificar": C.notificar(C.ler()["nome"], valor); return "notificado"
    if tipo == "agente":
        r = conversar([{"role": "user", "content": valor}], modo="agente", timeout=900)
        txt = r.get("texto") or r.get("erro", ""); C.notificar(C.ler()["nome"], txt[:300]); return txt
    if tipo == "esperar": time.sleep(min(600, float(valor or 1))); return "ok"
    if tipo == "rotina": return executar_rotina(valor)
    return "ação desconhecida"

def historico(item):
    with open(HIST, "a", encoding="utf-8") as f: f.write(json.dumps(item, ensure_ascii=False) + "\n")

def executar_tarefa(tid):
    t = next((x for x in C.ler_json(TAREFAS, []) if x["id"] == tid), None)
    if not t: return "tarefa não encontrada"
    ev("agendador", "executando", f"tarefa: {t['nome']}")
    try: saida = executar_acao(t["acao"], "tarefa"); ok = True
    except Exception as e: saida = str(e); ok = False
    historico({"ts": time.time(), "tipo": "tarefa", "id": tid, "nome": t["nome"], "ok": ok, "saida": str(saida)[:500]})
    ev("agendador", "fim" if ok else "erro", f"{t['nome']}: {str(saida)[:100]}")
    return saida

def executar_rotina(rid):
    r = next((x for x in C.ler_json(ROTINAS, []) if x["id"] == rid), None)
    if not r: return "rotina não encontrada"
    ev("agendador", "executando", f"rotina: {r['nome']}"); saidas = []
    for i, p in enumerate(r.get("passos", [])):
        ev("agendador", "passo", f"{r['nome']} · passo {i + 1}: {p.get('tipo')} {str(p.get('valor', ''))[:60]}")
        try: saidas.append(str(executar_acao(p, "rotina"))[:300])
        except Exception as e: saidas.append("erro: " + str(e))
    historico({"ts": time.time(), "tipo": "rotina", "id": rid, "nome": r["nome"], "ok": True, "saida": " | ".join(saidas)[:500]})
    ev("agendador", "fim", f"rotina concluída: {r['nome']}")
    return saidas

def lembretes():
    avisados = set()
    while True:
        try:
            agora = datetime.datetime.now()
            for e in C.ler_json(AGENDA, []):
                ini = datetime.datetime.fromisoformat(e["inicio"]); antes = int(e.get("lembrete", 10))
                chave = e["id"] + e["inicio"]
                if chave not in avisados and ini - datetime.timedelta(minutes=antes) <= agora < ini + datetime.timedelta(minutes=1):
                    avisados.add(chave)
                    txt = f"{e['titulo']} às {ini.strftime('%H:%M')}" + (f" — {e['local']}" if e.get("local") else "")
                    C.notificar("Lembrete da agenda", txt, "x-office-calendar"); ev("agendador", "lembrete", txt)
                    if C.ler()["voz"]["ativa"]: falar(f"Lembrete: {txt}")
        except Exception: pass
        time.sleep(30)

def exportar_ics():
    linhas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AGENTE/OS//Agenda 0.2//PT"]
    for e in C.ler_json(AGENDA, []):
        ini = datetime.datetime.fromisoformat(e["inicio"]); fim = datetime.datetime.fromisoformat(e.get("fim") or e["inicio"]) if e.get("fim") else ini + datetime.timedelta(hours=1)
        linhas += ["BEGIN:VEVENT", f"UID:{e['id']}@agenteos", f"DTSTART:{ini.strftime('%Y%m%dT%H%M%S')}", f"DTEND:{fim.strftime('%Y%m%dT%H%M%S')}",
                   f"SUMMARY:{e['titulo']}", f"LOCATION:{e.get('local', '')}", f"DESCRIPTION:{e.get('notas', '')}", "END:VEVENT"]
    linhas.append("END:VCALENDAR")
    p = os.path.join(C.DIR, "agenda.ics")
    with open(p, "w", encoding="utf-8") as f: f.write("\r\n".join(linhas) + "\r\n")
    return p

# ------------------------------------------------------------------ aprendizado
USO_DB = os.path.join(C.DIR, "uso.db")
def db():
    con = sqlite3.connect(USO_DB, timeout=5)
    con.execute("CREATE TABLE IF NOT EXISTS uso(ts REAL, app TEXT, titulo TEXT, seg REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS comandos(ts REAL, cmd TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS rejeitadas(chave TEXT PRIMARY KEY)")
    return con

NOMES_APPS = {"chromium": "Chromium", "thunar": "Finder", "xfce4-terminal": "Terminal", "mousepad": "Editor de texto",
              "gnome-calendar": "Agenda", "evince": "Leitor de PDF", "rhythmbox": "Música", "libreoffice": "LibreOffice",
              "steam": "Steam", "agenteos-central": "Central", "navegador-agentico": "Navegador agêntico"}
DESKTOP_APPS = {"chromium": "chromium", "thunar": "thunar", "xfce4-terminal": "xfce4-terminal", "mousepad": "org.xfce.mousepad",
                "gnome-calendar": "org.gnome.Calendar", "evince": "org.gnome.Evince", "rhythmbox": "org.gnome.Rhythmbox3"}

def aprendizado():
    con = db(); agora = time.time(); semana = agora - 7 * 86400
    top = con.execute("SELECT app, SUM(seg) s FROM uso WHERE ts>? GROUP BY app ORDER BY s DESC LIMIT 10", (semana,)).fetchall()
    horas = con.execute("SELECT CAST(strftime('%H', ts, 'unixepoch', 'localtime') AS INT) h, SUM(seg) FROM uso WHERE ts>? GROUP BY h", (semana,)).fetchall()
    cmds = con.execute("SELECT cmd, COUNT(*) n FROM comandos WHERE ts>? GROUP BY cmd ORDER BY n DESC LIMIT 10", (semana,)).fetchall()
    total = con.execute("SELECT COUNT(*), MIN(ts) FROM uso").fetchone()
    return {"top": [{"app": a, "nome": NOMES_APPS.get(a, a), "seg": s} for a, s in top],
            "horas": {int(h): s for h, s in horas}, "comandos": [{"cmd": c, "n": n} for c, n in cmds],
            "amostras": total[0], "desde": total[1], "sugestoes": sugestoes(con), "config": C.ler()["aprender"]}

def sugestoes(con=None):
    con = con or db(); out = []; rej = {r[0] for r in con.execute("SELECT chave FROM rejeitadas")}
    # 1) app aberto sempre no mesmo horário -> rotina de abrir
    linhas = con.execute("""SELECT app, date(ts,'unixepoch','localtime') d, MIN(ts) FROM uso WHERE ts>? AND seg>=20 GROUP BY app, d""",
                         (time.time() - 21 * 86400,)).fetchall()
    por = collections.defaultdict(list)
    for app, d, t in linhas: por[app].append(datetime.datetime.fromtimestamp(t).hour)
    for app, hs in por.items():
        if len(hs) < 3 or app not in DESKTOP_APPS: continue
        h, n = collections.Counter(hs).most_common(1)[0]
        if n >= 3:
            ch = f"abrir:{app}:{h}"
            if ch not in rej:
                out.append({"chave": ch, "titulo": f"Abrir {NOMES_APPS.get(app, app)} às {h:02d}:00",
                            "motivo": f"Você abriu {NOMES_APPS.get(app, app)} perto das {h:02d}h em {n} dias diferentes.",
                            "rotina": {"nome": f"Abrir {NOMES_APPS.get(app, app)} às {h:02d}:00", "gatilho": {"tipo": "horario", "valor": f"{h:02d}:00", "dias": "uteis"},
                                       "passos": [{"tipo": "abrir", "valor": DESKTOP_APPS[app]}]}})
    # 2) comando repetido -> rotina manual (atalho)
    for cmd, n in con.execute("SELECT cmd, COUNT(*) n FROM comandos WHERE ts>? GROUP BY cmd HAVING n>=5 ORDER BY n DESC LIMIT 5", (time.time() - 14 * 86400,)):
        if len(cmd.split()) < 2: continue
        ch = "cmd:" + cmd
        if ch not in rej:
            out.append({"chave": ch, "titulo": f"Transformar “{cmd[:40]}” em rotina", "motivo": f"Você digitou esse comando {n} vezes em duas semanas.",
                        "rotina": {"nome": f"Atalho: {cmd[:30]}", "gatilho": {"tipo": "manual"}, "passos": [{"tipo": "comando", "valor": cmd}]}})
    # 3) início do dia: o primeiro app de cada manhã
    manhas = [hs for hs in por.values()]
    if len(linhas) >= 5 and "resumo-manha" not in rej:
        out.append({"chave": "resumo-manha", "titulo": "Resumo da manhã falado às 07:30",
                    "motivo": "Você usa o computador quase todo dia; o agente pode ler a agenda do dia em voz alta.",
                    "rotina": {"nome": "Resumo da manhã", "gatilho": {"tipo": "horario", "valor": "07:30", "dias": "uteis"},
                               "passos": [{"tipo": "agente", "valor": "Leia minha agenda de hoje e diga um resumo curto, em voz alta (use a ferramenta de fala)."}]}})
    return out

# ------------------------------------------------------------------ perfis de distribuição
def perfis():
    defs = C.ler_json(os.path.join(C.SHARE, "perfis.json"), {"perfis": []})["perfis"]
    inst = set(C.sh("dpkg-query -W -f='${Package} ${Status}\\n' 2>/dev/null | grep 'install ok installed' | cut -d' ' -f1", t=15).split())
    for p in defs:
        pk = [x.split(":")[0] for x in p.get("pacotes", [])]
        p["instalados"] = sum(1 for x in pk if x in inst); p["total"] = len(pk)
        j = PERFIL_JOBS.get(p["id"]); p["job"] = {k: v for k, v in j.items() if k != "proc"} if j else None
    return defs

def instalar_perfil(pid):
    if PERFIL_JOBS.get(pid, {}).get("estado") == "instalando": return
    log = os.path.join(C.DIR, f"perfil-{pid}.log")
    PERFIL_JOBS[pid] = {"estado": "instalando", "log": log, "inicio": time.time()}
    ev("agendador", "executando", f"instalando perfil {pid}")
    def run():
        with open(log, "w") as f:
            p = subprocess.Popen(["pkexec", "/usr/lib/agenteos/perfil-instalar", pid], stdout=f, stderr=subprocess.STDOUT)
            rc = p.wait()
        PERFIL_JOBS[pid]["estado"] = "pronto" if rc == 0 else "erro"; PERFIL_JOBS[pid]["rc"] = rc
        ev("agendador", "fim" if rc == 0 else "erro", f"perfil {pid}: {'instalado' if rc == 0 else 'falhou (código %d)' % rc}")
        perfis_c = set(C.ler().get("perfis", []))
        if rc == 0: perfis_c.add(pid); C.salvar({"perfis": sorted(perfis_c)})
    threading.Thread(target=run, daemon=True).start()

def log_perfil(pid):
    try: return open(os.path.join(C.DIR, f"perfil-{pid}.log"), errors="replace").read()[-6000:]
    except Exception: return ""

# ------------------------------------------------------------------ OOBE
def oobe_info():
    m = meminfo()
    return {"feito": os.path.exists(C.OOBE_FEITO), "config": C.ler(), "live": C.eh_live(),
            "logos": [l.rstrip("\n").split("\t") for l in open(os.path.join(C.LOGOS, "logos.txt"), encoding="utf-8")] if os.path.exists(os.path.join(C.LOGOS, "logos.txt")) else [],
            "vozes": vozes(), "modelos": modelos_locais(), "catalogo": catalogo_modelos(), "provedores": provedores_publico(),
            "perfis": C.ler_json(os.path.join(C.SHARE, "perfis.json"), {"perfis": []})["perfis"],
            "hardware": {"ram": m["MemTotal"], "cpus": os.cpu_count(), "gpu": gpu()}, "usuario_sistema": os.environ.get("USER", "")}

def oobe_concluir(d):
    passos = []
    novo = {k: d[k] for k in ("nome", "logo", "personalidade", "usuario", "aprender", "chacoalhar") if k in d}
    if "voz" in d: novo["voz"] = d["voz"]
    if "llm" in d: novo["llm"] = d["llm"]
    C.salvar(novo); passos.append("configuração salva")
    for k, v in (d.get("provedores") or {}).items():
        if v.get("chave"): salvar_provedor(k, v.get("chave"), v.get("modelo")); passos.append(f"conta {PROVEDORES[k]['nome']} conectada")
    gerar_config_nucleo(); passos.append("Núcleo configurado")
    systemctl("daemon-reload")
    systemctl("enable", "--now", "agenteos-llm.service"); passos.append("LLM local iniciado")
    if C.ler()["nucleo"]["ativo"]:
        systemctl("enable", "--now", "agenteos-nucleo.service"); passos.append("Núcleo iniciado")
    sincronizar_cron(); passos.append("agendador sincronizado")
    if d.get("baixar"): baixar_modelo(d["baixar"]["repo"], d["baixar"]["arquivo"], ativar=True); passos.append("download do modelo iniciado")
    pend = list(d.get("perfis_instalar") or [])
    if pend:
        def fila():
            for pid in pend:
                instalar_perfil(pid)
                while PERFIL_JOBS.get(pid, {}).get("estado") == "instalando": time.sleep(3)
        threading.Thread(target=fila, daemon=True).start(); passos.append("perfis na fila: " + ", ".join(pend))
    with open(C.OOBE_FEITO, "w") as f: f.write(time.strftime("%Y-%m-%d %H:%M:%S"))
    c = C.ler(); ev("nucleo", "pronto", f"{c['nome']} configurado")
    if c["voz"]["ativa"]: falar(f"Olá{', ' + c['usuario'] if c.get('usuario') else ''}! Eu sou {c['nome']}. Seu AGENTE barra O S está pronto. Chacoalhe o mouse quando precisar de mim.")
    return passos

# ------------------------------------------------------------------ controle (Mãos e Olho)
def controle(d):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import controle as K
    acao = d.get("acao"); ev("maos" if acao not in ("tela", "ler_tela", "encontrar") else "olho", "executando", f"{acao} {json.dumps({k: v for k, v in d.items() if k != 'acao'}, ensure_ascii=False)[:100]}")
    r = K.executar(d); ev("maos" if acao not in ("tela", "ler_tela", "encontrar") else "olho", "fim", str(r)[:120]); return r

def cdp_abas():
    try: return [{"titulo": t.get("title"), "url": t.get("url")} for t in http_json(f"http://127.0.0.1:{C.PORTA_CDP}/json/list", timeout=2) if t.get("type") == "page"]
    except Exception: return []

# ------------------------------------------------------------------ HTTP
def novo_id(): return uuid.uuid4().hex[:8]

class H(BaseHTTPRequestHandler):
    server_version = "agenteosd/0.3"
    def log_message(self, *a): pass

    def _host_ok(self):
        h = (self.headers.get("Host") or "").split(":")[0]
        return h in ("127.0.0.1", "localhost")

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False, default=str).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def _corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def do_OPTIONS(self):
        self.send_response(403); self.end_headers()

    def do_GET(self):
        if not self._host_ok(): return self._json({"erro": "host"}, 403)
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); p = u.path
        try:
            if p == "/api/estado": return self._json(estado())
            if p == "/api/agentes": return self._json({"agentes": estado_agentes(), "abas": cdp_abas()})
            if p == "/api/eventos":
                desde = float(q.get("desde", 0)); return self._json([e for e in EVENTOS if e.get("ts", 0) > desde][-300:])
            if p == "/api/eventos/stream": return self._sse()
            if p == "/api/config": return self._json(C.ler())
            if p == "/api/oobe": return self._json(oobe_info())
            if p == "/api/modelos": return self._json({"locais": modelos_locais(), "catalogo": catalogo_modelos(), "downloads": list(DOWNLOADS.values()),
                                                       "provedores": provedores_publico(), "llm": C.ler()["llm"], "ok": vivo(f"http://127.0.0.1:{C.PORTA_LLM}/health")})
            if p == "/api/modelos/hf": return self._json(hf_buscar(q.get("q", "gguf")))
            if p == "/api/modelos/hf/arquivos": return self._json(hf_arquivos(q["repo"]))
            if p == "/api/tarefas": return self._json({"tarefas": C.ler_json(TAREFAS, []), "historico": ultimos_hist(), "crontab": C.sh("crontab -l", t=5)})
            if p == "/api/rotinas": return self._json(C.ler_json(ROTINAS, []))
            if p == "/api/agenda": return self._json(sorted(C.ler_json(AGENDA, []), key=lambda e: e["inicio"]))
            if p == "/api/aprendizado": return self._json(aprendizado())
            if p == "/api/perfis": return self._json(perfis())
            if p == "/api/perfis/log": return self._json({"log": log_perfil(q["id"])})
            if p == "/api/vozes": return self._json(vozes())
            if p == "/api/nucleo": return self._json({"ok": vivo(f"http://127.0.0.1:{C.PORTA_NUCLEO}/healthz"), "painel": nucleo_painel_url(),
                                                      "servico": unidade_ativa("agenteos-nucleo.service"), "versao": C.sh([C.OPENCLAW, "--version"], t=10) if os.path.exists(C.OPENCLAW) else ""})
            if p.startswith("/api/v3/"):
                if not v03.get(self, p, q): return self._json({"erro": "rota desconhecida"}, 404)
                return
            if p.startswith("/logos/"):
                return self._arquivo(os.path.join(C.LOGOS, os.path.basename(p)))
            return self._estatico(p)
        except Exception as e:
            return self._json({"erro": str(e)}, 500)

    def do_POST(self):
        if not self._host_ok() or self.headers.get("X-AgenteOS") != "1": return self._json({"erro": "proibido"}, 403)
        p = urllib.parse.urlparse(self.path).path
        try: d = self._corpo()
        except Exception: return self._json({"erro": "json inválido"}, 400)
        try:
            if p == "/api/evento": publicar(d); return self._json({"ok": True})
            if p == "/api/conversar":
                return self._json(conversar(d.get("mensagens") or [{"role": "user", "content": d.get("texto", "")}], d.get("modo", "rapido"), d.get("contexto")))
            if p == "/api/config": return self._json(C.salvar(d))
            if p == "/api/oobe/concluir": return self._json({"passos": oobe_concluir(d)})
            if p == "/api/oobe/refazer":
                try: os.remove(C.OOBE_FEITO)
                except Exception: pass
                return self._json({"ok": True})
            if p == "/api/modelos/baixar": return self._json({"id": baixar_modelo(d["repo"], d["arquivo"], d.get("ativar", False))})
            if p == "/api/modelos/cancelar": DOWNLOADS.get(d["id"], {})["cancelar"] = True; return self._json({"ok": True})
            if p == "/api/modelos/ativar": ativar_modelo(d["arquivo"], d.get("contexto"), d.get("threads")); return self._json({"ok": True})
            if p == "/api/modelos/remover":
                f = os.path.join(C.MODELOS_USER, os.path.basename(d["arquivo"]))
                if os.path.exists(f): os.remove(f)
                return self._json({"ok": True})
            if p == "/api/modelos/nuvem": usar_nuvem(d["provedor"], d.get("modelo") or PROVEDORES[d["provedor"]]["modelo"]); return self._json({"ok": True})
            if p == "/api/modelos/parametros":
                l = C.ler()["llm"]; l.update({k: d[k] for k in ("contexto", "threads", "temperatura") if k in d}); C.salvar({"llm": l})
                systemctl("restart", "agenteos-llm.service"); gerar_config_nucleo(reiniciar=True); return self._json({"ok": True})
            if p == "/api/provedores":
                salvar_provedor(d["id"], d.get("chave"), d.get("modelo"), d.get("remover", False)); return self._json(provedores_publico())
            if p == "/api/provedores/testar":
                k = d["id"]; info = PROVEDORES[k]; ch = provedores().get(k, {}).get("chave")
                try:
                    r = http_json(info["base"] + "/models", headers={"Authorization": "Bearer " + (ch or "")}, timeout=15)
                    return self._json({"ok": True, "modelos": [m.get("id") for m in (r.get("data") or [])][:40]})
                except Exception as e: return self._json({"ok": False, "erro": str(e)})
            if p == "/api/tarefas":
                ts = C.ler_json(TAREFAS, [])
                if d.get("remover"): ts = [t for t in ts if t["id"] != d["id"]]
                else:
                    if not cron_valido(d["quando"]): return self._json({"erro": "expressão cron inválida"}, 400)
                    t = next((x for x in ts if x["id"] == d.get("id")), None)
                    if t: t.update({k: d[k] for k in ("nome", "quando", "acao", "ativa") if k in d})
                    else: ts.append({"id": novo_id(), "nome": d["nome"], "quando": d["quando"], "acao": d["acao"], "ativa": d.get("ativa", True), "criada": time.time()})
                C.gravar_json(TAREFAS, ts); sincronizar_cron(); ev("agendador", "info", "tarefas atualizadas"); return self._json(ts)
            if p == "/api/tarefas/executar":
                threading.Thread(target=executar_tarefa, args=(d["id"],), daemon=True).start(); return self._json({"ok": True})
            if p == "/api/rotinas":
                rs = C.ler_json(ROTINAS, [])
                if d.get("remover"): rs = [r for r in rs if r["id"] != d["id"]]
                else:
                    r = next((x for x in rs if x["id"] == d.get("id")), None)
                    if r: r.update({k: d[k] for k in ("nome", "gatilho", "passos", "ativa") if k in d})
                    else: rs.append({"id": novo_id(), "nome": d["nome"], "gatilho": d.get("gatilho", {"tipo": "manual"}), "passos": d.get("passos", []),
                                     "ativa": d.get("ativa", True), "origem": d.get("origem", "usuario"), "criada": time.time()})
                C.gravar_json(ROTINAS, rs); sincronizar_cron(); return self._json(rs)
            if p == "/api/rotinas/executar":
                threading.Thread(target=executar_rotina, args=(d["id"],), daemon=True).start(); return self._json({"ok": True})
            if p == "/api/rotinas/login":
                for r in C.ler_json(ROTINAS, []):
                    if r.get("ativa", True) and r.get("gatilho", {}).get("tipo") == "login":
                        threading.Thread(target=executar_rotina, args=(r["id"],), daemon=True).start()
                return self._json({"ok": True})
            if p == "/api/agenda":
                es = C.ler_json(AGENDA, [])
                if d.get("remover"): es = [e for e in es if e["id"] != d["id"]]
                else:
                    datetime.datetime.fromisoformat(d["inicio"])
                    e = next((x for x in es if x["id"] == d.get("id")), None)
                    campos = {k: d[k] for k in ("titulo", "inicio", "fim", "local", "notas", "lembrete") if k in d}
                    if e: e.update(campos)
                    else: es.append(dict(campos, id=novo_id()))
                C.gravar_json(AGENDA, es); exportar_ics(); ev("agendador", "info", f"agenda: {d.get('titulo', 'evento removido')}")
                return self._json(sorted(es, key=lambda e: e["inicio"]))
            if p == "/api/aprendizado/aceitar":
                s = d["sugestao"]; rs = C.ler_json(ROTINAS, [])
                rs.append(dict(s["rotina"], id=novo_id(), ativa=True, origem="aprendiz", criada=time.time())); C.gravar_json(ROTINAS, rs); sincronizar_cron()
                con = db(); con.execute("INSERT OR IGNORE INTO rejeitadas VALUES(?)", (s["chave"],)); con.commit()
                ev("aprendiz", "fim", f"rotina criada: {s['rotina']['nome']}"); return self._json({"ok": True})
            if p == "/api/aprendizado/rejeitar":
                con = db(); con.execute("INSERT OR IGNORE INTO rejeitadas VALUES(?)", (d["chave"],)); con.commit(); return self._json({"ok": True})
            if p == "/api/aprendizado/limpar":
                con = db(); con.execute("DELETE FROM uso"); con.execute("DELETE FROM comandos"); con.commit(); return self._json({"ok": True})
            if p == "/api/perfis/instalar": instalar_perfil(d["id"]); return self._json({"ok": True})
            if p == "/api/voz/falar": falar(d.get("texto", ""), d.get("voz")); return self._json({"ok": True})
            if p == "/api/voz/baixar": baixar_voz(d["id"]); return self._json(vozes())
            if p == "/api/voz/ouvir": return self._json({"texto": ouvir(int(d.get("segundos", 5)))})
            if p == "/api/voz/transcrever": return self._json({"texto": transcrever(d["arquivo"])})
            if p == "/api/controle": return self._json({"resultado": controle(d)})
            if p == "/api/servico":
                acao = d.get("acao", "restart"); u = d["unidade"]
                if not re.fullmatch(r"agenteos-[\w-]+\.service", u): return self._json({"erro": "unidade"}, 400)
                systemctl(acao, u); return self._json({"ativo": unidade_ativa(u)})
            if p == "/api/abrir":
                alvo = d.get("app")
                cmds = {"navegador-agentico": ["agenteos-navegador-agentico"], "chromium": ["chromium"], "finder": ["thunar"],
                        "terminal": ["xfce4-terminal"], "nucleo-painel": ["agenteos-central", "--url", nucleo_painel_url()], "barra": ["agenteos-barra"]}
                if alvo in cmds: subprocess.Popen(["setsid", "-f"] + cmds[alvo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif alvo and alvo.startswith("#/"): subprocess.Popen(["setsid", "-f", "agenteos-central", alvo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return self._json({"ok": True})
            if p.startswith("/api/v3/") and v03.post(self, p, d): return
            return self._json({"erro": "rota desconhecida"}, 404)
        except Exception as e:
            return self._json({"erro": str(e)}, 500)

    def _sse(self):
        q = queue.Queue(maxsize=200); ASSINANTES.append(q)
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-store"); self.end_headers()
        try:
            while True:
                try: e = q.get(timeout=15); self.wfile.write(b"data: " + json.dumps(e, ensure_ascii=False).encode() + b"\n\n")
                except queue.Empty: self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except Exception: pass
        finally:
            try: ASSINANTES.remove(q)
            except ValueError: pass

    def _arquivo(self, f):
        if not os.path.isfile(f): self.send_response(404); self.end_headers(); return
        b = open(f, "rb").read(); t = mimetypes.guess_type(f)[0] or "application/octet-stream"
        if f.endswith(".js"): t = "text/javascript"
        self.send_response(200); self.send_header("Content-Type", t + ("; charset=utf-8" if t.startswith("text") else ""))
        self.send_header("Cache-Control", "no-cache"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def _estatico(self, p):
        if p in ("/", "/oobe", "/barra"): p = "/index.html"
        f = os.path.normpath(os.path.join(C.WEB, p.lstrip("/")))
        if not f.startswith(os.path.normpath(C.WEB)): self.send_response(403); self.end_headers(); return
        if p.startswith("/fontes/"): f = os.path.join(C.P("/usr/share/fonts/truetype/agenteos"), os.path.basename(p))
        return self._arquivo(f)

def ultimos_hist():
    try: return [json.loads(l) for l in open(HIST, encoding="utf-8").readlines()[-30:]][::-1]
    except Exception: return []

def main():
    carregar_eventos()
    v03.iniciar(sys.modules[__name__])
    threading.Thread(target=amostrar_cpu, daemon=True).start()
    threading.Thread(target=lembretes, daemon=True).start()
    if os.path.exists(C.OOBE_FEITO):
        try: gerar_config_nucleo()
        except Exception as e: print("config do Núcleo:", e)
    porta = int(os.environ.get("AGENTEOS_PORTA", C.PORTA_API))
    srv = None
    for tentativa in range(15):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", porta), H); break
        except OSError as e:
            # outra instância já atende? então não há o que fazer (evita o "Address already in use" do 1º login)
            try:
                import urllib.request
                urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/estado", timeout=2).read()
                print("agenteosd já está no ar na porta", porta, "— saindo", flush=True); return
            except Exception: pass
            print("porta ocupada, tentando de novo:", e, flush=True); time.sleep(1)
    if srv is None: raise SystemExit("não consegui abrir a porta %d" % porta)
    srv.daemon_threads = True
    ev("nucleo", "info", "agenteosd iniciado")
    srv.serve_forever()

if __name__ == "__main__":
    main()
