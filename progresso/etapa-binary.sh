#!/bin/sh
# Adaptado para o repositório (caminhos relativos).
# AGENTE/OS 0.3 — gera a ISO a partir do chroot integrado. Uso: sudo progresso/etapa-binary.sh (log: logs/binary.log)
# Limpa restos de execuções anteriores (um binary/ esquecido dentro do chroot dobra o tamanho da ISO).
cd "$(dirname "$0")/../lb"
mkdir -p ../logs
exec >> ../logs/binary.log 2>&1
echo "== $(date) lb binary"
lb clean --binary; rm -rf binary chroot/binary chroot/binary.tmp *.iso
find chroot -xdev -name "*box-store-snap*" -delete 2>/dev/null
lb binary && echo BINARY_OK || echo BINARY_FALHOU
ls -la *.iso
