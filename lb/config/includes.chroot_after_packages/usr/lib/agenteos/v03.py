"""AGENTE/OS 0.3 — extensões do agenteosd: widgets gerados por IA, gangorra de desempenho, gerenciador de
tarefas com o time de agentes, ponte para o Escritório (fork do Pixel Agents), modo de nós, Núcleo no Finder
e o primeiro boot (montador). Importado pelo agenteosd; usa as funções dele via `D` (o módulo principal)."""
import os, sys, json, time, threading, queue, subprocess, re, uuid, glob, collections, shutil, urllib.request
import comum as C

D = None                                 # módulo agenteosd (definido em iniciar)
WID = os.path.join(C.DIR, "widgets")
AGENTES_JSON = os.path.join(C.DIR, "agentes.json")
FILAS = os.path.join(C.DIR, "filas")
ESC = os.path.join(C.DIR, "escritorio")
GANG = os.path.join(C.DIR, "gangorra.json")
PB = os.path.join(C.DIR, "primeiro-boot.json")
PIXEL = os.path.expanduser("~/.pixel-agents")
PORTA_CODER = 8089; PORTA_ESC = 3100
HIST = collections.deque(maxlen=120)     # amostras do gerenciador de tarefas (a cada 2 s)

# comportamento -> personagem do Escritório (índices dos 6 personagens do Pixel Agents)
PERSONAGEM = {"hardware": 0, "seguranca": 1, "escrita": 2, "web": 3, "nucleo": 4, "codigo": 5}
SISTEMA = [  # agentes nativos do sistema (v0.2) e o comportamento de cada um
    ("nucleo", "Núcleo", "nucleo"), ("escritor", "Escritor", "escrita"), ("navegador", "Navegador", "web"),
    ("maos", "Mãos", "hardware"), ("olho", "Olho", "hardware"), ("aprendiz", "Aprendiz", "escrita"),
    ("gangorra", "Gangorra", "hardware"), ("montador", "Montador", "hardware"), ("widgets", "Widgets", "codigo")]

SISTEMA_NOMES = {i: n for i, n, _b in SISTEMA}

# ============================================================ time de agentes
def time_agentes():
    return C.ler_json(AGENTES_JSON, {"agentes": []}).get("agentes", [])

def salvar_time(lista):
    C.gravar_json(AGENTES_JSON, {"agentes": lista}); escrever_config_pixel()

def estado_time():
    out = []
    ult = {}
    for e in list(D.EVENTOS):
        ult[e.get("agente")] = e
    for a in time_agentes():
        u = f"agenteos-agente@{a['id']}.service"
        fila = len(glob.glob(os.path.join(FILAS, a["id"], "*.json")))
        out.append({**a, "ativo": D.unidade_ativa(u), "fila": fila, "ultimo": ult.get(a["id"])})
    return out

def agente_acao(aid, acao):
    if aid not in [a["id"] for a in time_agentes()]: raise ValueError("agente desconhecido")
    u = f"agenteos-agente@{aid}.service"
    D.systemctl({"iniciar": "start", "parar": "stop", "reiniciar": "restart"}[acao], u)
    D.ev(aid, "info" if acao != "parar" else "fim", {"iniciar": "fui iniciado", "parar": "fui parado", "reiniciar": "reiniciado"}[acao])
    return {"ok": True, "ativo": D.unidade_ativa(u)}

def agente_tarefa(aid, pedido):
    os.makedirs(os.path.join(FILAS, aid), exist_ok=True)
    tid = time.strftime("%H%M%S") + "-" + uuid.uuid4().hex[:4]
    C.gravar_json(os.path.join(FILAS, aid, tid + ".json"), {"id": tid, "pedido": pedido, "ts": time.time()})
    if not D.unidade_ativa(f"agenteos-agente@{aid}.service"): D.systemctl("start", f"agenteos-agente@{aid}.service")
    D.ev(aid, "recebeu", pedido[:160], tarefa=tid)
    return {"ok": True, "tarefa": tid}

# ============================================================ Escritório (Pixel Agents)
def escrever_config_pixel():
    os.makedirs(PIXEL, exist_ok=True)
    cfg = C.ler_json(os.path.join(PIXEL, "config.json"), {})
    cfg.setdefault("standalone", {}).update({"watchAllSessions": True, "alwaysShowLabels": True, "hooksInfoShown": True, "soundEnabled": False})
    cfg["hooksConsent"] = {"claude": "declined"}; cfg["hooksEnabled"] = {"claude": False}   # não mexe no ~/.claude
    dirs = []
    todos = [(i, n, b) for i, n, b in SISTEMA] + [(a["id"], a["nome"], a.get("comportamento", "codigo")) for a in time_agentes()]
    for aid, nome, comp in todos:
        p = os.path.join(ESC, aid); os.makedirs(p, exist_ok=True)
        dirs.append({"name": nome, "path": p, "characters": [PERSONAGEM.get(comp, 5)]})
    cfg["directories"] = dirs
    C.gravar_json(os.path.join(PIXEL, "config.json"), cfg)

class Ponte:
    """Converte os eventos do AGENTE/OS em hooks do Pixel Agents (sessões só-hooks), um personagem por agente."""
    def __init__(self):
        self.q = queue.Queue(maxsize=500); self.iniciadas = set(); self.ativo = {}; self.token = None
        threading.Thread(target=self.laco, daemon=True).start()
        threading.Thread(target=self.relogio, daemon=True).start()
    def _token(self):
        try: return json.load(open(os.path.join(PIXEL, "server.json")))["token"]
        except Exception: return None
    def post(self, corpo):
        tok = self.token or self._token()
        if not tok: return False
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{PORTA_ESC}/api/hooks/claude", data=json.dumps(corpo).encode(),
                                         headers={"Content-Type": "application/json", "Authorization": "Bearer " + tok})
            urllib.request.urlopen(req, timeout=2).read(); self.token = tok; return True
        except Exception:
            self.token = None; self.iniciadas.clear(); return False
    def hook(self, ag, nome_ev, **kw):
        sid = "agenteos-" + ag
        if ag not in self.iniciadas and nome_ev != "SessionStart":
            if not self.hook(ag, "SessionStart"): return False
        ok = self.post({"session_id": sid, "hook_event_name": nome_ev, "cwd": os.path.join(ESC, ag),
                        "transcript_path": "", **kw})
        if ok and nome_ev == "SessionStart": self.iniciadas.add(ag)
        return ok
    def enfileirar(self, e):
        try: self.q.put_nowait(e)
        except queue.Full: pass
    def laco(self):
        while True:
            e = self.q.get(); ag = e.get("agente") or "nucleo"
            if not os.path.isdir(os.path.join(ESC, ag)): continue
            t = e.get("tipo", ""); txt = (e.get("texto") or "")[:80]
            try:
                if t in ("fim", "pronto", "erro", "parado"):
                    if ag in self.ativo: self.hook(ag, "PostToolUse", tool_name="AgenteOS", tool_input={"status": txt}, tool_use_id=self.ativo.pop(ag)[0])
                    self.hook(ag, "Stop")
                else:
                    if ag in self.ativo: self.hook(ag, "PostToolUse", tool_name="AgenteOS", tool_input={}, tool_use_id=self.ativo.pop(ag)[0])
                    tu = "t" + uuid.uuid4().hex[:10]
                    self.hook(ag, "UserPromptSubmit", prompt=txt) if t == "recebeu" else None
                    if self.hook(ag, "PreToolUse", tool_name="AgenteOS", tool_input={"status": txt}, tool_use_id=tu):
                        self.ativo[ag] = (tu, time.time(), t in ("executando", "pensando", "recebeu", "passo", "trabalhando"))
            except Exception: pass
    def relogio(self):
        while True:   # eventos pontuais (info) somem depois de 6 s; trabalhos longos ficam até o "fim" (máx. 10 min)
            time.sleep(2)
            for ag, (tu, ts, longo) in list(self.ativo.items()):
                if time.time() - ts > (600 if longo else 6):
                    self.ativo.pop(ag, None); self.enfileirar({"agente": ag, "tipo": "fim", "texto": ""})

PONTE = None

# ============================================================ amostragem do sistema (gerenciador)
def _cg_usuario():
    uid = os.getuid()
    return f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service"

def ler_cg(nome):
    base = os.path.join(_cg_usuario(), nome)
    r = {"cpu_us": 0, "mem": 0}
    try:
        for l in open(os.path.join(base, "cpu.stat")):
            if l.startswith("usage_usec"): r["cpu_us"] = int(l.split()[1])
        r["mem"] = int(open(os.path.join(base, "memory.current")).read())
    except Exception: pass
    return r

def amostrar():
    ant_ia = ler_cg("agenteos.slice/agenteos-ia.slice")["cpu_us"]; ant_t = time.time()
    while True:
        time.sleep(2)
        try:
            m = D.meminfo(); ia = ler_cg("agenteos.slice/agenteos-ia.slice"); agora = time.time()
            ia_cpu = max(0.0, (ia["cpu_us"] - ant_ia) / 1e6 / (agora - ant_t) / (os.cpu_count() or 1) * 100); ant_ia, ant_t = ia["cpu_us"], agora
            psi = {}
            for k in ("cpu", "memory", "io"):
                try: psi[k] = float(re.search(r"avg10=([\d.]+)", open(f"/proc/pressure/{k}").read()).group(1))
                except Exception: psi[k] = 0.0
            HIST.append({"ts": agora, "cpu": round(D.CPU["pct"], 1), "ram": round(100 - m["MemAvailable"] / m["MemTotal"] * 100, 1),
                         "ia_cpu": round(ia_cpu, 1), "ia_mem": ia["mem"], "psi": psi})
        except Exception: pass

_ANT_PROC = {}
def processos(n=14):
    tck = os.sysconf("SC_CLK_TCK"); agora = time.time(); lst = []
    for p in os.listdir("/proc"):
        if not p.isdigit(): continue
        try:
            st = open(f"/proc/{p}/stat").read(); nome = st[st.index("(") + 1:st.rindex(")")]
            campos = st[st.rindex(")") + 2:].split(); t = (int(campos[11]) + int(campos[12])) / tck; rss = int(campos[21]) * 4096
            uid = os.stat(f"/proc/{p}").st_uid
            cg = open(f"/proc/{p}/cgroup").read().strip().split("/")[-1]
            a = _ANT_PROC.get(p); cpu = (t - a[0]) / (agora - a[1]) * 100 if a and agora > a[1] else 0.0
            _ANT_PROC[p] = (t, agora)
            lst.append({"pid": int(p), "nome": nome, "cpu": round(cpu, 1), "rss": rss, "grupo": cg, "meu": uid == os.getuid(),
                        "ia": "agenteos-ia" in open(f"/proc/{p}/cgroup").read()})
        except Exception: continue
    return sorted(lst, key=lambda x: (x["cpu"], x["rss"]), reverse=True)[:n]

def matar(pid):
    pid = int(pid)
    if os.stat(f"/proc/{pid}").st_uid != os.getuid(): raise ValueError("só processos do seu usuário")
    os.kill(pid, 15); return {"ok": True}

# ============================================================ widgets gerados pela IA
FONTES = {"cpu": "uso da CPU em %", "ram": "uso da memória em %", "disco": "espaço livre do disco", "rede": "bytes enviados/recebidos",
          "relogio": "hora e data", "agenda_hoje": "compromissos de hoje", "apps_mais_usados": "apps mais usados (Aprendiz)",
          "tempo_de_uso": "tempo de uso hoje por app", "agentes": "o que cada agente está fazendo", "gangorra": "reserva IA × você",
          "nucleo": "último recado do Núcleo", "tarefas": "próximas tarefas agendadas", "texto_fixo": "um texto/lembrete fixo",
          "atalhos": "botões que abrem apps"}
APPS_OK = ["xfce4-terminal", "thunar", "chromium", "agenteos-central", "agenteos-barra", "mousepad", "codium", "code", "wireshark",
           "libreoffice", "xournalpp", "agenteos-navegador-agentico"]
ESQUEMA = {"type": "object", "properties": {
    "fonte": {"type": "string", "enum": list(FONTES)},
    "titulo": {"type": "string", "maxLength": 32},
    "tipo": {"type": "string", "enum": ["medidor", "numero", "lista", "grafico", "texto", "atalhos"]},
    "texto": {"type": "string", "maxLength": 140},
    "atalhos": {"type": "array", "maxItems": 5, "items": {"type": "object", "properties": {"rotulo": {"type": "string", "maxLength": 18},
                "app": {"type": "string", "enum": APPS_OK}}, "required": ["rotulo", "app"]}},
    "atualizar_s": {"type": "integer", "minimum": 2, "maximum": 3600},
    "cor": {"type": "string", "enum": ["branco", "vermelho", "cinza"]},
    "posicao": {"type": "string", "enum": ["sup-dir", "sup-esq", "inf-dir", "inf-esq", "centro-dir"]},
    "motivo": {"type": "string", "maxLength": 160}},
    "required": ["fonte", "titulo", "tipo", "atualizar_s", "cor", "posicao", "motivo"]}
TIPOS_POR_FONTE = {"cpu": ["medidor", "numero", "grafico"], "ram": ["medidor", "numero", "grafico"], "disco": ["medidor", "numero"],
                   "rede": ["numero", "grafico"], "relogio": ["numero", "texto"], "agenda_hoje": ["lista"], "apps_mais_usados": ["lista"],
                   "tempo_de_uso": ["lista"], "agentes": ["lista"], "gangorra": ["medidor", "numero"], "nucleo": ["texto"],
                   "tarefas": ["lista"], "texto_fixo": ["texto"], "atalhos": ["atalhos"]}

def validar_widget(w):
    if not isinstance(w, dict): raise ValueError("spec não é objeto")
    out = {}
    for k, s in ESQUEMA["properties"].items():
        if k not in w: continue
        v = w[k]
        if s.get("type") == "string":
            v = str(v)[: s.get("maxLength", 200)]
            if "enum" in s and v not in s["enum"]: continue
        elif s.get("type") == "integer":
            try: v = max(s["minimum"], min(s["maximum"], int(v)))
            except Exception: continue
        elif k == "atalhos":
            v = [{"rotulo": str(a.get("rotulo", ""))[:18], "app": a["app"]} for a in (v or [])[:5] if isinstance(a, dict) and a.get("app") in APPS_OK]
        out[k] = v
    for k in ("titulo", "tipo", "fonte"):
        if k not in out: raise ValueError(f"campo obrigatório ausente: {k}")
    if out["tipo"] not in TIPOS_POR_FONTE[out["fonte"]]: out["tipo"] = TIPOS_POR_FONTE[out["fonte"]][0]
    out.setdefault("atualizar_s", 10); out.setdefault("cor", "branco"); out.setdefault("posicao", "sup-dir"); out.setdefault("motivo", "")
    if out["fonte"] != "atalhos": out.pop("atalhos", None)
    if out["fonte"] == "atalhos" and not out.get("atalhos"): raise ValueError("widget de atalhos sem atalhos válidos")
    return out

def contexto_uso():
    try:
        a = D.aprendizado()
        top = ", ".join(f"{x['app']} ({int(x['seg'] // 60)} min)" for x in (a.get("top") or a.get("apps") or [])[:6])
    except Exception: top = ""
    return top or "(ainda sem dados de uso)"

def llm_coder():
    if D.vivo(f"http://127.0.0.1:{PORTA_CODER}/health"): return f"http://127.0.0.1:{PORTA_CODER}", "coder"
    return f"http://127.0.0.1:{C.PORTA_LLM}", "local"

def prompt_widget():
    return ("Você é o gerador de widgets do AGENTE/OS. Responda SOMENTE com um JSON que siga o esquema.\n"
            "Primeiro escolha a 'fonte' de dados que responde ao pedido:\n" + "\n".join(f"- {k}: {v}" for k, v in FONTES.items()) +
            "\nExemplos: 'medidor de CPU' -> fonte cpu; 'o que os agentes fazem' -> fonte agentes; 'atalhos para X e Y' -> fonte atalhos; "
            "'tráfego de rede' -> fonte rede; 'tempo de uso dos apps hoje' -> fonte tempo_de_uso; 'meus compromissos' -> fonte agenda_hoje; "
            "'quanto a IA usa' -> fonte gangorra.\n"
            "Depois o 'tipo' de desenho que combina com a fonte. Título curto em português, em MAIÚSCULAS. 'motivo' = uma frase dizendo por que ajuda. "
            "Se a fonte for atalhos, preencha 'atalhos' só com apps desta lista: " + ", ".join(APPS_OK) + " (terminal = xfce4-terminal, Finder = thunar, editor de código = codium).")

def gerar_widget(pedido, origem="usuario"):
    base, qual = llm_coder()
    sist = prompt_widget()
    usr = f"Uso recente do usuário: {contexto_uso()}.\nPedido: {pedido}"
    D.ev("widgets", "pensando", f"gerando widget: {pedido[:70]}")
    corpo = {"model": qual, "temperature": 0.2, "max_tokens": 400, "messages": [{"role": "system", "content": sist}, {"role": "user", "content": usr}],
             "response_format": {"type": "json_schema", "json_schema": {"name": "widget", "schema": ESQUEMA}}}
    t0 = time.time()
    r = D.http_json(base + "/v1/chat/completions", corpo, timeout=180)
    bruto = r["choices"][0]["message"]["content"]
    try: spec = validar_widget(json.loads(bruto))
    except Exception as e:
        D.ev("widgets", "erro", f"spec inválida: {e}"); raise ValueError(f"o modelo devolveu uma spec inválida ({e})")
    spec.update({"id": uuid.uuid4().hex[:8], "pedido": pedido, "origem": origem, "modelo": qual, "criado": time.time(), "seg": round(time.time() - t0, 1)})
    os.makedirs(WID, exist_ok=True); C.gravar_json(os.path.join(WID, spec["id"] + ".json"), spec)
    D.ev("widgets", "fim", f"widget {spec['titulo']} criado ({qual}, {spec['seg']} s)")
    return spec

def listar_widgets():
    out = []
    for f in sorted(glob.glob(os.path.join(WID, "*.json"))):
        w = C.ler_json(f, None)
        if w: out.append(w)
    return out

def remover_widget(wid):
    f = os.path.join(WID, os.path.basename(wid) + ".json")
    if os.path.exists(f): os.remove(f)
    return {"ok": True}

def sugestoes_widgets():
    s = []
    try:
        a = D.aprendizado(); apps = [x["app"] for x in (a.get("top") or a.get("apps") or [])][:5]
    except Exception: apps = []
    if any(x in " ".join(apps) for x in ("terminal", "codium", "code")): s.append("um medidor de CPU para quando eu compilo")
    if apps: s.append("atalhos para os apps que eu mais uso: " + ", ".join(apps[:4]))
    s += ["uma lista com o que cada agente está fazendo agora", "a gangorra: quanto a IA está usando do computador",
          "meus compromissos de hoje", "quanto tempo usei cada app hoje"]
    return s[:6]

_REDE = {}
def dados_widget(fonte):
    if fonte == "cpu": return {"valor": round(D.CPU["pct"], 1), "unid": "%", "serie": [h["cpu"] for h in HIST][-40:]}
    if fonte == "ram":
        m = D.meminfo(); return {"valor": round(100 - m["MemAvailable"] / m["MemTotal"] * 100, 1), "unid": "%", "serie": [h["ram"] for h in HIST][-40:]}
    if fonte == "disco":
        st = os.statvfs(os.path.expanduser("~")); livre = st.f_bavail * st.f_frsize; tot = st.f_blocks * st.f_frsize
        return {"valor": round(100 - livre / tot * 100, 1), "unid": "%", "texto": f"{livre / 1e9:.1f} GB livres".replace(".", ",")}
    if fonte == "rede":
        rx = tx = 0
        for l in open("/proc/net/dev").readlines()[2:]:
            n, v = l.split(":", 1); v = v.split()
            if n.strip() != "lo": rx += int(v[0]); tx += int(v[8])
        a = _REDE.get("a"); agora = time.time(); _REDE["a"] = (rx, tx, agora)
        vel = ((rx - a[0]) / (agora - a[2]) / 1024) if a else 0
        return {"valor": round(vel, 1), "unid": "KB/s", "texto": f"↓ {rx / 1e6:.0f} MB  ↑ {tx / 1e6:.0f} MB"}
    if fonte == "relogio": return {"texto": time.strftime("%H:%M"), "sub": time.strftime("%d/%m/%Y")}
    if fonte == "agenda_hoje":
        hoje = time.strftime("%Y-%m-%d")
        return {"itens": [f"{e['inicio'][11:16]} {e['titulo']}" for e in sorted(C.ler_json(D.AGENDA, []), key=lambda e: e["inicio"]) if e["inicio"].startswith(hoje)][:6] or ["nada marcado hoje"]}
    if fonte in ("apps_mais_usados", "tempo_de_uso"):
        try:
            con = D.db(); ini = time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d")) if fonte == "tempo_de_uso" else time.time() - 7 * 86400
            rows = con.execute("SELECT app, SUM(seg) s FROM uso WHERE ts>? GROUP BY app ORDER BY s DESC LIMIT 6", (ini,)).fetchall()
            return {"itens": [f"{a} · {int(s // 60)} min" for a, s in rows] or ["ainda aprendendo…"]}
        except Exception: return {"itens": ["ainda aprendendo…"]}
    if fonte == "agentes":
        ult = {}
        for e in list(D.EVENTOS)[-200:]: ult[e.get("agente")] = e
        return {"itens": [f"{k}: {(v.get('texto') or v.get('tipo'))[:38]}" for k, v in sorted(ult.items(), key=lambda kv: -kv[1].get("ts", 0))][:6]}
    if fonte == "gangorra":
        g = C.ler_json(GANG, {}); return {"valor": g.get("cpu_quota_pct", 0) / (os.cpu_count() or 1), "unid": "% p/ IA", "texto": g.get("resumo", "gangorra desligada")}
    if fonte == "nucleo":
        for e in reversed(list(D.EVENTOS)):
            if e.get("agente") == "nucleo" and e.get("texto"): return {"texto": e["texto"][:140]}
        return {"texto": "sem recados"}
    if fonte == "tarefas":
        return {"itens": [f"{t.get('nome')} · {t.get('cron')}" for t in C.ler_json(D.TAREFAS, []) if t.get("ativa", True)][:6] or ["nenhuma tarefa"]}
    return {}

# ============================================================ gangorra (estado vem do daemon agenteos-gangorra)
def gangorra_estado():
    g = C.ler_json(GANG, {}); g["hist"] = list(HIST)[-60:]; g["slice"] = ler_cg("agenteos.slice/agenteos-ia.slice"); g["cpus"] = os.cpu_count()
    g["daemon"] = D.unidade_ativa("agenteos-gangorra.service"); g["modo"] = C.ler().get("gangorra", {}).get("modo", "auto")
    return g

def gangorra_config(d):
    atual = C.ler().get("gangorra", {}); atual.update({k: d[k] for k in ("modo", "reserva_cpu_pct", "reserva_ram_mb", "teto_ia_pct") if k in d})
    C.salvar({"gangorra": atual}); return atual

# ============================================================ Núcleo no Finder
def arquivo_agente(caminho, acao="resumir"):
    caminho = os.path.realpath(caminho)
    if not caminho.startswith(os.path.expanduser("~")) or not os.path.isfile(caminho): raise ValueError("arquivo fora da sua pasta pessoal")
    try: txt = open(caminho, encoding="utf-8", errors="replace").read(6000)
    except Exception as e: raise ValueError(str(e))
    pedidos = {"resumir": "Resuma este arquivo em até 5 tópicos.", "explicar": "Explique o que este arquivo faz, para um iniciante.",
               "revisar": "Revise este arquivo e aponte problemas e melhorias."}
    D.ev("nucleo", "executando", f"{acao}: {os.path.basename(caminho)}", alvo="thunar")
    def job():
        try:
            r = D.conversar([{"role": "user", "content": f"{pedidos.get(acao, acao)}\n\nArquivo {os.path.basename(caminho)}:\n```\n{txt}\n```"}], modo="rapido", timeout=240)
            resp = r.get("texto") or ("(falhou: " + str(r.get("erro")) + ")")
            saida = caminho + f".{acao}.md"; open(saida, "w", encoding="utf-8").write(resp or "")
            D.ev("nucleo", "fim", f"{acao} de {os.path.basename(caminho)} pronto"); C.notificar(f"Núcleo · {acao}", (resp or "")[:220])
        except Exception as e: D.ev("nucleo", "erro", str(e)); C.notificar("Núcleo", f"falhou: {e}")
    threading.Thread(target=job, daemon=True).start(); return {"ok": True}

# ============================================================ instalador removido?
def verificar_instalador():
    out = C.sh(["/usr/lib/agenteos/verificar-instalador", "--json"], t=30)
    try: return json.loads(out)
    except Exception: return {"erro": out[:400]}

# ============================================================ primeiro boot (montador)
PERFIS_TIME = {
 "programador": {"nome": "Programador", "agentes": {
     "arquiteto": ("Arquiteto", "codigo", "Você é o arquiteto e líder do time de programação de {usuario}. Divide pedidos em tarefas de back-end e front-end, decide a stack ({stack}) e revisa o resultado. Trabalha na pasta ~/Projetos."),
     "backend": ("Back-end", "codigo", "Você é o dev back-end do time. Stack: {stack}. Escreve APIs, banco de dados e testes em ~/Projetos, com git a cada passo."),
     "frontend": ("Front-end", "web", "Você é o dev front-end do time. Stack: {stack}. Cria interfaces acessíveis em ~/Projetos e testa no navegador agêntico.")}},
 "hacking": {"nome": "Segurança (hacking ético)", "agentes": {
     "sentinela": ("Sentinela", "seguranca", "Você é o agente de segurança de {usuario}, no estilo de um agente de código: trabalha na pasta ~/Laboratorio-Seguranca, escreve scripts e relatórios. "
                   "REGRAS: só faça varreduras, capturas ou testes nos alvos do escopo autorizado ({escopo}). Recuse qualquer alvo fora do escopo e qualquer coisa ilegal. "
                   "Ferramentas: nmap, Wireshark/tshark, tcpdump — sempre pela ferramenta agenteos-seguranca, que confere o escopo.")}},
}

PB_ESTADO = {"estado": "parado", "passos": [], "log": []}
def pb_passo(nome, estado="feito", det=""):
    antes = None
    for p in PB_ESTADO["passos"]:
        if p["nome"] == nome: antes = p["estado"]; p.update(estado=estado, det=det); break
    else: PB_ESTADO["passos"].append({"nome": nome, "estado": estado, "det": det})
    C.gravar_json(PB, PB_ESTADO)
    if antes == estado: return            # só progresso (ex.: % do download): não vira nó novo
    D.ev("montador", "fim" if estado in ("feito", "falhou") else "executando", f"{nome}{' — ' + det if det else ''}")

def env_grafico():
    """O agenteosd pode subir antes da sessão gráfica importar DISPLAY no systemd --user: busca de novo na hora de abrir janelas."""
    try:
        for l in subprocess.run(["systemctl", "--user", "show-environment"], capture_output=True, text=True, timeout=5).stdout.splitlines():
            k, _, v = l.partition("=")
            if k in ("DISPLAY", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS", "XDG_CURRENT_DESKTOP") and v: os.environ[k] = v
    except Exception: pass
    os.environ.setdefault("DISPLAY", ":0")
    xa = os.path.expanduser("~/.Xauthority")
    if "XAUTHORITY" not in os.environ and os.path.exists(xa): os.environ["XAUTHORITY"] = xa

def primeiro_boot_iniciar(d):
    if PB_ESTADO["estado"] == "rodando": return {"ok": True, "ja": True}
    PB_ESTADO.update(estado="rodando", inicio=time.time(), escolhas=d, passos=[]); C.gravar_json(PB, PB_ESTADO)
    nomes = ["dados do usuário", "configuração da IA", "pacotes do perfil", "modelo de código (widgets)", "time de agentes", "widgets iniciais", "serviços", "limpeza"]
    for n in nomes: PB_ESTADO["passos"].append({"nome": n, "estado": "pendente", "det": ""})
    env_grafico()
    subprocess.Popen(["setsid", "-f", "python3", "/usr/lib/agenteos/trava-tela.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    threading.Thread(target=_montar, args=(d,), daemon=True).start()
    return {"ok": True}

def _montar(d):
    try:
        # 1. dados do usuário
        pb_passo("dados do usuário", "rodando")
        u = d.get("usuario_dados") or {}
        C.salvar({"usuario": u.get("apelido") or d.get("usuario", ""), "usuario_dados": u})
        pb_passo("dados do usuário", "feito", u.get("apelido", ""))
        # 2. IA (reaproveita o OOBE da 0.2: nome, logo, cérebro, voz, nuvem)
        pb_passo("configuração da IA", "rodando")
        d2 = dict(d); d2["perfis_instalar"] = []
        passos = D.oobe_concluir(d2)
        pb_passo("configuração da IA", "feito", "; ".join(passos[:4]))
        # 3. pacotes (root, via pkexec + regra polkit do primeiro boot)
        perfis = d.get("perfis_time") or []
        plano = {"perfis": perfis, "stack": d.get("stack") or {}, "ferramentas": d.get("ferramentas") or [], "extras": d.get("perfis_instalar") or [],
                 "usuario": os.environ.get("USER", "")}
        C.gravar_json(os.path.join(C.DIR, "plano-montador.json"), plano)
        pb_passo("pacotes do perfil", "rodando", ", ".join(perfis) or "nenhum")
        logf = os.path.join(C.DIR, "montador.log")
        with open(logf, "w") as lf:
            rc = subprocess.run(["pkexec", "/usr/lib/agenteos/montador-root", os.path.join(C.DIR, "plano-montador.json")], stdout=lf, stderr=subprocess.STDOUT, timeout=5400).returncode
        cauda = open(logf, encoding="utf-8", errors="replace").read().strip().splitlines()[-1:] or [""]
        pb_passo("pacotes do perfil", "feito" if rc == 0 else "falhou", f"rc={rc} · {cauda[0][:90]}")
        # 4. modelo de código para os widgets (baixado aqui, nunca dentro da ISO)
        pb_passo("modelo de código (widgets)", "rodando")
        ram = D.meminfo()["MemTotal"]
        arq = "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf" if ram >= 5.5e9 else "qwen2.5-coder-0.5b-instruct-q4_k_m.gguf"
        repo = "Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF" if "1.5b" in arq else "Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF"
        C.salvar({"coder": {"modelo": arq, "repo": repo}})
        if not C.modelo_caminho(arq):
            D.baixar_modelo(repo, arq, ativar=False)
            while True:
                j = D.DOWNLOADS.get(arq) or next((v for v in D.DOWNLOADS.values() if v.get("arquivo") == arq), None)
                if not j or j.get("estado") in ("pronto", "erro", "falhou", "concluido"): break
                pb_passo("modelo de código (widgets)", "rodando", f"{int(j.get('baixado', 0) * 100 / (j.get('total') or 1))}% de {j.get('total', 0) // 1000000} MB"); time.sleep(3)
        ok_m = bool(C.modelo_caminho(arq))
        pb_passo("modelo de código (widgets)", "feito" if ok_m else "falhou", arq)
        # 5. time de agentes
        pb_passo("time de agentes", "rodando")
        ctx = {"usuario": d.get("usuario") or "o usuário", "stack": ", ".join(f"{k}: {v}" for k, v in (d.get("stack") or {}).items()) or "a escolher",
               "escopo": d.get("escopo") or "127.0.0.1"}
        lista = []
        for pf in perfis:
            for aid, (nome, comp, prompt) in PERFIS_TIME.get(pf, {}).get("agentes", {}).items():
                if pf == "programador" and aid == "frontend" and (d.get("stack") or {}).get("foco") == "back-end": continue
                if pf == "programador" and aid == "backend" and (d.get("stack") or {}).get("foco") == "front-end": continue
                lista.append({"id": aid, "nome": nome, "perfil": pf, "comportamento": comp, "prompt": prompt.format(**ctx), "criado": time.time(),
                              "escopo": ctx["escopo"] if pf == "hacking" else None})
        salvar_time(lista)
        for a in lista: D.systemctl("enable", f"agenteos-agente@{a['id']}.service")
        os.makedirs(os.path.expanduser("~/Projetos"), exist_ok=True)
        if "hacking" in perfis:
            lab = os.path.expanduser("~/Laboratorio-Seguranca"); os.makedirs(lab, exist_ok=True)
            open(os.path.join(lab, "AGENTE.md"), "w", encoding="utf-8").write(
                f"# Laboratório de segurança\n\nEscopo autorizado: {ctx['escopo']}\n\nO agente Sentinela só testa alvos deste escopo. "
                "Para mudar, edite ~/.agenteos/agentes.json (campo escopo) — e só inclua redes e máquinas que são suas.\n")
        pb_passo("time de agentes", "feito", ", ".join(a["nome"] for a in lista) or "nenhum")
        # 6. widgets iniciais (gerados pelo modelo de código)
        pb_passo("widgets iniciais", "rodando")
        feitos = []
        if ok_m:
            D.systemctl("start", "agenteos-coder.service")
            for _ in range(60):
                if D.vivo(f"http://127.0.0.1:{PORTA_CODER}/health"): break
                time.sleep(2)
            pedidos = ["um medidor de CPU", "o que cada agente está fazendo agora"]
            if "programador" in perfis: pedidos.append("atalhos para terminal, editor de código e Finder")
            if "hacking" in perfis: pedidos.append("o tráfego de rede agora")
            for p in pedidos:
                try: feitos.append(gerar_widget(p, origem="primeiro-boot")["titulo"])
                except Exception as e: feitos.append(f"(falhou: {str(e)[:40]})")
        pb_passo("widgets iniciais", "feito" if feitos else "falhou", ", ".join(feitos) or "sem modelo de código")
        # 7. serviços
        pb_passo("serviços", "rodando")
        for u in ("agenteos-gangorra.service", "agenteos-escritorio.service", "agenteos-coder.service"): D.systemctl("enable", u)
        pb_passo("serviços", "feito", "gangorra, escritório, coder")
        pb_passo("limpeza", "rodando"); pb_passo("limpeza", "feito", "pronto para reiniciar")
        PB_ESTADO["estado"] = "concluido"
    except Exception as e:
        PB_ESTADO["estado"] = "concluido"; PB_ESTADO["erro"] = str(e); D.ev("montador", "erro", str(e))
    PB_ESTADO["fim"] = time.time(); C.gravar_json(PB, PB_ESTADO)
    open(os.path.join(C.DIR, "primeiro-boot-concluido"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))

# ============================================================ rotas
def get(h, p, q):
    if p == "/api/v3/time": return h._json({"agentes": estado_time(), "sistema": [{"id": i, "nome": n, "comportamento": b} for i, n, b in SISTEMA]}) or True
    if p == "/api/v3/processos": return h._json(processos(int(q.get("n", 14)))) or True
    if p == "/api/v3/historico": return h._json(list(HIST)) or True
    if p == "/api/v3/gangorra": return h._json(gangorra_estado()) or True
    if p == "/api/v3/widgets": return h._json({"widgets": listar_widgets(), "sugestoes": sugestoes_widgets(), "fontes": FONTES,
                                              "coder": D.vivo(f"http://127.0.0.1:{PORTA_CODER}/health"), "modelo": C.ler().get("coder", {})}) or True
    if p == "/api/v3/widgets/dados": return h._json(dados_widget(q.get("fonte", ""))) or True
    if p == "/api/v3/primeiro-boot": return h._json(PB_ESTADO if PB_ESTADO["passos"] else C.ler_json(PB, PB_ESTADO)) or True
    if p == "/api/v3/instalador": return h._json(verificar_instalador()) or True
    if p == "/api/v3/escritorio": return h._json({"ok": D.vivo(f"http://127.0.0.1:{PORTA_ESC}/"), "url": f"http://127.0.0.1:{PORTA_ESC}/"}) or True
    return None

def post(h, p, d):
    if p == "/api/v3/widgets/gerar": return h._json(gerar_widget(d.get("pedido", "")[:300])) or True
    if p == "/api/v3/widgets/remover": return h._json(remover_widget(d["id"])) or True
    if p == "/api/v3/agente": return h._json(agente_acao(d["id"], d["acao"])) or True
    if p == "/api/v3/agente/tarefa": return h._json(agente_tarefa(d["id"], d["pedido"][:2000])) or True
    if p == "/api/v3/processo/parar": return h._json(matar(d["pid"])) or True
    if p == "/api/v3/gangorra": return h._json(gangorra_config(d)) or True
    if p == "/api/v3/arquivo": return h._json(arquivo_agente(d["caminho"], d.get("acao", "resumir"))) or True
    if p == "/api/v3/primeiro-boot/iniciar": return h._json(primeiro_boot_iniciar(d)) or True
    if p == "/api/v3/reiniciar":
        if PB_ESTADO.get("estado") != "concluido": return h._json({"erro": "primeiro boot não terminou"}, 400) or True
        subprocess.Popen(["systemctl", "reboot"]); return h._json({"ok": True}) or True or True
    return None

def iniciar(modulo):
    global D, PONTE
    D = modulo
    os.makedirs(WID, exist_ok=True); os.makedirs(FILAS, exist_ok=True)
    try: escrever_config_pixel()
    except Exception as e: print("config do escritório:", e)
    PONTE = Ponte()
    original = D.publicar
    def publicar(ev):
        original(ev)
        if ev.get("agente") and ev.get("tipo") not in ("telemetria",): PONTE.enfileirar(ev)
    D.publicar = publicar
    threading.Thread(target=amostrar, daemon=True).start()
    threading.Timer(8, env_grafico).start()
    if os.path.exists(PB): PB_ESTADO.update(C.ler_json(PB, {}))
