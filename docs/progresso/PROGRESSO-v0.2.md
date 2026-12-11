# PROGRESSO — AGENTE/OS 0.2 (atualizado a cada etapa)
Ver também progresso/NOTAS.md.
- [x] vendor: Node 26, OpenClaw 2026.11.7 (fork-nucleo.sh), llama.cpp 9fba51d, whisper.cpp 96ec4d9, Piper 1.8.0, modelos
- [x] testes no host: modo rápido, Piper→whisper, gateway + plugin, agente c/ Qwen3-4B criou evento na agenda, navegador agêntico por CDP abriu example.com
- [x] lb chroot + progresso/etapa-integrar.sh + progresso/etapa-binary.sh → lb/agenteos-amd64.hybrid.iso (2.659.340.288 B, 20:10)
- [x] correção: sudo faltava (Calamares não abria no live) → incluído, ISO refeita 20:10
- [ ] QEMU: live → Calamares → instalação → reboot → OOBE → desktop/dock/Finder/barra/dashboards/modelos/navegadores/pixel/perfis
- [ ] docx + pptx, split ISO, tar fonte, upload Drive
- [x] QEMU live: GRUB, sessão de instalação, Calamares (bem-vindo→usuários→resumo→instalando) — capturas 01–09
- BUG achado: picom backend glx CONGELA a tela em VM/llvmpipe (Calamares parecia travado). Matar picom resolveu. Corrigir: detectar VM/llvmpipe → xrender/sem picom.
- BUG: live abre no tty2 em vez do tty7 (X). Corrigir com chvt 7.
- Nota: VGA std + truque de VT dá frames velhos; usar screendump direto.
- [x] ISO refeita 20:34 (2.661.855.232 B): compositor.sh (xrender em VM), pos-instalacao.sh (shellprocess sem $vars), calamares removido no alvo, chvt 7 no live, mesa-utils
- [x] Instalação completa pelo Calamares no QEMU (capturas 03–10) — 20:43

## 20:51 — OOBE completo no QEMU (instalado em disco)
- Capturas 16-21: voz, perfis (Produtividade), contas nuvem, privacidade, resumo, preparando.
- concluir: config salva, Núcleo configurado, LLM local iniciado, Núcleo iniciado, agendador sincronizado, download do modelo iniciado (Qwen2.5 1.5B), perfil produtividade na fila.

## 20:53 — correções aplicadas na árvore (agenteosd bind fallback + PYTHONUNBUFFERED; remoção picom.desktop/agenteos-widgets.desktop; /etc/debian_chroot; app.js retry). Rebuild da ISO em background (logs/rebuild-v02b.log). ISO testada copiada em iso-testada/agenteos-v0.2-build2034.iso

## 20:58 — QEMU: desktop (23), Finder (24), barra do chacoalhar (25-27: resposta do LLM local, recorte+OCR). BUG achado e corrigido: barra abria invisível (faltava show_all) — corrigido na árvore e aplicado à mão na VM. BUG: plugin power-manager ausente no painel (pacote adicionado).

## 21:00 — mais correções na árvore (achadas no QEMU)
- Núcleo NÃO subia no sistema instalado: Debian 13 usa umask 002 → ~/.agenteos/nucleo gravável pelo grupo → OpenClaw recusa ("No safe OpenClaw temp root"). Correção: nucleo-servico.sh faz umask 077 + chmod 700; agenteosd cria NUCLEO_DIR com 0700. Sem isso o modo Agente caía para o LLM rápido (captura 42 mostra a queda).
- xdg-user-dirs (pastas do home vazias no Finder) e xfce4-power-manager-plugins adicionados; sessao.sh roda xdg-user-dirs-update; pos-instalacao remove calamares-desktop-icon do autostart.
- O rebuild das 20:53 foi interrompido por mim para incluir essas correções (chroot restaurado de chroot/chroot).
## 21:03 — rebuild v02c iniciado em background (logs/rebuild-v02c.log, logs/integrar.log, logs/binary.log)

## 21:08 — ISO FINAL (rebuild v02c) pronta: lb/agenteos-amd64.hybrid.iso, 2.632.495.104 B
- Verificado dentro do squashfs: nucleo-servico.sh com umask/chmod, chacoalhar.py com show_all, xdg-user-dirs, plugin power-manager, sem picom/agenteos-widgets no autostart.
- Teste completo no QEMU foi feito com a build 20:34 (iso-testada/) + correções aplicadas à mão na VM (barra, umask do Núcleo). Núcleo no ar após correção (captura 43).
- Capturas 44 (Chromium, internet real), 45 (navegador agêntico CDP).

## 21:09 — capturas 46-50 (Núcleo respondeu em 20,8 s mas o Qwen2.5-1.5B NÃO chamou a ferramenta: agenda vazia — alucinação documentada; config voz/chacoalhar/sistema). ISO final dividida em entrega/iso (95 MB) + sha256.

## 21:11 — Drive: pasta AGENTE-OS v0.2 = [id do Drive omitido]; subpasta ISO em partes = [id do Drive omitido]. ENVIADAS: 27 partes (part00-26) + COMO-JUNTAR.txt + SHA256SUMS-partes.txt + .sha256. Falta: tar fonte, docx, pptx.
## 21:12 — tar da fonte enviado ([id do Drive omitido]). Boot live da ISO FINAL em VM2 (qmp2.sock) para checagem.
## 21:12 — ISO FINAL bootou em live (VM2 sem disco) e abriu o Calamares sozinho (captura 51; erro de disco é esperado, VM2 não tinha disco). Instalação completa foi testada com a build 20:34.
## 21:15 — docx enviado ([id do Drive omitido]) + Google Doc ([id do Drive omitido]). Falta: pptx.
## 21:15 — pptx ([id do Drive omitido]) + Google Slides ([id do Drive omitido]) enviados.
## 21:15 — zip das capturas enviado. ENTREGA COMPLETA no Drive.
