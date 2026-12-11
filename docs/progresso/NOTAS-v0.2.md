# AGENTE/OS v0.2 — notas de progresso (sobrevive a reinício do box)
- lb tree: /workspace/agenteos-v02/lb
- vendor: /workspace/agenteos-v02/vendor (llama-bin, whisper-bin, node, nucleo/openclaw, modelos)
- src (código próprio): /workspace/agenteos-v02/src

## 2026-11-23 ~19:58 — testes no host (OK)
- llama.cpp/whisper instalados em vendor/opt-agenteos (RUNPATH $ORIGIN). fork-nucleo.sh aplicado em vendor/nucleo (mantém docs/reference/templates!).
- teste/raiz = prefixo de testes (AGENTEOS_PREFIXO), teste/home-agenteos = AGENTEOS_DIR.
- Modo rápido 0.5B OK. Piper→whisper ida e volta OK. Gateway OpenClaw OK c/ plugin agenteos (evento "Núcleo no ar").
- 0.5B: prompt OpenClaw 15.8k tokens estoura → tools.byProvider.local profile minimal + alsoAllow → 3.4k tokens. Qualidade 0.5B ruim p/ agente.
- Download HF via API (Qwen3-4B 2.5GB) OK. Modo agente c/ Qwen3-4B + ferramenta agenteos_agenda criou evento real (58 s CPU).
