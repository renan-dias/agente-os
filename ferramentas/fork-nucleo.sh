#!/bin/sh
# AGENTE/OS 0.2 — "fork nativo" do OpenClaw (MIT) como Núcleo do sistema.
# Uso: fork-nucleo.sh <prefixo-npm>   (ex.: vendor/nucleo, onde está lib/node_modules/openclaw)
# 1) enxuga o pacote (docs, sourcemaps, tipos, vídeo promocional)
# 2) rebrand da Control UI: título, ícones e um tema AGENTE/OS (preto, branco, vermelho, Geist/Doto)
# 3) grava NUCLEO-AGENTEOS.txt com a origem, o commit e a licença MIT preservada
set -e
P="$1"; O="$P/lib/node_modules/openclaw"; [ -f "$O/package.json" ] || { echo "openclaw não encontrado em $O"; exit 1; }
VER=$(python3 -c "import json;print(json.load(open('$O/package.json'))['version'])")
find "$O" -name "*.map" -delete; find "$O" -name "*.d.ts" -delete; find "$O" -name "*.d.mts" -delete
find "$O/docs" -mindepth 1 -maxdepth 1 ! -name reference -exec rm -rf {} +; find "$O/docs/reference" -mindepth 1 -maxdepth 1 ! -name templates -exec rm -rf {} +; rm -rf "$O/dist/control-ui/social-preview-v1.mp4"
find "$O/dist/control-ui" -name "*.gz" -delete   # o gateway serve os arquivos normais; .gz só duplicava
UI="$O/dist/control-ui"
cat > "$UI/agenteos.css" <<'C'
/* AGENTE/OS — tema do Núcleo (sobre o OpenClaw Control) */
@font-face{font-family:"Geist";src:url("http://127.0.0.1:7700/fontes/Geist-Regular.ttf")}
@font-face{font-family:"Doto";src:url("http://127.0.0.1:7700/fontes/Doto-Bold.ttf")}
:root,:root[data-theme],html[data-theme-mode="dark"]{--bg:#050505!important;--bg-content:#0b0b0b!important;--bg-muted:#121212!important;
 --accent:#E8302A!important;--accent-hover:#ff4a43!important;--accent-muted:#E8302A!important;--accent-subtle:#E8302A1f!important;
 --text:#f2f2f2!important;--border:#232323!important}
body{font-family:"Geist",system-ui,sans-serif!important;background:#050505!important}
body::after{content:"AGENTE/OS · NÚCLEO";position:fixed;right:14px;bottom:10px;font:700 11px "Doto",monospace;letter-spacing:3px;color:#E8302A;opacity:.85;pointer-events:none;z-index:99999}
C
python3 - "$UI/index.html" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p).read()
s=s.replace("<title>OpenClaw Control</title>","<title>AGENTE/OS · Núcleo</title>")
s=s.replace('content="#111318"','content="#050505"')
if "agenteos.css" not in s: s=s.replace("</head>",'  <link rel="stylesheet" href="./agenteos.css" />\n  </head>',1)
open(p,"w").write(s)
PY
[ -f /usr/share/agenteos/logos/1-orbe-128.png ] && cp /usr/share/agenteos/logos/1-orbe-128.png "$UI/favicon-32.png" || true
[ -n "$LOGO" ] && cp "$LOGO" "$UI/favicon-32.png" && cp "$LOGO" "$UI/apple-touch-icon.png" || true
cat > "$O/NUCLEO-AGENTEOS.txt" <<T
Núcleo do AGENTE/OS 0.2 = OpenClaw $VER (https://github.com/openclaw/openclaw), licença MIT (ver LICENSE, preservado).
Modificações do AGENTE/OS: pacote enxugado (docs, sourcemaps, tipos), tema/título da Control UI,
plugin nativo em /usr/lib/agenteos/nucleo-plugin (ferramentas de tela, mouse/teclado, voz, agenda, rotinas)
e configuração gerada pelo agenteosd (~/.agenteos/nucleo/openclaw.json).
T
echo "fork-nucleo: ok ($VER) — $(du -sh "$P" | cut -f1)"
