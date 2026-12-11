# AGENTE/OS 0.1 — resumo da ISO

Distribuição Linux "agêntica" baseada em **Debian 13 (trixie)**, com visual inspirado no **Nothing OS**: preto e branco, fonte de pontos (dot-matrix), widgets redondos e **vermelho só como acento**. Live (roda direto do pendrive/VM) e instalável (Calamares).

| Arquivo | O que é |
|---|---|
| `agenteos-0.1-amd64.iso` | imagem híbrida (DVD/USB), BIOS + UEFI, 1.355.614.208 bytes (~1,36 GB) |
| `agenteos-0.1-amd64.iso.sha256` | soma de verificação |
| `agenteos-0.1-build.tar.gz` | configuração do live-build + temas + scripts + geradores (sem chroot/cache/binários) |
| `screens/` | capturas reais do teste em QEMU |

> **No Google Drive a ISO está dividida em 14 partes** (pasta `iso-partes`), porque o envio aceita no máximo 100 MB por arquivo. Baixe todas as partes e junte com `cat agenteos-0.1-amd64.iso.part* > agenteos-0.1-amd64.iso` (Linux/macOS) ou `copy /b part00+part01+…+part13` (Windows). As instruções completas estão em `COMO-JUNTAR-A-ISO.txt`. Depois confira o SHA-256 abaixo.

**SHA-256:** `09c3f1ffa0613f7fecb9b20d1033f9ca9cdd594a9064ece12909c86f4b64bc75`

Para conferir: `sha256sum -c agenteos-0.1-amd64.iso.sha256` (Linux/macOS: `shasum -a 256 agenteos-0.1-amd64.iso`; Windows: `Get-FileHash agenteos-0.1-amd64.iso`).

---

## 1. O que vem na ISO

### Visual Nothing OS em tudo
- **GRUB** com tema próprio: fundo preto pontilhado, título "AGENTE/OS" em pontos, seleção em pílula branca, anel de pontos com um ponto vermelho. Vale para o live e para o sistema instalado.
- **Plymouth** (tela de boot): logo do agente, "AGENTE/OS" e um anel de 16 pontos girando, com a "cabeça" vermelha.
- **LightDM** (tela de login) com papel de parede e cores do tema.
- **Tema GTK "AgenteOS"** (monocromático sobre o Adwaita escuro; apps GTK4/libadwaita também em escuro), **tema de janelas xfwm4** com botões redondos (fechar fica vermelho no hover), **ícones "AgenteOS-Dots"** (selos redondos com glifos de pontos), **cursor DMZ-Black**.
- **Fontes (todas OFL):** Doto (dot-matrix), Geist e Geist Mono, Press Start 2P. As fontes proprietárias do Nothing **não** foram usadas.
- **Instalador Calamares** com branding próprio (barra lateral preta e branca, tela de boas-vindas em pontos, slideshow QML de 5 slides durante a instalação).
- Desktop **XFCE 4.20**: barra superior (menu "AGENTE/OS", janelas, relógio em Geist Mono, bandeja, volume, energia, notificações) e **dock inferior** com os apps do dia a dia.

### Agente: nome e logo
- No **primeiro login** (live ou instalado) abre o assistente de boas-vindas: você dá o **nome do agente**, escolhe **1 de 6 logos** de pontos (Órbita, Faísca, Rosto, Onda de voz, Nós, Olho) e a voz.
- Tudo pode ser trocado depois na **Central do Agente** (ícone no dock, ou `agenteos-central`) e pelo terminal: `agenteos-agente nome "Jarvis"`, `agenteos-agente logo 3-rosto`.
- Observação: o nome/logo é pedido no **primeiro login**, logo depois da instalação, e não numa tela dentro do Calamares. Assim o mesmo fluxo vale no live e no instalado.

### IA local: baixável, nada embutido
- **Nenhum modelo vem na ISO.** O daemon `agenteos-agentd` (serviço systemd de usuário) roda desde o início e publica o estado ("sem modelo — baixe na Central").
- **Baixar agente:** pela Central (página "Modelo") ou `agenteos-baixar-agente --listar` e depois `agenteos-baixar-agente qwen2.5-1.5b`. O catálogo tem 6 modelos GGUF abertos (Qwen2.5 0.5B/1.5B/3B, Llama 3.2 3B, Gemma 2 2B, Phi-3.5 mini). O script baixa o **llama.cpp** oficial (release do GitHub) e o GGUF, e o daemon sobe o `llama-server` em `127.0.0.1:8088`.
- Perguntar ao agente: `agenteos-agente perguntar "..."`.
- **Ajuste fino no próprio sistema:** `agenteos-finetune plano | preparar | treinar` (LoRA com transformers/peft/trl). O ambiente Python e os pesos base só são baixados quando você manda preparar. Há um timer systemd opcional (`agenteos-finetune.timer`, **desligado** por padrão). A memória de conversas usada no treino é **opt-in**.
- Testado no ambiente de build: download do Qwen2.5 0.5B + llama.cpp e resposta real do modelo. Os arquivos do teste não foram para a ISO.

### Voz (texto para fala)
- O serviço `agenteos-voz-setup` roda **no primeiro boot com internet**: baixa o **Piper** (`piper-tts` 1.8.0 num venv) e a voz pt-BR padrão (Faber). Se falhar, tenta de novo a cada 90 s. Enquanto isso, o fallback é o `espeak-ng`.
- Escolha de voz: na Central (página "Voz") ou `agenteos-voz listar | definir <voz> | testar | falar "texto"`. Vozes: faber, cadu, jeff, edresson (pt-BR).
- **Verificado na VM:** a voz Faber ficou "pronta" sozinha depois do boot (ver screens/09).

### Apps do dia a dia
Agenda (GNOME Calendar), Arquivos (Thunar) e armazenamento (Discos, Baobab), Wi-Fi (NetworkManager + applet), volume (PipeWire + pavucontrol), brilho (brightnessctl), bateria (UPower + gerenciador de energia), Bluetooth (BlueZ + Blueman), Clima (GNOME Weather), Música (Rhythmbox), notificações (xfce4-notifyd), navegador (Firefox ESR em pt-BR), PDF (Evince), editor (Mousepad), imagens, compactador, calculadora e terminal.

**Widgets no desktop** (Conky + Lua/cairo, no estilo do mockup): relógio em pontos, agenda do dia, clima (Open-Meteo, cidade configurável; padrão Varginha), armazenamento, bateria, rede, volume, brilho, estado do agente e da voz.

### Modo telemetria avançada (opcional, desligado por padrão)
Painel técnico em pontos com CPU, RAM, GPU, temperatura, disco, rede, bateria, estado da IA e relógio. Para ligar ou desligar: Central do Agente, item "Telemetria" do menu, ou `agenteos-telemetria on|off|toggle`.

### Locale
Tudo em **pt_BR.UTF-8**, teclado **ABNT2**, fuso **America/Sao_Paulo**.

---

## 2. Como testar numa VM

**Usuário do modo live:** `agente`, senha **`live`**. O login é automático; a senha só é pedida se você bloquear a tela ou usar `sudo`.

### VirtualBox (7.x)
1. Nova VM: tipo Linux, versão **Debian (64-bit)**.
2. Memória **4096 MB** (mínimo 2048), **2 CPUs ou mais**, disco **25 GB ou mais** (VDI dinâmico).
3. Tela: controladora **VMSVGA**, 64–128 MB de vídeo. A aceleração 3D pode ficar desligada.
4. Armazenamento: coloque a `agenteos-0.1-amd64.iso` no drive óptico.
5. **BIOS ou UEFI:** o boot em BIOS (padrão) foi o testado. Para UEFI, marque "Habilitar EFI" em Sistema; a ISO tem GRUB EFI, mas esse modo **não foi testado**.
6. No menu do GRUB:
   - **Experimentar o AGENTE/OS (live)** abre o desktop.
   - **Instalar o AGENTE/OS** sobe o live e já abre o instalador.
   - **Modo seguro (vídeo básico)** serve se a tela ficar preta.
7. Depois de instalar, remova a ISO do drive antes de reiniciar.

### QEMU/KVM (Linux)
```sh
qemu-img create -f qcow2 agenteos.qcow2 30G
qemu-system-x86_64 -enable-kvm -m 4096 -smp 2 -cpu host \
  -cdrom agenteos-0.1-amd64.iso -drive file=agenteos.qcow2,if=virtio -boot d \
  -device VGA,xres=1280,yres=800 -usb -device usb-tablet \
  -netdev user,id=n0 -device virtio-net,netdev=n0
# UEFI (não testado): acrescente  -bios /usr/share/ovmf/OVMF.fd
# Depois de instalar: rode sem -cdrom e com -boot c
```
GNOME Boxes e virt-manager também funcionam: basta apontar para a ISO, escolher Debian 13 e dar 4 GB de RAM.

### Pendrive (máquina real)
- **Linux:** `sudo dd if=agenteos-0.1-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync` (troque `sdX` pelo pendrive; **apaga tudo** nele).
- **Windows/macOS:** balenaEtcher ou Rufus (no Rufus, use o modo "DD").
- **Ventoy:** basta copiar a ISO para o pendrive.

---

## 3. O que foi verificado de verdade (QEMU, BIOS, 1280×800)

Observação: as capturas 02, 03, 05, 08-central, 09 e 10 vêm de builds intermediários da mesma configuração, feitos no mesmo dia; as de 11 a 16 são desta ISO final.

| Captura (screens/) | Resultado |
|---|---|
| 01-grub-menu-bios-qemu | GRUB temático, menu em pt-BR |
| 02-boot-plymouth-qemu | Plymouth com o anel de pontos |
| 03-login-lightdm-qemu | greeter temático (tirada num build anterior, quando o autologin ainda falhava; o autologin foi corrigido) |
| 04 / 04b / 04c | assistente de boas-vindas: nome "Jarvis", logo "Rosto", concluído |
| 05a-desktop-widgets-dia-a-dia | desktop com widgets, com nome e logo aplicados e clima real (Open-Meteo) |
| 05-desktop-widgets-modo-avancado | painel de telemetria avançada (num build anterior ele aparecia ligado por engano; corrigido, agora vem desligado) |
| 06 / 07 / 08-instalador-* | Calamares com branding: boas-vindas, resumo, instalação com slideshow |
| 08-central / 09-central / 10-central | Central do Agente: nome/logo, voz Piper baixada automaticamente, página de modelo |
| 00-logos-do-agente | os 6 logos |
| 11-instalador-concluido | instalação **concluída** ("Tudo pronto.") |
| 12-instalado-grub | GRUB temático do sistema **instalado** |
| 13-instalado-plymouth | Plymouth no sistema instalado |
| 14-instalado-login-lightdm | tela de login temática do sistema instalado |
| 15-instalado-primeiro-login-boasvindas | assistente de boas-vindas no primeiro login do usuário criado |
| 16-instalado-desktop-widgets | desktop instalado com o agente "Sexta" e o logo Olho, 20,3 GB livres, clima real, dock sem o atalho "Instalar" |
| 99-teste-widgets-conky-xvfb | render dos widgets fora da VM (Xvfb), só como referência |
| teste-voz-piper-faber.wav | síntese real com o Piper (voz Faber) |

**Instalação completa no disco:** **funcionou** com esta ISO (sha256 acima). Fluxo testado: GRUB "Instalar", Calamares, "Formatar o disco" (30 GB, ext4 + swap, MBR/BIOS), usuário `renan`, instalação até "Tudo pronto.", reboot pelo disco, GRUB e Plymouth do sistema instalado, login no LightDM, assistente de boas-vindas (nome "Sexta", logo Olho) e desktop com widgets. Num build anterior a instalação falhava no passo de remoção dos pacotes do live; isso foi corrigido antes desta ISO.

---

## 4. Limitações conhecidas

- **UEFI e Secure Boot não foram testados**, nem a instalação em modo UEFI (GPT/ESP). O GRUB EFI, o shim e o grub assinado estão na ISO, mas só o boot BIOS foi verificado.
- **Defeitos visuais no Calamares:**
  - o mapa de fuso horário e a barra de partições têm cores, porque são imagens internas do Calamares;
  - as legendas da barra de partições ficam escuras sobre fundo escuro;
  - o resumo mostra "Configure timezone para 1" e "modelo teclado... para 1" (texto da tradução do Calamares);
  - o modelo de teclado aparece como "Generic 105-key", mas o layout ABNT2 está certo.
- **Nome e logo do agente** são definidos no primeiro login, não numa tela do próprio Calamares.
- No assistente de boas-vindas, o botão "Voltar" continua ativo na última página.
- **Os atalhos Super+Espaço (Central) e Super+T (telemetria) não ficaram registrados na ISO.** Conferi o XML de atalhos dentro da imagem e eles não estão lá; o assistente e o widget mesmo assim citam "Super+Espaço". Por enquanto, a Central abre pelo dock e pelo menu. A correção (as duas entradas no `xfce4-keyboard-shortcuts.xml`) já está no pacote de build, mas **a ISO não foi refeita**. Na ISO atual dá para criar o atalho em Configurações → Teclado → Atalhos de aplicativos.
- Sem internet, a voz fica no espeak-ng (robótico) até o Piper baixar. O Piper (piper1-gpl) é GPL-3.
- **Modelos de IA:** a CPU fica lenta com modelos de 3B ou mais. Cada modelo tem sua licença (Qwen 3B tem licença própria; Llama e Gemma exigem aceitar os termos). O **ajuste fino** está pronto, mas não foi executado na VM: em CPU é muito lento, e o recomendado é GPU com 8 GB ou mais.
- O clima usa o Open-Meteo (gratuito para uso não comercial).
- Na VM, volume aparece 0 (sem placa de som emulada) e brilho "n/d" (sem backlight). Em notebook real esses dois devem funcionar.
- A ISO inclui firmware non-free (Wi-Fi Intel/Realtek/Atheros, áudio SOF, AMD), para funcionar em notebooks reais.
- Base Debian: `ID=debian` foi mantido em `/etc/os-release` por compatibilidade; só o nome exibido é AGENTE/OS.
- **Sobre o pacote de build:** a árvore original `build/` se perdeu num reinício da máquina de build **depois** que a ISO já estava pronta. O `agenteos-0.1-build.tar.gz` foi remontado assim:
  - os temas, scripts, configs do Calamares, unidades systemd, widgets, ícones e fontes foram **extraídos da própria ISO**, ou seja, são idênticos aos usados;
  - o tema e o menu do GRUB também vêm da ISO (o `grub.cfg` foi convertido de volta para modelo do live-build);
  - a lista de pacotes foi conferida contra os pacotes realmente instalados na ISO (lista completa incluída);
  - o `auto_config.sh` e o hook `0500-agenteos.hook.chroot` foram **reconstruídos** a partir dos parâmetros registrados. Devem gerar uma ISO equivalente, mas esse rebuild não foi testado.

---

## 5. Como reconstruir

```sh
sudo apt install live-build
tar xzf agenteos-0.1-build.tar.gz && cd agenteos-0.1-build/build
sh auto_config.sh        # se o apt do host não tiver problema com HTTPS, tire a linha --apt-http-proxy
sudo lb build            # 20–40 min; gera agenteos-amd64.hybrid.iso
```
- `tools/gen_assets.py` regenera todos os visuais (logos, ícones, GRUB, Plymouth, Calamares, papéis de parede). Depende de `fonte/glyphs.py` e `fonte/fonts/`.
- `tools/make_static_fonts.py` gera as fontes estáticas.
- `tools/aptproxy.py` é um proxy http→https local, usado porque o apt da máquina de build falhava no TLS.
- `tools/qmp.py` controla a VM headless (capturas e teclado) nos testes.
