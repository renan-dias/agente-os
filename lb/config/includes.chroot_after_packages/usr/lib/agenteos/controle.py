#!/usr/bin/python3
"""AGENTE/OS 0.2 — Mãos e Olho: o agente controla mouse e teclado (xdotool) e lê a tela (maim + Tesseract).
Uso pela linha de comando:  agenteos-controle <ação> [args]   (ex.: agenteos-controle clicar-em "Salvar")
Ações: posicao | mover X Y | clicar [X Y] [botao] | duplo [X Y] | digitar TEXTO | tecla COMBO | rolar cima|baixo [N]
       janelas | focar NOME | tela [ARQ] | ler-tela [X Y L A] | encontrar TEXTO | clicar-em TEXTO"""
import os, sys, subprocess, shutil, time, json, csv, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C

AVISO = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "agenteos-maos-aviso")

def xdo(*a): return subprocess.run(["xdotool"] + [str(x) for x in a], capture_output=True, text=True, timeout=20).stdout.strip()

def avisar():
    try:
        if time.time() - os.path.getmtime(AVISO) < 45: return
    except Exception: pass
    open(AVISO, "w").close()
    C.notificar("O agente está usando o mouse e o teclado", "Mexa o mouse com força para retomar o controle.", "input-mouse")

def posicao():
    out = dict(l.split(":") for l in xdo("getmouselocation", "--shell").replace("=", ":").splitlines() if ":" in l)
    return {"x": int(out.get("X", 0)), "y": int(out.get("Y", 0))}

def mover(x, y, suave=True):
    avisar()
    if suave:
        p = posicao(); n = 12
        for i in range(1, n + 1):
            xdo("mousemove", int(p["x"] + (x - p["x"]) * i / n), int(p["y"] + (y - p["y"]) * i / n)); time.sleep(0.012)
    xdo("mousemove", int(x), int(y)); return posicao()

def clicar(x=None, y=None, botao=1, vezes=1):
    if x is not None: mover(int(x), int(y))
    avisar(); xdo("click", "--repeat", vezes, "--delay", 90, botao); return "clicado"

def digitar(texto):
    avisar(); xdo("type", "--delay", 18, "--", texto); return f"digitado ({len(texto)} caracteres)"

def tecla(combo):
    avisar(); xdo("key", "--clearmodifiers", combo); return f"tecla {combo}"

def rolar(direcao="baixo", n=3):
    avisar(); xdo("click", "--repeat", int(n), 5 if direcao.startswith("b") else 4); return "rolado"

def janelas():
    out = []
    for l in C.sh(["wmctrl", "-lx"]).splitlines():
        p = l.split(None, 4)
        if len(p) >= 5: out.append({"id": p[0], "classe": p[2], "titulo": p[4]})
    return out

def focar(nome):
    r = subprocess.run(["wmctrl", "-a", nome], capture_output=True); return "focada" if r.returncode == 0 else "não encontrei a janela"

def tela(arq=None, regiao=None):
    arq = arq or f"/tmp/agenteos-tela-{os.getuid()}.png"
    cmd = ["maim", "-u"]
    if regiao: cmd += ["-g", "{2}x{3}+{0}+{1}".format(*regiao)]
    subprocess.run(cmd + [arq], check=True, timeout=20); return arq

def ocr_tsv(png):
    r = subprocess.run(["tesseract", png, "-", "-l", "por+eng", "--psm", "3", "tsv"], capture_output=True, text=True, timeout=120)
    return list(csv.DictReader(io.StringIO(r.stdout), delimiter="\t", quoting=csv.QUOTE_NONE))

def ler_tela(regiao=None):
    png = tela(regiao=regiao)
    r = subprocess.run(["tesseract", png, "-", "-l", "por+eng", "--psm", "3"], capture_output=True, text=True, timeout=120)
    return r.stdout.strip()

def blocos(png, dx=0, dy=0):
    """Agrupa as palavras do OCR em blocos (parágrafos) com retângulo — usado pela captura de bloco."""
    bl = {}
    for w in ocr_tsv(png):
        try:
            if int(w.get("conf", "-1").split(".")[0]) < 30 or not (w.get("text") or "").strip(): continue
            k = (w["block_num"], w["par_num"]); x, y, l, a = int(w["left"]) + dx, int(w["top"]) + dy, int(w["width"]), int(w["height"])
        except Exception: continue
        b = bl.setdefault(k, {"x1": x, "y1": y, "x2": x + l, "y2": y + a, "palavras": []})
        b["x1"], b["y1"], b["x2"], b["y2"] = min(b["x1"], x), min(b["y1"], y), max(b["x2"], x + l), max(b["y2"], y + a)
        b["palavras"].append(w["text"])
    return [{"x": b["x1"], "y": b["y1"], "l": b["x2"] - b["x1"], "a": b["y2"] - b["y1"], "texto": " ".join(b["palavras"])} for b in bl.values()]

def encontrar(texto):
    png = tela(); alvo = texto.lower().split(); achados = []
    ws = [w for w in ocr_tsv(png) if (w.get("text") or "").strip()]
    for i, w in enumerate(ws):
        seq = [x["text"].lower() for x in ws[i:i + len(alvo)]]
        if seq and all(a in s for a, s in zip(alvo, seq)):
            x1 = int(ws[i]["left"]); y1 = int(ws[i]["top"]); u = ws[min(len(ws) - 1, i + len(alvo) - 1)]
            x2 = int(u["left"]) + int(u["width"]); y2 = int(u["top"]) + int(u["height"])
            achados.append({"x": (x1 + x2) // 2, "y": (y1 + y2) // 2, "texto": " ".join(x["text"] for x in ws[i:i + len(alvo)])})
    return achados

def clicar_em(texto):
    a = encontrar(texto)
    if not a: return f"não encontrei “{texto}” na tela"
    clicar(a[0]["x"], a[0]["y"]); return f"cliquei em “{a[0]['texto']}” ({a[0]['x']},{a[0]['y']})"

def executar(d):
    a = d.get("acao", "").replace("-", "_")
    if a == "posicao": return posicao()
    if a == "mover": return mover(int(d["x"]), int(d["y"]))
    if a == "clicar": return clicar(d.get("x"), d.get("y"), int(d.get("botao", 1)))
    if a == "duplo": return clicar(d.get("x"), d.get("y"), 1, 2)
    if a == "digitar": return digitar(d["texto"])
    if a == "tecla": return tecla(d["tecla"])
    if a == "rolar": return rolar(d.get("direcao", "baixo"), d.get("n", 3))
    if a == "janelas": return janelas()
    if a == "focar": return focar(d["nome"])
    if a == "tela": return tela(d.get("arquivo"))
    if a == "ler_tela": return ler_tela(d.get("regiao"))
    if a == "encontrar": return encontrar(d["texto"])
    if a == "clicar_em": return clicar_em(d["texto"])
    raise ValueError("ação desconhecida: " + a)

def main(argv):
    if not argv or argv[0] in ("-h", "--help", "ajuda"): print(__doc__); return
    a, r = argv[0].replace("-", "_"), argv[1:]
    d = {"acao": a}
    if a in ("mover",): d.update(x=r[0], y=r[1])
    elif a in ("clicar", "duplo"):
        if len(r) >= 2: d.update(x=r[0], y=r[1])
        if len(r) == 3: d["botao"] = r[2]
    elif a == "digitar": d["texto"] = " ".join(r)
    elif a == "tecla": d["tecla"] = r[0]
    elif a == "rolar": d.update(direcao=(r or ["baixo"])[0], n=int(r[1]) if len(r) > 1 else 3)
    elif a == "focar": d["nome"] = " ".join(r)
    elif a == "tela": d["arquivo"] = r[0] if r else None
    elif a == "ler_tela" and len(r) == 4: d["regiao"] = [int(x) for x in r]
    elif a in ("encontrar", "clicar_em"): d["texto"] = " ".join(r)
    agente = "olho" if a in ("tela", "ler_tela", "encontrar") else "maos"
    C.evento(agente, "executando", " ".join(argv)[:120])
    res = executar(d)
    C.evento(agente, "fim", str(res)[:120])
    print(json.dumps(res, ensure_ascii=False, indent=1) if not isinstance(res, str) else res)

if __name__ == "__main__":
    main(sys.argv[1:])
