"""AGENTE/OS — camada de compatibilidade da 0.1 (widgets, telemetria e ajuste fino) sobre o comum.py da 0.2."""
import os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C
HOME = C.HOME; LOGOS_DIR = C.LOGOS; RUNTIME = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "agenteos")
VOZ_DIR = C.VOZES_SYS; CATALOGO = "/etc/agenteos/catalogo.json"; MODELOS = C.MODELOS_USER
def catalogo():
    try: return json.load(open(CATALOGO))
    except Exception: return {"modelos": [], "vozes": []}
def ler():
    c = C.ler(); return {"nome": c["nome"], "logo": c["logo"], "voz": c["voz"]["voz"], "modelo": c["llm"]["modelo"].replace(".gguf", ""),
                         "telemetria": c.get("telemetria", False), "cidade": c.get("cidade", {}), "configurado": os.path.exists(C.OOBE_FEITO)}
def salvar(**kw):
    m = {}
    for k, v in kw.items():
        if k == "voz": m["voz"] = {"voz": v}
        elif k == "modelo": m["llm"] = {"modelo": v if v.endswith(".gguf") else v + ".gguf"}
        else: m[k] = v
    C.salvar(m); return ler()
def logos():
    try: return [tuple(l.rstrip("\n").split("\t")) for l in open(os.path.join(LOGOS_DIR, "logos.txt"), encoding="utf-8")]
    except Exception: return []
def logo_png(key, size=128):
    suf = "" if size >= 512 else f"-{size}"
    p = os.path.join(LOGOS_DIR, f"{key}{suf}.png")
    return p if os.path.exists(p) else os.path.join(LOGOS_DIR, f"1-orbe{suf}.png")
def modelo_path(c=None): return C.modelo_caminho(C.ler()["llm"]["modelo"])
def voz_arquivo(voz): return C.voz_caminho(voz)
def voz_pronta(voz): return os.path.exists(C.PIPER) and bool(C.voz_caminho(voz))
