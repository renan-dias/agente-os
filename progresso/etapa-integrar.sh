#!/bin/sh
# AGENTE/OS 0.3 — integra a configuração e os componentes vendorizados no chroot. Idempotente.
# Uso: sudo progresso/etapa-integrar.sh   (log: logs/integrar.log)
# Adaptado para o repositório: os caminhos são relativos à raiz do clone (antes eram /workspace/agenteos-v0x).
set -e
B=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd); C=$B/lb/chroot; V2=$B/vendor; V=$B/vendor
mkdir -p $B/logs
[ -d $C ] || { echo "chroot não encontrado em $C — rode antes: cd lb && sh auto_config.sh && sudo lb bootstrap && sudo lb chroot"; exit 1; }
exec >> $B/logs/integrar.log 2>&1
echo "== $(date) integrar 0.3"
rsync -a --chown=root:root $B/lb/config/includes.chroot_after_packages/ $C/
mkdir -p $C/opt/agenteos
rsync -a --delete --chown=root:root $V2/node/ $C/opt/agenteos/node/
rsync -a --delete --chown=root:root $V2/nucleo/ $C/opt/agenteos/nucleo/
rsync -a --delete --chown=root:root $V2/opt-agenteos/llama/ $C/opt/agenteos/llama/
rsync -a --delete --chown=root:root $V2/opt-agenteos/whisper/ $C/opt/agenteos/whisper/
rsync -a --delete --chown=root:root $V/escritorio/ $C/opt/agenteos/escritorio/
mkdir -p $C/usr/share/agenteos/modelos $C/usr/share/agenteos/whisper $C/usr/share/agenteos/vozes
cp $V2/modelos/qwen2.5-0.5b-instruct-q4_k_m.gguf $C/usr/share/agenteos/modelos/
cp $V2/modelos/ggml-tiny.bin $C/usr/share/agenteos/whisper/
cp $V2/modelos/pt_BR-faber-medium.onnx $V2/modelos/pt_BR-faber-medium.onnx.json $C/usr/share/agenteos/vozes/
mkdir -p $C/usr/share/doc/agenteos/licencas
cp $V2/nucleo/lib/node_modules/openclaw/LICENSE $C/usr/share/doc/agenteos/licencas/OpenClaw-MIT.txt
[ -f $V/llama.cpp/LICENSE ] && cp $V/llama.cpp/LICENSE $C/usr/share/doc/agenteos/licencas/llama.cpp-MIT.txt || true
[ -f $V2/whisper.cpp/LICENSE ] && cp $V2/whisper.cpp/LICENSE $C/usr/share/doc/agenteos/licencas/whisper.cpp-MIT.txt || true
cp $V2/node/LICENSE $C/usr/share/doc/agenteos/licencas/Node.js-LICENSE.txt 2>/dev/null || true
cp $V/escritorio/LICENSE $C/usr/share/doc/agenteos/licencas/Pixel-Agents-MIT.txt
cp $V/escritorio/FORK-AGENTEOS.md $C/usr/share/doc/agenteos/licencas/Pixel-Agents-FORK-AGENTEOS.md
# versão
sed -i 's/0\.2/0.3/g' $C/etc/os-release 2>/dev/null || true
grep -rl "AGENTE/OS 0.2" $C/etc/lsb-release $C/etc/issue $C/etc/issue.net 2>/dev/null | xargs -r sed -i 's#AGENTE/OS 0.2#AGENTE/OS 0.3#g'
cp /etc/resolv.conf $C/etc/resolv.conf
for m in proc sys dev dev/pts; do mountpoint -q $C/$m || mount --bind /$m $C/$m; done
trap 'for m in dev/pts dev sys proc; do umount -l $C/$m 2>/dev/null || true; done' EXIT
chroot $C apt-get update
chroot $C env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends dconf-cli systemd-zram-generator python3-venv sudo mesa-utils xfce4-power-manager-plugins xdg-user-dirs xdotool jq
chroot $C apt-get clean
cp $B/lb/config/hooks/normal/9500-agenteos.hook.chroot $C/tmp/h.sh
chroot $C sh /tmp/h.sh; rm -f $C/tmp/h.sh
chmod 755 $C/usr/lib/agenteos/montador-root $C/usr/lib/agenteos/verificar-instalador $C/usr/lib/agenteos/*.py $C/usr/lib/agenteos/*.sh
find $C/opt/agenteos/py -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
find $C/usr/lib/agenteos -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
echo INTEGRAR_OK
