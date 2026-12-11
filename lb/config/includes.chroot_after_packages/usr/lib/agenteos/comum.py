"""AGENTE/OS 0.2 — funções comuns a todos os módulos (caminhos, configuração, eventos)."""
import json, os, time, threading, urllib.request, subprocess, shutil

PREFIXO = os.environ.get("AGENTEOS_PREFIXO", "")          # usado só nos testes fora da ISO
def P(p): return PREFIXO + p if PREFIXO else p

VERSAO = "0.3"
HOME = os.path.expanduser("~")
DIR = os.environ.get("AGENTEOS_DIR", os.path.join(HOME, ".agenteos"))
CONF = os.path.join(DIR, "config.json")
PROVEDORES = os.path.join(DIR, "provedores.json")     # chaves de API (modo 600)
EVENTOS = os.path.join(DIR, "eventos.jsonl")
MODELOS_USER = os.path.join(DIR, "modelos")
NUCLEO_DIR = os.path.join(DIR, "nucleo")              # OPENCLAW_STATE_DIR do Núcleo
OOBE_FEITO = os.path.join(DIR, "oobe-concluido")
WEB = os.environ.get("AGENTEOS_WEB", P("/usr/share/agenteos/web"))
SHARE = P("/usr/share/agenteos")
MODELOS_SYS = os.path.join(SHARE, "modelos")
VOZES_SYS = os.path.join(SHARE, "vozes")
LOGOS = os.path.join(SHARE, "logos")
OPT = P("/opt/agenteos")
LLAMA_SERVER = os.path.join(OPT, "llama", "bin", "llama-server")
WHISPER_CLI = os.path.join(OPT, "whisper", "bin", "whisper-cli")
PIPER = os.path.join(OPT, "py", "bin", "piper")
NODE_BIN = os.path.join(OPT, "node", "bin")
OPENCLAW = os.path.join(OPT, "nucleo", "bin", "openclaw")
PORTA_API = 7700
PORTA_LLM = 8088
PORTA_NUCLEO = 18789
PORTA_CDP = 9222
PORTA_CODER = 8089
PORTA_ESCRITORIO = 3100

PADRAO = {
    "nome": "Agente", "logo": "1-orbe", "personalidade": "prestativo, direto e gentil",
    "usuario": "", "cidade": {"nome": "Varginha", "lat": -21.55, "lon": -45.43},
    "llm": {"modo": "local", "modelo": "qwen2.5-0.5b-instruct-q4_k_m.gguf", "contexto": 8192, "threads": 0, "temperatura": 0.6,
            "nuvem": {"provedor": "", "modelo": ""}},
    "voz": {"ativa": True, "voz": "pt_BR-faber-medium", "velocidade": 1.0, "ouvir": True, "whisper": "ggml-tiny.bin"},
    "chacoalhar": {"ativo": True, "sensibilidade": 5},
    "aprender": {"apps": True, "comandos": False},
    "perfis": [], "telemetria": False, "nucleo": {"ativo": True},
    "gangorra": {"modo": "auto", "reserva_cpu_pct": 25, "reserva_ram_mb": 1536, "teto_ia_pct": 75},
    "coder": {"modelo": "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf", "repo": "Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF"},
}

_lock = threading.Lock()

def garantir_dirs():
    for d in (DIR, MODELOS_USER, NUCLEO_DIR):
        os.makedirs(d, exist_ok=True)

def _merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

def ler():
    c = PADRAO
    try:
        with open(CONF, encoding="utf-8") as f: c = _merge(PADRAO, json.load(f))
    except Exception: pass
    return c

def salvar(novo):
    garantir_dirs()
    with _lock:
        c = _merge(ler(), novo)
        tmp = CONF + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f: json.dump(c, f, ensure_ascii=False, indent=2)
        os.replace(tmp, CONF)
    return c

def ler_json(p, padrao):
    try:
        with open(p, encoding="utf-8") as f: return json.load(f)
    except Exception: return padrao

def gravar_json(p, dados, modo=None):
    garantir_dirs(); tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(dados, f, ensure_ascii=False, indent=2)
    if modo: os.chmod(tmp, modo)
    os.replace(tmp, p)

def evento(agente, tipo, texto="", **extra):
    """Registra um evento para os painéis e o Pixel Agents. Tenta o daemon; se não houver, grava direto."""
    ev = {"ts": time.time(), "agente": agente, "tipo": tipo, "texto": str(texto)[:400]}
    ev.update(extra)
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{PORTA_API}/api/evento", data=json.dumps(ev).encode(),
                                     headers={"Content-Type": "application/json", "X-AgenteOS": "1"})
        urllib.request.urlopen(req, timeout=1.5).read(); return
    except Exception: pass
    try:
        garantir_dirs()
        with open(EVENTOS, "a", encoding="utf-8") as f: f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    except Exception: pass

def eh_live():
    try: return "boot=live" in open("/proc/cmdline").read()
    except Exception: return False

def sh(cmd, t=5):
    try: return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=t).stdout.strip()
    except Exception: return ""

def notificar(titulo, corpo="", icone="agenteos"):
    if shutil.which("notify-send"):
        subprocess.Popen(["notify-send", "-a", "AGENTE/OS", "-i", icone, titulo, corpo])

def modelo_caminho(nome):
    if not nome: return None
    for d in (MODELOS_USER, MODELOS_SYS):
        p = os.path.join(d, nome)
        if os.path.exists(p): return p
    return None

def voz_caminho(voz):
    for d in (os.path.join(DIR, "vozes"), VOZES_SYS):
        p = os.path.join(d, voz + ".onnx")
        if os.path.exists(p): return p
    return None
