#!/usr/bin/python3
"""AGENTE/OS 0.3 — Gangorra de desempenho.
Reserva recursos para VOCÊ e dá o resto para a IA, ajustando em tempo real o agenteos-ia.slice (cgroups v2 via systemd):
CPUQuota, MemoryHigh/MemoryMax e IOWeight. Também calcula os threads e o n-gpu-layers do llama.cpp conforme a carga e a
RAM/VRAM livres, e reinicia o LLM com os novos valores só quando ele está ocioso. Nunca deixa a IA pegar tudo."""
import os, sys, time, json, re, subprocess, glob, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comum as C

GANG = os.path.join(C.DIR, "gangorra.json"); N = os.cpu_count() or 1; UID = os.getuid()
CG = f"/sys/fs/cgroup/user.slice/user-{UID}.slice/user@{UID}.service"
SLICE = "agenteos-ia.slice"

def cpu_total():
    v = list(map(int, open("/proc/stat").readline().split()[1:8])); ocioso = v[3] + v[4]; return sum(v), ocioso

def cg_cpu():
    try:
        for l in open(f"{CG}/agenteos.slice/{SLICE}/cpu.stat"):
            if l.startswith("usage_usec"): return int(l.split()[1])
    except Exception: pass
    return 0

def cg_mem():
    try: return int(open(f"{CG}/agenteos.slice/{SLICE}/memory.current").read())
    except Exception: return 0

def meminfo():
    m = {}
    for l in open("/proc/meminfo"):
        k, v = l.split(":"); m[k] = int(v.split()[0]) * 1024
    return m

def psi(k):
    try: return float(re.search(r"avg10=([\d.]+)", open(f"/proc/pressure/{k}").read()).group(1))
    except Exception: return 0.0

def vram_livre():
    """(livre, total) em bytes da GPU, se houver: NVIDIA via nvidia-smi, AMD via sysfs. Sem GPU -> (0, 0)."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free,memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=4).stdout
        if out.strip(): f, t = map(int, out.split("\n")[0].split(",")); return f * 2**20, t * 2**20
    except Exception: pass
    for d in glob.glob("/sys/class/drm/card*/device"):
        try:
            t = int(open(d + "/mem_info_vram_total").read()); u = int(open(d + "/mem_info_vram_used").read()); return t - u, t
        except Exception: continue
    return 0, 0

def modelo_info():
    c = C.ler(); p = C.modelo_caminho(c["llm"]["modelo"]) or C.modelo_caminho("qwen2.5-0.5b-instruct-q4_k_m.gguf")
    tam = os.path.getsize(p) if p and os.path.exists(p) else 0
    # camadas aproximadas por tamanho (Qwen 0.5B: 24, 1.5B: 28, 3B: 36, 7B: 28, 14B: 48)
    camadas = 24 if tam < 6e8 else 28 if tam < 1.5e9 else 36 if tam < 2.5e9 else 28 if tam < 6e9 else 48
    return tam, camadas

def llm_ocioso():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{C.PORTA_LLM}/slots", timeout=2) as r:
            return not any(s.get("is_processing") for s in json.loads(r.read()))
    except Exception:
        return True

def aplicar(quota_pct, mem_high, mem_max, io_peso):
    props = [f"CPUQuota={int(quota_pct)}%", f"MemoryHigh={int(mem_high)}", f"MemoryMax={int(mem_max)}", f"IOWeight={int(io_peso)}"]
    r = subprocess.run(["systemctl", "--user", "set-property", "--runtime", SLICE] + props, capture_output=True, text=True, timeout=15)
    return r.returncode == 0, (r.stderr or "").strip()[:200]

def main():
    t_ant, o_ant = cpu_total(); ia_ant = cg_cpu(); ts_ant = time.time()
    estado = C.ler_json(GANG, {}); aplicado = estado.get("aplicado", {}); decisoes = estado.get("decisoes", [])[-20:]
    ultimo_restart = 0; hist_user = []
    C.evento("gangorra", "info", f"gangorra ligada · {N} núcleos")
    while True:
        time.sleep(3)
        cfg = C.ler().get("gangorra", {}); modo = cfg.get("modo", "auto")
        t, o = cpu_total(); ia = cg_cpu(); agora = time.time()
        dt_j = max(1, t - t_ant); ocupado = 1 - (o - o_ant) / dt_j                       # fração da máquina toda ocupada
        ia_frac = max(0.0, (ia - ia_ant) / 1e6 / max(0.1, agora - ts_ant) / N)        # fração usada pela IA
        user_frac = max(0.0, ocupado - ia_frac)
        t_ant, o_ant, ia_ant, ts_ant = t, o, ia, agora
        hist_user.append(user_frac); hist_user = hist_user[-5:]; user_med = sum(hist_user) / len(hist_user)
        m = meminfo(); total = m["MemTotal"]; disp = m["MemAvailable"]; ia_mem = cg_mem()
        reserva_cpu = max(cfg.get("reserva_cpu_pct", 25) / 100, 1 / N)               # sempre ao menos 1 núcleo para você
        teto = min(cfg.get("teto_ia_pct", 75) / 100, 1 - reserva_cpu)
        reserva_ram = max(cfg.get("reserva_ram_mb", 1536) * 2**20, 0.15 * total)
        p_cpu, p_mem, p_io = psi("cpu"), psi("memory"), psi("io")
        # gangorra: quanto mais você usa, menos a IA pode usar (com piso de meio núcleo para ela não travar)
        livre_ia = max(0.5 / N, min(teto, 1 - reserva_cpu - user_med * 1.15))
        if p_cpu > 40: livre_ia = max(0.5 / N, livre_ia * 0.7)
        if modo == "manual": livre_ia = teto
        quota_pct = round(livre_ia * N * 100 / 25) * 25 or 50                      # degraus de 25% (1/4 de núcleo)
        mem_max = max(1.0 * 2**30, total - reserva_ram)
        mem_high = max(0.8 * 2**30, min(mem_max * 0.9, ia_mem + disp - reserva_ram))
        if p_mem > 20: mem_high = max(0.8 * 2**30, mem_high * 0.85)
        io_peso = 30 if user_med > 0.35 or p_io > 30 else 80
        threads = max(1, min(N - 1 if N > 1 else 1, int(livre_ia * N + 0.5)))
        vf, vt = vram_livre(); tam, camadas = modelo_info()
        ngl = 0
        if vt and tam:
            ngl = camadas + 1 if vf > tam * 1.3 + 3e8 else max(0, int(camadas * (vf - 3e8) / (tam * 1.3)))
        alvo = {"quota": quota_pct, "mem_high": int(mem_high // 2**20 * 2**20), "mem_max": int(mem_max // 2**20 * 2**20), "io": io_peso}
        mudou = (abs(alvo["quota"] - aplicado.get("quota", -999)) >= 50 or abs(alvo["mem_high"] - aplicado.get("mem_high", 0)) > 256 * 2**20
                 or alvo["io"] != aplicado.get("io") or alvo["mem_max"] != aplicado.get("mem_max"))
        msg = ""
        if mudou:
            ok, err = aplicar(alvo["quota"], alvo["mem_high"], alvo["mem_max"], alvo["io"])
            if ok:
                aplicado = alvo
                msg = f"IA: {alvo['quota']}% de CPU (de {N*100}%), RAM até {alvo['mem_high'] / 2**30:.1f} GB · você usa {user_med*100:.0f}%"
                decisoes.append({"ts": agora, "texto": msg}); decisoes = decisoes[-20:]
                C.evento("gangorra", "info", msg)
            else:
                msg = "falhou ao ajustar a slice: " + err
        # threads/ngl do llama.cpp: grava para o llm-servico.sh e reinicia o LLM só se estiver ocioso (no máx. a cada 5 min)
        llm = C.ler_json(os.path.join(C.DIR, "llm-rodando.json"), {})
        if (abs(llm.get("threads", threads) - threads) >= 2 or llm.get("ngl", ngl) != ngl) and agora - ultimo_restart > 300 and llm_ocioso() and modo == "auto":
            C.gravar_json(os.path.join(C.DIR, "llm-ajuste.json"), {"threads": threads, "ngl": ngl, "ts": agora})
            subprocess.run(["systemctl", "--user", "try-restart", "agenteos-llm.service"], timeout=30)
            ultimo_restart = agora
            C.evento("gangorra", "executando", f"LLM reiniciado com {threads} threads e {ngl} camadas na GPU")
        elif not os.path.exists(os.path.join(C.DIR, "llm-ajuste.json")):
            C.gravar_json(os.path.join(C.DIR, "llm-ajuste.json"), {"threads": threads, "ngl": ngl, "ts": agora})
        C.gravar_json(GANG, {"ts": agora, "modo": modo, "cpus": N, "voce_pct": round(user_med * 100, 1), "ia_pct": round(ia_frac * 100, 1),
                             "ocupado_pct": round(ocupado * 100, 1), "cpu_quota_pct": aplicado.get("quota"), "mem_high": aplicado.get("mem_high"),
                             "mem_max": aplicado.get("mem_max"), "io_peso": aplicado.get("io"), "ia_mem": ia_mem, "ram_total": total, "ram_disp": disp,
                             "psi": {"cpu": p_cpu, "memoria": p_mem, "io": p_io}, "threads_rec": threads, "ngl_rec": ngl,
                             "vram": {"livre": vf, "total": vt}, "llm": llm, "aplicado": aplicado, "decisoes": decisoes,
                             "reserva": {"cpu_pct": round(reserva_cpu * 100), "ram": int(reserva_ram)},
                             "resumo": f"IA {aplicado.get('quota', '?')}% · você {user_med*100:.0f}%", "ultima_msg": msg})

if __name__ == "__main__":
    main()
