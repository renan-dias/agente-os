#!/usr/bin/python3
"""AGENTE/OS 0.3 — um agente do time (instância do agenteos-agente@<id>.service).
Lê a fila ~/.agenteos/filas/<id>/*.json, pensa com o Núcleo (ou o LLM rápido, se o Núcleo não estiver no ar) usando o
prompt do papel dele, e publica cada passo como evento — que vira nó no modo de nós e animação no Escritório."""
import os, sys, json, time, glob, re, subprocess, urllib.request
sys.path.insert(0, "/usr/lib/agenteos")
import comum as C

AID = sys.argv[1]
FILA = os.path.join(C.DIR, "filas", AID); os.makedirs(FILA, exist_ok=True)
SAIDA = os.path.join(C.DIR, "filas", AID + "-feitas"); os.makedirs(SAIDA, exist_ok=True)

def api(p, d=None, t=600):
    req = urllib.request.Request(f"http://127.0.0.1:{C.PORTA_API}{p}", data=json.dumps(d).encode() if d is not None else None,
                                 headers={"Content-Type": "application/json", "X-AgenteOS": "1"})
    with urllib.request.urlopen(req, timeout=t) as r: return json.loads(r.read())

def eu():
    for a in C.ler_json(os.path.join(C.DIR, "agentes.json"), {"agentes": []})["agentes"]:
        if a["id"] == AID: return a
    raise SystemExit(f"agente {AID} não existe em agentes.json")

def pensar(a, pedido, tarefa, modo="agente"):
    C.evento(AID, "pensando", pedido[:120], tarefa=tarefa)
    r = api("/api/conversar", {"modo": modo, "mensagens": [{"role": "user", "content": f"[{a['nome']}] {a['prompt']}\n\nTAREFA: {pedido}"}]})
    return r.get("texto") or ("(falhou: " + str(r.get("erro")) + ")")

def seguranca(a, pedido, tarefa):
    """Sentinela: comandos de laboratório passam pela ferramenta que confere o escopo antes de rodar."""
    m = re.search(r"(varr\w*|scan\w*|nmap)\s+([\w./:-]+)", pedido, re.I)
    c = re.search(r"(captur\w*|tráfego|trafego)\D*(\d+)?", pedido, re.I)
    if m:
        alvo = m.group(2); C.evento(AID, "executando", f"nmap em {alvo} (conferindo escopo)", tarefa=tarefa, ferramenta="nmap")
        out = subprocess.run(["agenteos-seguranca", "varrer", alvo], capture_output=True, text=True, timeout=900)
        res = (out.stdout + out.stderr)[-3000:]
        C.evento(AID, "passo", f"varredura terminou (rc={out.returncode})", tarefa=tarefa)
        return pensar(a, f"Explique para o usuário, em português e em tópicos, este resultado do nmap e o que ele deve corrigir:\n{res}", tarefa, "rapido") if out.returncode == 0 else res
    if c:
        n = c.group(2) or "50"; C.evento(AID, "executando", f"capturando {n} pacotes", tarefa=tarefa, ferramenta="tcpdump")
        out = subprocess.run(["agenteos-seguranca", "capturar", n], capture_output=True, text=True, timeout=300)
        return (out.stdout + out.stderr)[-3000:]
    return pensar(a, pedido, tarefa)

def arquiteto(a, pedido, tarefa):
    """Arquiteto: divide o pedido entre back-end e front-end e acompanha."""
    plano = pensar(a, f"Divida em no máximo 2 subtarefas, uma para o back-end e outra para o front-end. Responda só JSON: "
                      f'{{"backend": "...", "frontend": "..."}}. Pedido: {pedido}', tarefa, "rapido")
    try: j = json.loads(re.search(r"\{.*\}", plano, re.S).group(0))
    except Exception: j = {}
    time_ = [x["id"] for x in C.ler_json(os.path.join(C.DIR, "agentes.json"), {"agentes": []})["agentes"]]
    for papel in ("backend", "frontend"):
        if j.get(papel) and papel in time_:
            C.evento(AID, "passo", f"delegou ao {papel}: {j[papel][:80]}", tarefa=tarefa, para=papel)
            api("/api/v3/agente/tarefa", {"id": papel, "pedido": j[papel], "pai": tarefa})
    return plano

def main():
    a = eu(); C.evento(AID, "info", f"{a['nome']} no escritório ({a.get('comportamento')})")
    ultimo = time.time()
    while True:
        arqs = sorted(glob.glob(os.path.join(FILA, "*.json")))
        if not arqs:
            time.sleep(2)
            if time.time() - ultimo > 900: C.evento(AID, "info", "aguardando tarefas"); ultimo = time.time()
            continue
        f = arqs[0]; t = C.ler_json(f, {}); os.remove(f); tid = t.get("id", "?"); a = eu()
        C.evento(AID, "trabalhando", t.get("pedido", "")[:120], tarefa=tid)
        try:
            if a.get("perfil") == "hacking": r = seguranca(a, t["pedido"], tid)
            elif AID == "arquiteto": r = arquiteto(a, t["pedido"], tid)
            else: r = pensar(a, t["pedido"], tid)
            C.gravar_json(os.path.join(SAIDA, tid + ".json"), {**t, "resposta": r, "fim": time.time()})
            C.evento(AID, "fim", (r or "")[:160], tarefa=tid)
        except Exception as e:
            C.evento(AID, "erro", str(e)[:160], tarefa=tid)
        ultimo = time.time()

if __name__ == "__main__":
    main()
