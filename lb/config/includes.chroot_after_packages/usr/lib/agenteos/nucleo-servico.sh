#!/bin/sh
# Núcleo do AGENTE/OS: gateway do OpenClaw (fork nativo) com o estado em ~/.agenteos/nucleo.
export PATH="/opt/agenteos/node/bin:/opt/agenteos/nucleo/bin:/usr/bin:/bin"
export OPENCLAW_STATE_DIR="$HOME/.agenteos/nucleo" NODE_OPTIONS="--max-old-space-size=768"
[ -f "$OPENCLAW_STATE_DIR/openclaw.json" ] || python3 -c "import sys;sys.path.insert(0,'/usr/lib/agenteos');import agenteosd;agenteosd.gerar_config_nucleo()"
# Debian 13 usa umask 002 para usuários (grupo próprio): o OpenClaw recusa diretórios de estado graváveis pelo grupo.
umask 077; mkdir -p "$OPENCLAW_STATE_DIR"; chmod go-w "$HOME" "$HOME/.agenteos" 2>/dev/null; chmod 700 "$OPENCLAW_STATE_DIR"
exec openclaw gateway run
