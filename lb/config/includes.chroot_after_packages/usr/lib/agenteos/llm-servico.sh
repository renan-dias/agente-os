#!/bin/sh
# AGENTE/OS 0.3 — sobe o llama-server (API OpenAI em 127.0.0.1:8088) com o modelo ativo do usuário.
# Threads e n-gpu-layers vêm da gangorra (~/.agenteos/llm-ajuste.json), quando ela estiver ligada.
J() { python3 -c "import sys,json;sys.path.insert(0,'/usr/lib/agenteos');import comum as C;c=C.ler();print($1)"; }
MODELO=$(J "C.modelo_caminho(c['llm']['modelo']) or C.modelo_caminho('qwen2.5-0.5b-instruct-q4_k_m.gguf') or ''")
CTX=$(J "c['llm'].get('contexto',8192)"); TH=$(J "c['llm'].get('threads',0)")
[ -n "$MODELO" ] || { echo "sem modelo local"; exit 0; }
AJ="$HOME/.agenteos/llm-ajuste.json"; NGL=0
if [ -f "$AJ" ]; then
  T2=$(python3 -c "import json;print(json.load(open('$AJ')).get('threads',0))" 2>/dev/null); [ -n "$T2" ] && [ "$T2" != 0 ] && [ "$TH" = 0 ] && TH=$T2
  NGL=$(python3 -c "import json;print(json.load(open('$AJ')).get('ngl',0))" 2>/dev/null || echo 0)
fi
[ "$TH" = "0" ] && TH=$(( $(nproc) > 1 ? $(nproc) - 1 : 1 ))
printf '{"threads": %s, "ngl": %s, "modelo": "%s", "ts": %s}\n' "$TH" "$NGL" "$(basename "$MODELO")" "$(date +%s)" > "$HOME/.agenteos/llm-rodando.json"
exec /opt/agenteos/llama/bin/llama-server -m "$MODELO" --alias local --host 127.0.0.1 --port 8088 -c "$CTX" -t "$TH" -ngl "$NGL" --jinja --no-webui -np 1 --slots
