<div align="center">

# AGENTE/OS

### Um Linux que trabalha com você.

Distribuição Linux baseada no Debian 13, feita para **agentes de IA**: um time de agentes dentro do sistema,
modelos locais e privados, widgets criados por IA e uma "gangorra" baseada em cgroups que impede a IA de travar o computador.

[![Versão](https://img.shields.io/badge/vers%C3%A3o-0.3-e8302a)](docs/progresso/PROGRESSO-v0.3.md)
[![Base](https://img.shields.io/badge/base-Debian%2013-a80030?logo=debian&logoColor=white)](https://www.debian.org/)
[![Desktop](https://img.shields.io/badge/desktop-XFCE%204.20-2284f2)](https://xfce.org/)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-2ea44f)](LICENSE)
[![Site](https://img.shields.io/badge/site-agenteos--linux.vercel.app-000000)](https://agenteos-linux.vercel.app)
[![Status](https://img.shields.io/badge/status-prot%C3%B3tipo%20testado%20em%20VM-orange)](#status-e-roadmap)
[![Release](https://img.shields.io/github/v/release/renan-dias/agente-os?include_prereleases&label=release&color=e8302a)](https://github.com/renan-dias/agente-os/releases)

**[Site do projeto](https://agenteos-linux.vercel.app)** · [Como construir](docs/CONSTRUIR.md) · [Como contribuir](CONTRIBUTING.md) · [Licenças de terceiros](lb/config/includes.chroot_after_packages/usr/share/doc/agenteos/CREDITOS.md)

<img src="docs/capturas/v0.3/12-boot-pronto-widgets.webp" alt="Área de trabalho do AGENTE/OS 0.3 com widgets em pontos e dock" width="880">

<sub>Captura real da v0.3, tirada na máquina virtual de teste.</sub>

</div>

---

## O que é

Hoje, usar IA no Linux costuma significar instalar várias ferramentas soltas, configurar tudo à mão e torcer para o
modelo não consumir a máquina inteira. O AGENTE/OS parte de outra ideia: **o sistema operacional é o lugar onde os agentes moram**.

Você instala o Linux com um instalador comum, reinicia e, no primeiro boot, conversa com o sistema sobre o que faz.
Ele monta o time de agentes, instala as ferramentas do seu perfil e deixa tudo pronto no boot seguinte.

O projeto é pesquisa aplicada, de código aberto e também pedagógico: cada módulo pode virar projeto integrador
para turmas de cursos técnicos.

## Capturas

| Primeiro boot agêntico | Escritório dos agentes |
|---|---|
| <img src="docs/capturas/v0.3/07-primeiro-boot-ia-cerebro.webp" alt="Primeiro boot: escolha de onde o agente pensa"> | <img src="docs/capturas/v0.3/24-gerenciador-escritorio-pixel-agents.webp" alt="Gerenciador de tarefas com o Escritório em pixel art"> |
| **"Estamos trabalhando"** | **Widgets gerados por IA** |
| <img src="docs/capturas/v0.3/11-trava-estamos-trabalhando.webp" alt="Tela de bloqueio durante a montagem do sistema"> | <img src="docs/capturas/v0.3/18-widgets-gerados-coder.webp" alt="Widgets gerados pelo modelo de código local"> |
| **Gangorra de desempenho** | **Modo de nós** |
| <img src="docs/capturas/v0.3/19-gangorra-pagina.webp" alt="Página da gangorra de desempenho"> | <img src="docs/capturas/v0.3/17-modo-nos-time.webp" alt="Modo de nós mostrando o trabalho dos agentes"> |
| **Núcleo no gerenciador de arquivos** | **Instalador Calamares** |
| <img src="docs/capturas/v0.3/23-finder-nucleo-avatar-sobre-thunar.webp" alt="Menu Núcleo no Thunar com o avatar do agente"> | <img src="docs/capturas/v0.3/01-live-calamares.webp" alt="Instalador Calamares com a identidade do AGENTE/OS"> |

Todas as capturas das versões 0.2 e 0.3 estão em [`docs/capturas/`](docs/capturas/).

## Recursos

Tudo o que está marcado como **construído** foi implementado e visto funcionando na máquina virtual de teste da v0.3
(ou da v0.2, quando indicado). As limitações conhecidas estão escritas ao lado.

### Construído na v0.3

| Recurso | O que faz | Observações |
|---|---|---|
| **Instalador separado** | O Linux é instalado pelo Calamares. Ao terminar, o instalador e os restos do modo live são removidos do sistema instalado. | A verificação automática confirmou a remoção. |
| **Primeiro boot agêntico** | Configuração em passos: dados do usuário, onde o agente pensa (modelo local, modelo maior baixado em segundo plano ou nuvem com chave de API) e o time de agentes. Com o perfil **Programador**, o *montador* instalou editor, git, Node e Python, baixou o modelo de código, criou o time e gerou os widgets. | O perfil "Hacking ético" aparece na tela de escolha, mas ainda não foi testado. |
| **"Estamos trabalhando"** | Durante a montagem, a tela fica bloqueada mostrando o progresso. | A instalação dos pacotes usa polkit sem pedir a senha de novo, só enquanto o primeiro boot está pendente. |
| **Escritório** | Gerenciador de tarefas reinventado: ao lado de CPU, memória, IA e gangorra, um escritório em pixel art mostra cada agente na sua mesa (Arquiteto, Back-end, Front-end, Núcleo, Escritor). | Fork do [Pixel Agents](https://github.com/pablodelucca/pixel-agents) (MIT), adaptado e traduzido para pt-BR. Na ISO testada os avatares apareciam "Ocioso"; a correção está na ISO final, mas ainda não foi revalidada na VM. |
| **Gangorra de desempenho** | A IA roda numa fatia própria do systemd (`agenteos-ia.slice`) com limites de CPU, memória e E/S via **cgroups v2**. Quanto mais você usa o computador, menos a IA pode usar. Reserva mínima: 25% da CPU e 1,6 GB de RAM (ajustável). | Na VM aplicou `CPUQuota=275%`, `MemoryHigh=2,9G`, `MemoryMax=6,7G` e `IOWeight=80`. O balanceamento de camadas na GPU ainda não foi exercitado (a VM não tinha GPU dedicada). |
| **Widgets criados por IA** | Você descreve o que quer ("um gráfico da memória RAM") e o Qwen2.5-Coder local transforma o pedido numa **especificação JSON validada**, nunca em código executável. Um motor GTK desenha o widget na área de trabalho. | Cerca de 15 s por widget. O modelo de 1,5B acertou 5 de 5 pedidos nos testes; o de 0,5B errou 4 de 5, por isso o 1,5B é o padrão (precisa de 5,5 GB de RAM ou mais). |
| **Núcleo no gerenciador de arquivos** | Menu **Núcleo** no Thunar: explicar ou resumir um arquivo; o resultado é salvo ao lado (`arquivo.explicar.md`), com notificação e o avatar do Núcleo sobre a janela. Também funciona pela linha de comando. | |
| **Modo de nós** | Cada comando e cada passo de um agente vira um nó na tela, em colunas por agente, ao vivo. Texto por baixo, visual por cima. | |
| **Avatar sobre a janela** | O agente aparece com um avatar sobre a janela em que está agindo. | |

### Herdado das versões 0.1 e 0.2

- **Cérebro local ou nuvem**: modelo Qwen2.5 local incluído na ISO; modelos maiores baixados à parte; nuvem opcional (OpenAI, Anthropic, Gemini, OpenRouter) com a sua chave de API.
- **Núcleo**: fork do [OpenClaw](https://github.com/openclaw/openclaw) (MIT) que orquestra os agentes. O modo agente completo pede modelos de 4B ou mais.
- **Voz**: fala e escuta locais com Piper e whisper.cpp (testadas no computador de desenvolvimento).
- **Barra do "chacoalhar"**: chacoalhe o mouse e uma barra abre para perguntar ao LLM local ou recortar a tela com OCR (testada na VM da v0.2).
- **Navegador agêntico**: um agente controlou o Chromium por CDP e abriu uma página (teste no computador de desenvolvimento).
- **Visual próprio**: monocromático com vermelho só como acento, fonte de pontos, GRUB, Plymouth e tela de login temáticos, dock e Central do Agente. Inspirado no Nothing OS, sem usar fontes proprietárias.
- **Ajuste fino (LoRA)** do agente, opt-in (`agenteos-finetune`), ainda não executado na VM.

## Arquitetura

```
┌──────────────────────────────────────────────────────────────┐
│ Interface                                                    │
│  XFCE + dock · widgets em pontos · Central do Agente (web)   │
│  Escritório (fork do Pixel Agents) · menu Núcleo no Thunar   │
│  barra do chacoalhar · avatar sobre a janela                 │
├──────────────────────────────────────────────────────────────┤
│ Serviços do AGENTE/OS                                        │
│  agenteosd (API local) · Núcleo (fork do OpenClaw)           │
│  agentes: Arquiteto, Back-end, Front-end, Escritor           │
│  montador (polkit) · motor de widgets · trava "trabalhando"  │
├──────────────────────────────────────────────────────────────┤
│ Modelos                                                      │
│  llama.cpp (local) · Qwen2.5 (conversa) · Qwen2.5-Coder      │
│  whisper.cpp + Piper (voz) · nuvem opcional (chave de API)   │
├──────────────────────────────────────────────────────────────┤
│ Base e kernel                                                │
│  Debian 13 · systemd · cgroups v2 (agenteos-ia.slice)        │
│  gangorra (daemon) · polkit                                  │
└──────────────────────────────────────────────────────────────┘
```

A IA não roda dentro do kernel. O kernel oferece os mecanismos (isolamento, limites, prioridades) e a inferência
acontece no espaço de usuário, dentro da fatia reservada. Se a IA falhar, o sistema continua utilizável como um Linux comum.

### Onde está o código

| Caminho | Conteúdo |
|---|---|
| [`lb/config/includes.chroot_after_packages/usr/lib/agenteos/`](lb/config/includes.chroot_after_packages/usr/lib/agenteos/) | Serviços e daemons: `agenteosd.py` (API local), `v03.py` (rotas da v0.3), `gangorra.py`, `widgets-motor.py`, `montador-root`, `trava-tela.py`, `avatar-overlay.py`, `chacoalhar.py` |
| [`.../usr/share/agenteos/web/`](lb/config/includes.chroot_after_packages/usr/share/agenteos/web/) | Central do Agente e telas da v0.3 (HTML/CSS/JS) |
| [`.../usr/lib/systemd/`](lb/config/includes.chroot_after_packages/usr/lib/systemd/) | Unidades e a fatia `agenteos-ia.slice` |
| [`.../usr/bin/`](lb/config/includes.chroot_after_packages/usr/bin/) | Comandos `agenteos-*` |
| [`.../etc/`](lb/config/includes.chroot_after_packages/etc/) | Calamares, XFCE, polkit, skel, temas |
| [`lb/config/`](lb/config/) | Configuração do live-build, listas de pacotes, hook e tema do GRUB |
| [`progresso/`](progresso/) | Scripts de integração e geração da ISO |
| [`ferramentas/`](ferramentas/) | Download/compilação dos componentes de terceiros e fork do Núcleo |
| [`vendor/pixel-agents/`](vendor/pixel-agents/) | Patch e licença do fork do Pixel Agents |
| [`site/`](site/) | Site de apresentação ([agenteos-linux.vercel.app](https://agenteos-linux.vercel.app)) |
| [`docs/`](docs/) | Planejamento, documentação das versões, registros de progresso e capturas |

## Download

A ISO da v0.3 (pré-release, versão de teste) está na página da release **[AGENTE/OS v0.3](https://github.com/renan-dias/agente-os/releases/tag/v0.3)**.
Como o GitHub limita cada arquivo de release a 2 GB, ela vem em **2 partes** (`agenteos-v0.3-amd64.iso.part1` e `.part2`), com `SHA256SUMS.txt` e `COMO-JUNTAR.txt`.

```sh
cat agenteos-v0.3-amd64.iso.part1 agenteos-v0.3-amd64.iso.part2 > agenteos-v0.3-amd64.iso
sha256sum agenteos-v0.3-amd64.iso   # 6e3bb4199567ec801138dc62c24d2589dcdacda184cf06a0b3c5a712ab3f993f
```

No Windows (Prompt de Comando): `copy /b agenteos-v0.3-amd64.iso.part1+agenteos-v0.3-amd64.iso.part2 agenteos-v0.3-amd64.iso`.
Recomendado para a VM: 8 GB de RAM, 4 CPUs, 40 GB de disco e internet no primeiro boot.

## Como construir a ISO

Resumo (detalhes em [docs/CONSTRUIR.md](docs/CONSTRUIR.md)):

```sh
sudo apt install -y live-build squashfs-tools xorriso git cmake build-essential curl patchelf python3-venv rsync
git clone https://github.com/renan-dias/agente-os.git && cd agente-os
bash ferramentas/vendor-scripts/buscar-e-compilar-vendor.sh   # Node, OpenClaw, llama.cpp, whisper.cpp, modelos
# recrie o Escritório: vendor/pixel-agents/README.md
cd lb && sh auto_config.sh && sudo lb bootstrap && sudo lb chroot && cd ..
sudo progresso/etapa-iso.sh                                  # gera lb/agenteos-amd64.hybrid.iso
```

Os componentes de terceiros (binários, modelos, builds) não estão no repositório; os scripts os baixam das fontes
originais. O processo ainda não foi reexecutado a partir deste repositório.

## Status e roadmap

**Versão atual: 0.3**, testada em máquina virtual (QEMU). Ainda **não testada em hardware real**.

| Versão | Entregas |
|---|---|
| v0.1 | ISO live e instalável (Debian 13, XFCE), visual próprio, Calamares com identidade, daemon de IA e modelos baixáveis. |
| v0.2 | Núcleo (fork do OpenClaw), Central de dashboards, configuração inicial, voz, barra do chacoalhar e navegador agêntico. Instalação completa testada em VM. |
| v0.3 | Instalador removido após instalar, primeiro boot agêntico com montador, gangorra com cgroups v2, widgets por IA, Escritório (fork do Pixel Agents), modo de nós e Núcleo no gerenciador de arquivos. |

**Pendente na v0.3**
- Refazer a instalação completa com a ISO final (as correções estão na imagem, mas o teste ponta a ponta usou a build anterior).
- Testar o perfil "Hacking ético".
- Revalidar na VM o estado dos agentes no Escritório.
- Testar em hardware real: Wi-Fi, GPU, som e microfone, além dos perfis Gráficos, IA e Gaming.
- Modo agente confiável: modelos de 0,5B a 1,5B só conversam e escrevem; chamar ferramentas pede 4B ou mais.

**Planejado** (estimativas, não promessas)
- Ferramentas por nível de permissão, com prévia, confirmação e snapshot antes de ações destrutivas.
- Aprendizado local opt-in: memória do usuário, RAG e LoRA incremental com portão de avaliação.
- Dual boot com Windows 11 (Secure Boot e BitLocker) e tema de boot.
- Escalonamento experimental com sched_ext.
- Piloto no laboratório de uma escola, com relatório de pesquisa.

## Como apoiar e contribuir

- **Dê uma estrela** no repositório e siga [renan-dias](https://github.com/renan-dias).
- **Teste em uma VM** e [abra uma issue](https://github.com/renan-dias/agente-os/issues) com o que travou, quebrou ou confundiu.
- **Contribua** com código, traduções ou documentação. Veja [CONTRIBUTING.md](CONTRIBUTING.md).
- **Divulgue** para quem curte Linux, IA ou ensino de tecnologia.
- **Acompanhe** as novidades no X: [@progidyoo](https://x.com/progidyoo).
- Formas de apoio financeiro, se houver, serão anunciadas no [site do projeto](https://agenteos-linux.vercel.app).

## Licença

O código do AGENTE/OS está sob a licença [MIT](LICENSE).

O sistema reúne projetos de terceiros, cada um com a sua licença: Debian 13 e seus pacotes, OpenClaw (MIT),
Node.js (MIT), llama.cpp e whisper.cpp (MIT), Piper (GPL-3.0-or-later), Pixel Agents (MIT), modelos Qwen2.5
(Apache-2.0) e as fontes Doto, Geist, Geist Mono e Press Start 2P (OFL-1.1). A lista completa está em
[`CREDITOS.md`](lb/config/includes.chroot_after_packages/usr/share/doc/agenteos/CREDITOS.md).
Os documentos de planejamento e apresentação em `docs/` são material do autor.

## Autor

**Renan Barbono** · PEB - Téc. Desenvolvimento de Sistemas · E. E. Deputado Domingos de Figueiredo, Varginha, MG

[GitHub · renan-dias](https://github.com/renan-dias) · [X · @progidyoo](https://x.com/progidyoo) · [Site do projeto](https://agenteos-linux.vercel.app)
