#!/bin/bash
# AGENTE/OS 0.2 — recria vendor/ (binários e modelos que NÃO vão no tar da fonte). Precisa de internet, git, cmake, build-essential, curl, patchelf.
set -euxo pipefail
B=${B:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)}; V=$B/vendor; mkdir -p $V/modelos $V/opt-agenteos
# 1) Node.js 26 (runtime do Núcleo)
cd $V; [ -d node ] || { curl -fLO https://nodejs.org/dist/v26.13.1/node-v26.13.1-linux-x64.tar.xz; mkdir node; tar -xJf node-v26.13.1-linux-x64.tar.xz -C node --strip-components=1; }
# 2) OpenClaw 2026.11.7 (MIT, commit e31bbf0) -> vendor/nucleo, depois o fork/rebrand do AGENTE/OS
export PATH=$V/node/bin:$PATH NPM_CONFIG_PREFIX=$V/nucleo
npm install -g openclaw@2026.11.7
bash $B/ferramentas/fork-nucleo.sh $V/nucleo   # caminho do prefixo (o original chamava sem argumento)
# 3) llama.cpp (9fba51d) e whisper.cpp (96ec4d9), variantes de CPU portáveis
[ -d $V/llama.cpp ] || git clone https://github.com/ggml-org/llama.cpp $V/llama.cpp
git -C $V/llama.cpp checkout 9fba51d
[ -d $V/whisper.cpp ] || git clone https://github.com/ggml-org/whisper.cpp $V/whisper.cpp
git -C $V/whisper.cpp checkout 96ec4d9
bash $B/ferramentas/vendor-scripts/compila.sh
# instalar em vendor/opt-agenteos/{llama,whisper}/{bin,lib} e corrigir RUNPATH:
for p in llama whisper; do mkdir -p $V/opt-agenteos/$p/bin; cp -a $V/obj-$p/bin/* $V/opt-agenteos/$p/bin/; done
find $V/opt-agenteos -type f \( -name '*.so*' -o -perm -u+x \) -exec patchelf --set-rpath '$ORIGIN' {} \; 2>/dev/null || true
# 4) Piper 1.8.0 (piper1-gpl) num venv
python3 -m venv $V/py && $V/py/bin/pip install piper-tts==1.8.0
# 5) modelos incluídos na ISO (Qwen2.5-0.5B, whisper tiny, voz pt_BR faber)
cd $V/modelos && bash $B/ferramentas/vendor-scripts/baixa.sh
echo VENDOR_OK  # depois: sudo progresso/etapa-iso.sh  (lb config/chroot já descritos em src/build e lb/config)
