# AGENTE/OS 0.2 — créditos e licenças

O AGENTE/OS é uma distribuição baseada no Debian 13 (trixie). Ele junta projetos abertos; cada um mantém a sua licença.
Os textos completos estão em /usr/share/doc/<pacote>/copyright (pacotes Debian) e em /usr/share/doc/agenteos/licencas.

## Componentes vendorizados (fora do repositório Debian)
| Componente | Versão | Licença | Uso no AGENTE/OS |
|---|---|---|---|
| OpenClaw | 2026.11.7 (e31bbf0) | MIT | "Núcleo": agente nativo (gateway, ferramentas, navegador por CDP). Fork enxugado + tema + plugin agenteos |
| Node.js | 26.13.1 | MIT (+ terceiros, ver LICENSE) | runtime do Núcleo |
| llama.cpp / ggml | 9fba51d (2026-11-16) | MIT | LLM local (llama-server, API OpenAI em 127.0.0.1:8088) |
| whisper.cpp | 96ec4d9 (2026-11-23) | MIT | reconhecimento de fala (pt) |
| Piper (piper1-gpl, pacote piper-tts) | 1.8.0 | GPL-3.0-or-later | síntese de voz pt-BR (venv em /opt/agenteos/py) |
| Qwen2.5-0.5B-Instruct (GGUF Q4_K_M) | — | Apache-2.0 | modelo local incluso |
| Whisper tiny (ggml) | — | MIT | modelo de fala incluso |
| Voz pt_BR-faber-medium (Piper) | — | ver MODEL_CARD da voz (rhasspy/piper-voices) | voz incluída |

## Pacotes Debian principais
Calamares (GPL-3), XFCE 4.20 (GPL-2), Plank (GPL-3), picom (MPL-2.0/MIT), Thunar (GPL-2), Chromium (BSD-3 e outras),
xdotool (BSD-3), wmctrl (GPL-2), maim/slop (GPL-3), Tesseract OCR (Apache-2.0), python3-xlib (LGPL-2.1+), AT-SPI (LGPL-2.1+),
conky (GPL-3), Plymouth (GPL-2), Flatpak (LGPL-2.1+), PipeWire (MIT), cron (ISC-like), SQLite (domínio público).

## Inspirações (sem código copiado)
- Pixel Agents (MIT) — ideia de ver agentes trabalhando num escritório em pixel art; a cena do AGENTE/OS é original, desenhada em canvas.
- Nothing OS (matriz de pontos, preto/branco/vermelho) e macOS (dock, Finder, barra superior, blur) — só referência visual.
- Gemini no Chromebook/"Googlebook" — gesto de chamar o assistente; aqui é "chacoalhar o mouse".

## Fontes
Doto (OFL-1.1), Geist e Geist Mono (OFL-1.1), Press Start 2P (OFL-1.1).
