# Como construir a ISO do AGENTE/OS 0.3

A ISO é gerada com o [live-build](https://wiki.debian.org/DebianLive) sobre o **Debian 13 (trixie)**.
O caminho descrito aqui reproduz o processo usado no desenvolvimento, mas **ainda não foi reexecutado a partir
deste repositório**: os scripts originais usavam caminhos fixos da máquina de desenvolvimento e foram adaptados
para caminhos relativos à raiz do clone.

## Requisitos

- Debian 13 (ou uma VM/contêiner com ele), amd64, com acesso root (`sudo`).
- Cerca de 30 GB livres em disco e internet.
- Pacotes: `live-build squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin mtools dosfstools git cmake build-essential curl patchelf python3-venv rsync`.

```sh
sudo apt update
sudo apt install -y live-build squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin mtools dosfstools \
  git cmake build-essential curl patchelf python3-venv rsync
git clone https://github.com/renan-dias/agente-os.git
cd agente-os
```

## 1. Componentes de terceiros (`vendor/`)

Node.js, OpenClaw (Núcleo), llama.cpp, whisper.cpp, Piper e os modelos incluídos não ficam no repositório.
O script abaixo baixa e compila tudo em `vendor/`:

```sh
bash ferramentas/vendor-scripts/buscar-e-compilar-vendor.sh
```

Depois, recrie o **Escritório** (fork do Pixel Agents) seguindo [vendor/pixel-agents/README.md](../vendor/pixel-agents/README.md).

Ao final, `vendor/` deve conter: `node/`, `nucleo/`, `opt-agenteos/llama/`, `opt-agenteos/whisper/`, `modelos/`
(Qwen2.5-0.5B, whisper tiny, voz pt_BR-faber) e `escritorio/`.

## 2. Sistema base (live-build)

```sh
cd lb
sh auto_config.sh          # parâmetros do lb config (Debian 13, amd64, GRUB BIOS + UEFI, ISO híbrida)
sudo lb bootstrap          # sistema base
sudo lb chroot             # instala os pacotes de config/package-lists
cd ..
```

`lb config` recria os links simbólicos padrão dos hooks do live-build; o hook próprio do projeto é
`lb/config/hooks/normal/9500-agenteos.hook.chroot`.

## 3. Integração e geração da ISO

```sh
sudo progresso/etapa-integrar.sh   # copia a configuração, os componentes e roda o hook (log: logs/integrar.log)
sudo progresso/etapa-binary.sh     # gera lb/agenteos-amd64.hybrid.iso (log: logs/binary.log)
# ou os dois de uma vez:
sudo progresso/etapa-iso.sh
```

A ISO final da v0.3 tem cerca de 2,6 GB. SHA-256 da ISO final gerada no desenvolvimento:
`6e3bb4199567ec801138dc62c24d2589dcdacda184cf06a0b3c5a712ab3f993f`.

## 4. Testar em máquina virtual

Recomendado: QEMU/KVM com 8 GB de RAM, 4 CPUs, 40 GB de disco e internet no primeiro boot
(o modelo de código é baixado lá; com menos de 5,5 GB de RAM o sistema usa o modelo de código de 0,5B).

```sh
qemu-img create -f qcow2 agenteos.qcow2 40G
qemu-system-x86_64 -enable-kvm -m 8G -smp 4 -drive file=agenteos.qcow2,if=virtio \
  -cdrom lb/agenteos-amd64.hybrid.iso -boot d
```

O sistema ainda **não foi testado em hardware real**. Use uma VM por enquanto.

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `lb/auto_config.sh` | parâmetros do `lb config` |
| `lb/config/package-lists/` | pacotes Debian da ISO |
| `lb/config/includes.chroot_after_packages/` | o sistema AGENTE/OS: serviços Python, interface web, unidades systemd, temas, ícones, instalador Calamares, scripts |
| `lb/config/hooks/normal/9500-agenteos.hook.chroot` | configuração final do chroot (locale pt-BR, Plymouth, serviços, Piper) |
| `lb/config/bootloaders/` | tema do GRUB |
| `progresso/` | scripts de integração e geração da ISO |
| `ferramentas/` | scripts para baixar/compilar componentes de terceiros e o fork do Núcleo |
| `ferramentas-v02/` | geradores de assets, documentos e ferramentas de teste das versões anteriores |
