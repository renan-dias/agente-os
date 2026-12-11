#!/usr/bin/env python3
# AGENTE/OS 0.2 — documento técnico (.docx). Reaproveita lib_docx da v0.1 (mesma identidade).
import sys; sys.path.insert(0, "/workspace/distro-ia/fonte")
from lib_docx import *
from docx.shared import Cm
B = "/workspace/agenteos-v02"; CAP = B + "/capturas"
D = Doc(); d = D.d
fp = d.sections[0].footer.paragraphs[0]
fp.runs[0].text = "AGENTE/OS 0.2 — documentação técnica — página "

def fig(arq, leg, w=15.5):
    d.add_picture(f"{CAP}/{arq}", width=Cm(w)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    D.p(leg, 8.5, WD_ALIGN_PARAGRAPH.CENTER, RGBColor(0x60,0x60,0x60))

# ---------- capa ----------
for _ in range(5): d.add_paragraph()
D.p("DISTRIBUIÇÃO LINUX AGÊNTICA", 12, WD_ALIGN_PARAGRAPH.CENTER, ACCENT)
D.p("**AGENTE/OS 0.2**", 30, WD_ALIGN_PARAGRAPH.CENTER, DARK)
D.p("Instalador separado do sistema, agente nativo (fork do OpenClaw), voz, LLM local estilo LM Studio, navegador agêntico, chacoalhar o mouse, painéis e Pixel Agents nativo", 12.5, WD_ALIGN_PARAGRAPH.CENTER, RGBColor(0x44,0x50,0x5C))
for _ in range(3): d.add_paragraph()
D.p("Responsável: Renan Barbono — coordenação dos cursos técnicos, E. E. Deputado Domingos de Figueiredo (Industrial), Varginha/MG", 10.5, WD_ALIGN_PARAGRAPH.CENTER)
D.p("Versão 0.2 — 23 de novembro de 2026 — base Debian 13 (trixie), amd64", 10.5, WD_ALIGN_PARAGRAPH.CENTER)
for _ in range(3): d.add_paragraph()
D.callout("Como ler este documento.", "Tudo o que está em **Testado** foi executado de verdade (no computador de build ou numa máquina virtual QEMU/KVM) e tem captura de tela. O que não foi testado está marcado como **NÃO TESTADO**, e os problemas conhecidos estão na seção 9. As capturas são reais, da ISO instalada na VM (1280×800, sem aceleração 3D).", "EAF4F7", "0E5A6B")
D.pagebreak()
D.p("**Sumário**", 17, None, ACCENT); toc_anchor = D.p("", 2)

# ---------- 1 ----------
D.h("1. O que mudou da 0.1 para a 0.2", 1).paragraph_format.page_break_before = True
D.table(["Pedido", "Como ficou na 0.2"], [
 ["Instalador separado do sistema", "O pendrive (live) abre uma **sessão de instalação** própria: fundo do AGENTE/OS + barra (Instalar, Rede e Wi‑Fi, Terminal, Reiniciar, Desligar) e o Calamares abre sozinho. Nada do agente roda no live. No fim, um passo do Calamares (pos-instalacao.sh) apaga do sistema instalado a sessão do instalador, o Calamares e o autologin."],
 ["Configuração agêntica depois", "No **primeiro login** do sistema instalado abre o assistente (OOBE) em tela cheia: nome e personalidade do agente, logo, cérebro (local / baixar maior / nuvem), voz, perfis de pacotes, contas de nuvem, privacidade, resumo e 'Preparando'."],
 ["Agente nativo tipo 'openbot', fork", "**Núcleo** = fork do **OpenClaw 2026.11.7 (MIT)**, enxugado e com a marca do AGENTE/OS, rodando como serviço systemd do usuário, configurado pelo OOBE. Plugin próprio 'agenteos' dá ao agente ferramentas do sistema (tela, mouse/teclado, falar, agenda, rotinas) e o navegador por CDP."],
 ["Voz, escrita, LLM local", "Piper 1.8 (voz pt‑BR), whisper.cpp (ouvir), llama.cpp (llama-server com API OpenAI) com Qwen2.5 0.5B incluso."],
 ["Como o LM Studio", "App **Modelos**: meus modelos, descobrir (busca no Hugging Face + recomendados para o hardware), downloads com progresso, nuvem (OpenAI, Anthropic, Gemini, OpenRouter) e chat de teste (rápido ou agente)."],
 ["Navegador nativo sem Firefox + agêntico", "**Chromium** é o navegador padrão. O **Navegador agêntico** é um Chromium com perfil separado e CDP em 127.0.0.1:9222, controlado pelo Núcleo."],
 ["Mouse/teclado pelo agente", "xdotool + python-xlib (ferramenta agenteos_mouse_teclado)."],
 ["Chacoalhar o mouse", "Detector lê o ponteiro 60×/s; 4 inversões rápidas abrem a **barra** (ou Super+Espaço): perguntar, recortar área (maim + Tesseract OCR), capturar bloco sob o cursor, tela inteira, modo rápido ou agente, copiar, falar, inserir na janela."],
 ["Painéis", "Central com Início, Agentes, Pixel Agents, Tarefas (cron), Agenda, Rotinas, Aprendizado, Modelos, Navegadores, Configurações e Perfis."],
 ["Aprender com o uso", "Aprendiz registra apps em foco (e, opcional, comandos) num SQLite local e sugere rotinas."],
 ["Nothing OS + macOS", "Matriz de pontos (Doto), preto/branco/vermelho; dock Plank, Finder (Thunar), barra superior, widgets; picom com blur em hardware real."],
 ["Perfis que instalam pacotes", "Gráficos, IA, Produtividade, Gaming: pacotes Debian e ajustes (perfil-instalar via pkexec)."],
 ["Pixel Agents nativo", "Escritório em pixel art desenhado em canvas; cada agente (Núcleo, Escritor, Navegador, Olho, Mãos, Voz, Ouvido, Agendador, Aprendiz) anda e trabalha conforme os eventos reais do agenteosd."],
], [4.5, 11.5], 9)

# ---------- 2 ----------
D.h("2. Por que o OpenClaw (e não outro 'openbot')", 1)
D.p("Procurei os projetos que atendem pelo nome 'openbot' e similares. O critério era: agente local de uso geral, com ferramentas, navegador, plugins, que rode como serviço no Linux e com licença que permita fork.")
D.table(["Projeto", "O que é", "Decisão"], [
 ["**OpenClaw** 2026.11.7", "Agente pessoal open source (MIT), gateway local com API compatível com OpenAI, ferramentas, navegador por CDP, plugins e Control UI.", "**Escolhido.** Licença MIT, roda nativo em Node, plugins permitem ferramentas do SO, aceita LLM local (llama.cpp) e nuvem."],
 ["CopilotKit / OpenBot", "Plataforma de agentes para produtos web.", "Descartado: depende de Kubernetes, Postgres e de um serviço com licença separada."],
 ["nightly-labs/openbot", "Bot com licença 'Other'.", "Descartado: licença não clara para fork e redistribuição."],
], [3.5, 6.5, 6], 9)
D.p("O fork (src/ferramentas/fork-nucleo.sh) remove partes não usadas, troca a marca da Control UI para 'AGENTE/OS · Núcleo', grava NUCLEO-AGENTEOS.txt com a origem e **mantém** docs/reference/templates (sem eles o gateway não cria o workspace). A licença MIT e o aviso de copyright originais são preservados.")

# ---------- 3 ----------
D.h("3. Arquitetura", 1)
D.code("""
 ┌──────────────── sessão do usuário (XFCE + Plank + picom + widgets) ────────────────┐
 │  Central (Chromium --app)  ·  Barra do chacoalhar (GTK)  ·  OOBE  ·  Navegadores   │
 └───────────────▲───────────────────────────▲───────────────────────▲──────────────┘
                 │ HTTP 127.0.0.1:7700        │                       │ CDP :9222
 ┌───────────────┴────────────── agenteosd (Python, serviço do usuário) ─────────────┐
 │ API + painéis · eventos/Pixel Agents · agenda/iCal · cron · rotinas · voz · modelos │
 └──────▲───────────────────────▲─────────────────────────▲──────────────────────────┘
        │ /v1/chat (modo rápido) │ /v1/chat (modo agente)  │
 ┌──────┴───────┐      ┌─────────┴──────────────┐   ┌──────┴────────┐
 │ agenteos-llm │◄─────│ agenteos-nucleo        │   │ Piper / whisper│
 │ llama-server │      │ OpenClaw (fork) :18789 │   │ maim+Tesseract │
 │ :8088        │      │ plugin agenteos        │   │ xdotool        │
 └──────────────┘      └────────────────────────┘   └───────────────┘
        └───── ou provedor de nuvem (OpenAI/Anthropic/Gemini/OpenRouter), local como reserva
""", 8, "Serviços e portas (todos só em 127.0.0.1)")
D.table(["Serviço / arquivo", "Função"], [
 ["agenteosd.service → /usr/lib/agenteos/agenteosd.py", "API e páginas (porta 7700), eventos dos agentes, agenda, tarefas cron, rotinas, voz, gerenciador de modelos, OOBE/concluir, gera a configuração do Núcleo."],
 ["agenteos-llm.service → llm-servico.sh", "llama-server (llama.cpp) com o modelo escolhido, API OpenAI em 127.0.0.1:8088."],
 ["agenteos-nucleo.service → nucleo-servico.sh", "Gateway OpenClaw (porta 18789), estado em ~/.agenteos/nucleo, token Bearer, endpoint /v1/chat/completions, plugin agenteos."],
 ["chacoalhar.py", "Detector do gesto + barra GTK (perguntar, recortar, bloco, tela inteira, inserir na janela)."],
 ["aprendiz.py", "Registra uso (apps em foco; comandos só se ligado) e sugere rotinas."],
 ["widgets (conky) + agenteos-status", "Relógio em matriz, bateria, rede, agenda do dia, som/brilho, armazenamento, clima, agente."],
 ["perfil-instalar", "Instala os pacotes de cada perfil (Gráficos, IA, Produtividade, Gaming)."],
 ["sessao.sh / sessao-instalador.sh", "O que sobe no login do sistema / sessão do pendrive de instalação."],
 ["compositor.sh", "picom com glx+blur em hardware real; xrender sem blur em VM ou llvmpipe (o glx travava a tela em VM)."],
 ["pos-instalacao.sh (Calamares shellprocess)", "Separa o instalador do sistema instalado."],
], [6, 10], 8.5)
D.p("O modelo local pequeno não comporta o prompt completo do OpenClaw (15,8 mil tokens). Para o provedor local o Núcleo usa o perfil de ferramentas 'minimal' + as ferramentas do AGENTE/OS e o navegador (3,4 mil tokens). Com nuvem, o perfil é 'full'.")

# ---------- 4 ----------
D.h("4. Fluxo de instalação (pendrive → sistema)", 1)
D.numbered(["GRUB do AGENTE/OS (live).", "Sessão de instalação: fundo + barra; o Calamares abre sozinho.", "Calamares: bem-vindo, localização (America/Sao_Paulo), teclado (ABNT2), partições, usuário, resumo, instalação, concluído.", "pos-instalacao.sh remove o instalador do sistema instalado.", "Reinicia → LightDM → login do usuário."])
for a, l in [("01-grub.png","GRUB do pendrive"),("02-live-instalador.png","Sessão de instalação (live), separada do sistema"),("06-calamares-particoes.png","Calamares — partições"),("09-calamares-instalando.png","Calamares — instalando, com slides do AGENTE/OS"),("11-login.png","Login do sistema instalado")]:
    fig(a, l, 13)

D.h("5. Configuração agêntica (OOBE, primeiro login)", 1)
D.p("Etapas: boas-vindas → nome e personalidade → logo → cérebro (LOCAL incluso / MAIOR, baixa um modelo do Hugging Face / NUVEM) → voz (Faber, Cadu, Jeff, Edresson) → perfis → contas na nuvem (opcional) → privacidade/aprendizado → resumo → 'Preparando'. Ao concluir: grava a configuração, configura e inicia o Núcleo e o LLM local, sincroniza o cron, inicia o download do modelo e enfileira os perfis.")
for a, l in [("12-oobe-boas-vindas.png","OOBE — boas-vindas"),("15-oobe-cerebro.png","OOBE — cérebro"),("17-oobe-perfis.png","OOBE — perfis do sistema"),("20-oobe-resumo.png","OOBE — resumo"),("22-oobe-pronto.png","OOBE — tudo no ar")]:
    fig(a, l, 13)

D.h("6. Módulos e telas", 1)
for a, l in [("23-desktop-dock-widgets.png","Área de trabalho: barra superior, widgets em matriz de pontos, dock"),("24-finder-thunar.png","Finder (Thunar com tema)"),("27-chacoalhar-recorte-ocr.png","Barra do chacoalhar: recorte de área lido por OCR + resposta do LLM local"),("28-central-inicio.png","Central — Início"),("29-central-agentes.png","Agentes"),("30-central-pixel.png","Pixel Agents nativo"),("31-central-tarefas.png","Tarefas (cron)"),("32-central-agenda.png","Agenda"),("33-central-rotinas.png","Rotinas"),("34-central-aprendizado.png","Aprendizado"),("39-modelos-descobrir-hf.png","Modelos — descobrir no Hugging Face"),("41-modelos-nuvem.png","Modelos — nuvem"),("36-central-navegadores.png","Navegadores"),("44-chromium-navegador.png","Chromium (navegador do usuário)"),("45-navegador-agentico-cdp.png","Navegador agêntico (CDP 9222)"),("38-central-perfis.png","Perfis do sistema"),("49-config-chacoalhar.png","Configurações — chacoalhar")]:
    fig(a, l, 13)

D.h("Perfis do sistema", 2)
D.table(["Perfil", "O que instala/ajusta"], [
 ["Gráficos", "Mesa/Vulkan/VA-API, firmware; detecta NVIDIA (lspci) e instala o driver proprietário se houver; picom glx com blur."],
 ["IA", "python3-venv, build-essential, cmake, git, OpenCL; ajuste de zram/swappiness para modelos maiores."],
 ["Produtividade", "LibreOffice pt-BR, PDFs, gerenciador de senhas, captura de tela/quadro."],
 ["Gaming", "Steam (i386), GameMode, MangoHud, Vulkan 32 bits, Lutris via Flatpak."],
], [3, 13], 9)

# ---------- 7 ----------
D.h("7. Testes: o que foi feito e o resultado", 1)
D.table(["Teste", "Onde", "Resultado"], [
 ["Modo rápido (Qwen2.5 0.5B)", "host de build", "OK"],
 ["Piper → whisper (falar e transcrever)", "host", "OK"],
 ["Gateway OpenClaw + plugin agenteos", "host", "OK"],
 ["Download do Qwen3-4B (2,5 GB) pelo app Modelos", "host", "OK"],
 ["Modo agente + ferramenta agenda (Qwen3-4B)", "host", "OK — evento real criado (≈58 s em CPU)"],
 ["Navegador agêntico por CDP (abrir página e ler título)", "host", "OK (precisou de navegador.hosts_permitidos por causa do DNS do ambiente de build)"],
 ["GRUB, sessão de instalação, Calamares completo", "VM (build 20:34)", "OK (capturas 01–10)"],
 ["Login + OOBE completo", "VM", "OK (capturas 11–22); LLM local e Núcleo subiram"],
 ["Download do Qwen2.5 1.5B escolhido no OOBE", "VM", "OK — baixado e em uso (captura 35)"],
 ["Desktop, dock, widgets, Finder", "VM", "OK (23–24)"],
 ["Chacoalhar → barra; resposta do LLM local; recorte + OCR", "VM", "OK depois de corrigir um bug (25–27)"],
 ["Todas as páginas da Central", "VM", "OK (28–42, 48–50)"],
 ["Chromium com internet; navegador agêntico", "VM", "OK — abrem (44–45)"],
 ["Núcleo no sistema instalado", "VM", "Falhou na 1ª vez (umask 002 do Debian 13) → corrigido; depois no ar (43)"],
 ["Modo agente com Qwen2.5 1.5B", "VM", "Respondeu em 20,8 s dizendo que criou o evento, **mas não chamou a ferramenta** (agenda vazia, captura 47). Modelo pequeno demais para agir; use Qwen3-4B+ ou nuvem."],
 ["ISO final (rebuild 21:03) — boot live até o Calamares", "VM", "OK (captura 51). A instalação completa foi feita com a build anterior + as mesmas correções aplicadas à mão."],
 ["Instalação de perfis com pacotes", "VM", "Produtividade foi enfileirado e marcado como instalado; **não conferi** pacote a pacote."],
 ["Hardware real, Wi‑Fi, GPU, áudio, microfone, blur glx", "—", "**NÃO TESTADO** (VM sem som e sem 3D)."],
 ["Navegador agêntico guiado pelo Núcleo dentro da VM; nuvem com chave real; Gaming/IA/Gráficos", "—", "**NÃO TESTADO**"],
], [6, 2.6, 7.4], 8.5)

# ---------- 8 ----------
D.h("8. Correções feitas durante os testes", 1)
D.bullets([
 "sudo faltando → Calamares não abria no live: sudo adicionado + pkexec de reserva.",
 "picom glx congelava a tela em VM → compositor.sh escolhe xrender em VM/llvmpipe.",
 "Live abria no tty2 → agenteos-live-vt.service (chvt 7).",
 "shellprocess do Calamares falhava ('variáveis faltantes') → comandos movidos para pos-instalacao.sh.",
 "Config do OpenClaw: chave 'color' inválida removida; templates do workspace restaurados no fork; perfil de ferramentas reduzido para o modelo local.",
 "agenteosd 'Address already in use' no 1º login → se a porta já responde, sai sem erro; repete a tentativa; PYTHONUNBUFFERED. Central mostra 'Tentando de novo…'.",
 "Barra do chacoalhar abria invisível (só a janela, sem o conteúdo) → show_all.",
 "Núcleo recusava ~/.agenteos/nucleo gravável pelo grupo (umask 002 do Debian 13) → umask 077 + chmod 700.",
 "Plugin de energia do painel ausente → xfce4-power-manager-plugins; pastas do home vazias → xdg-user-dirs.",
 "picom e widgets duplicados no autostart; ícone do Calamares no sistema instalado; /etc/debian_chroot mostrava '(live)' no prompt → removidos.",
])
D.callout("Qual ISO está no Drive.", "A ISO do Drive é a **rebuild das 21:03** (2.632.495.104 bytes), que já contém todas as correções acima (verificado dentro do squashfs) e bootou até o Calamares na VM. O teste completo de instalação + OOBE foi feito com a build das 20:34; as últimas correções foram aplicadas à mão naquela VM e depois incluídas na ISO final.", "FFF4E0", "E0A030")

D.h("9. Problemas conhecidos / incompleto", 1)
D.bullets([
 "Modelos locais pequenos (0.5B/1.5B) conversam e escrevem, mas não são confiáveis no modo agente (podem afirmar que fizeram algo sem fazer). Para agir, use Qwen3-4B ou maior, ou um provedor de nuvem.",
 "Resumo do Calamares mostra 'timezone para 1' e 'teclado … para 1' (texto); a legenda das partições fica escura sobre fundo escuro; o slideshow do Calamares não troca sozinho.",
 "OOBE mostra a GPU da VM como '1111 (rev 02)' (nome cru do lspci).",
 "A barra do chacoalhar fica translúcida sem blur em VM (xrender); o placeholder do campo não aparece.",
 "Em ambientes com DNS 'falso' (como o do build), a navegação do Núcleo precisa de navegador.hosts_permitidos.",
 "Causa raiz do conflito de porta do agenteosd no 1º login não identificada (contornado).",
 "Sem Secure Boot assinado próprio; sem testes em hardware real; perfis Gaming/IA/Gráficos não testados.",
])

# ---------- 10 ----------
D.h("10. Software livre usado e licenças", 1)
D.table(["Componente", "Versão", "Licença", "Uso"], [
 ["OpenClaw", "2026.11.7 (e31bbf0)", "MIT", "Núcleo (fork)"],
 ["Node.js", "26.13.1", "MIT", "runtime do Núcleo"],
 ["llama.cpp / ggml", "9fba51d", "MIT", "LLM local"],
 ["whisper.cpp", "96ec4d9", "MIT", "fala → texto"],
 ["Piper (piper1-gpl)", "1.8.0", "GPL-3.0+", "texto → fala"],
 ["Qwen2.5-0.5B-Instruct GGUF", "Q4_K_M", "Apache-2.0", "modelo incluso"],
 ["Whisper tiny", "ggml", "MIT", "modelo de fala"],
 ["Voz pt_BR faber medium", "—", "ver model card (rhasspy/piper-voices)", "voz"],
 ["Debian 13 + live-build", "trixie", "várias (DFSG)", "base"],
 ["Calamares", "Debian", "GPL-3", "instalador"],
 ["XFCE 4.20, Thunar", "Debian", "GPL-2", "ambiente, Finder"],
 ["Plank", "Debian", "GPL-3", "dock"],
 ["picom", "Debian", "MPL-2.0/MIT", "efeitos"],
 ["Chromium", "Debian", "BSD-3 e outras", "navegadores"],
 ["xdotool, wmctrl", "Debian", "BSD-3 / GPL-2", "mouse e teclado"],
 ["maim/slop, Tesseract", "Debian", "GPL-3 / Apache-2.0", "recorte e OCR"],
 ["conky, Plymouth, PipeWire, cron, SQLite", "Debian", "GPL-3, GPL-2, MIT, ISC, domínio público", "widgets, boot, som, tarefas, dados"],
 ["Doto, Geist, Geist Mono, Press Start 2P", "—", "OFL-1.1", "fontes"],
], [4.5, 3, 4, 4.5], 8.5)
D.p("Inspirações sem código copiado: Pixel Agents (MIT) — a cena do AGENTE/OS é original; Nothing OS e macOS — só referência visual; Gemini no Chromebook — o gesto. A lista completa fica no sistema em /usr/share/doc/agenteos/CREDITOS.md.")

# ---------- 11 ----------
D.h("11. Como baixar, juntar, gravar e recompilar", 1)
D.code("""# 1) baixe as 27 partes da pasta 'ISO em partes' + SHA256SUMS-partes.txt
sha256sum -c SHA256SUMS-partes.txt
cat agenteos-v0.2-amd64.iso.part* > agenteos-v0.2-amd64.iso
sha256sum agenteos-v0.2-amd64.iso
# deve dar beccff524c7ab2156f245980243da4d1c7c0e53a9efdae25fbbe5798fdbdca3b
# Windows: copy /b agenteos-v0.2-amd64.iso.part00+...+part26 agenteos-v0.2-amd64.iso
# 2) grave com Balena Etcher/Ventoy ou dd; VM: 4 GB RAM+, 30 GB disco""", 8.5, "Juntar a ISO")
D.code("""tar -xzf agenteos-v0.2-fonte.tar.gz && cd agenteos-v02
bash src/vendor-scripts/buscar-e-compilar-vendor.sh   # Node, OpenClaw+fork, llama.cpp, whisper.cpp, Piper, modelos
cd lb && sudo lb build        # 1ª vez (chroot)
sudo progresso/etapa-iso.sh   # integra vendor + hook 9500 e gera a ISO""", 8.5, "Recompilar a partir da fonte")

entries = [D.link_para(t, a, l) for l, t, a in D.toc]
ref = toc_anchor._p
for para in entries: ref.addprevious(para._p)
ref.getparent().remove(ref)
out = f"{B}/entrega/AGENTE-OS_v0.2_Documentacao.docx"
d.core_properties.title = "AGENTE/OS 0.2 — documentação técnica"; d.core_properties.author = "Renan Barbono"
d.save(out); print("ok", out)
