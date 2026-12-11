#!/bin/sh
# AGENTE/OS 0.3 — modelo de código (Qwen2.5-Coder) para gerar widgets; baixado no primeiro boot, nunca dentro da ISO.
J() { python3 -c "import sys;sys.path.insert(0,'/usr/lib/agenteos');import comum as C;c=C.ler();print($1)"; }
MODELO=$(J "C.modelo_caminho(c['coder']['modelo']) or C.modelo_caminho('qwen2.5-coder-0.5b-instruct-q4_k_m.gguf') or C.modelo_caminho('qwen2.5-coder-1.5b-instruct-q4_k_m.gguf') or ''")
[ -n "$MODELO" ] || { echo "modelo de código ainda não baixado"; exit 0; }
TH=$(( $(nproc) > 2 ? $(nproc) / 2 : 1 ))
exec /opt/agenteos/llama/bin/llama-server -m "$MODELO" --alias coder --host 127.0.0.1 --port 8089 -c 4096 -t "$TH" --no-webui -np 1
