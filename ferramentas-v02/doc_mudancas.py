from docx import Document
from docx.shared import Pt, Cm, RGBColor
d = Document()
st = d.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10.5)
for s in d.sections: s.left_margin = s.right_margin = Cm(2)
C = "/workspace/agenteos-v03/capturas/"
def h(t, n=1): d.add_heading(t, n)
def p(t): d.add_paragraph(t)
def b(t): d.add_paragraph(t, style="List Bullet")
def img(f, leg): d.add_picture(C + f, width=Cm(15)); q = d.add_paragraph(leg); q.runs[0].italic = True
d.add_heading("AGENTE/OS 0.3 — o que mudou", 0)
p("Base: Debian 13 (trixie), live-build, partindo da v0.2. Documento curto; o detalhamento da arquitetura continua no documento técnico da v0.2.")
p("ISO: agenteos-v0.3-amd64.iso — 2.637.045.760 bytes — SHA-256 6e3bb4199567ec801138dc62c24d2589dcdacda184cf06a0b3c5a712ab3f993f (27 partes de 95 MB; ver COMO-JUNTAR.txt).")
h("1. Widgets criados pela IA a partir do uso")
b("Modelo de código local Qwen2.5-Coder 1.5B Instruct (GGUF, llama.cpp, porta 8089). Baixado no 1º boot — não vai na ISO. Com menos de 5,5 GB de RAM usa o 0.5B.")
b("A IA não escreve código: gera uma spec JSON restrita por json_schema (tipo medidor/número/gráfico/lista/texto/atalhos, fonte de dados de uma lista branca, posição, intervalo). O sistema valida e o motor GTK desenha.")
b("No teste do host, o 0.5B errou a fonte em 4 de 5 pedidos; o 1.5B acertou 5/5 (6–7 s). Por isso o padrão é 1.5B.")
b("Página 'Widgets da IA' na Central: pedido livre, sugestões a partir do uso, remover.")
h("2. Gangorra de desempenho (reserva no kernel)")
b("Todos os processos de IA (llama.cpp, Coder, Núcleo, agentes) rodam na agenteos-ia.slice (cgroups v2, systemd).")
b("O daemon agenteos-gangorra lê /proc/stat, PSI e o cgroup a cada 3 s e ajusta CPUQuota, MemoryHigh/MemoryMax e IOWeight: quanto mais você usa, menos a IA pode usar. Reserva mínima padrão: 25% de CPU e 1,5 GB de RAM para você.")
b("Recomenda threads e camadas na GPU (-ngl) para o llama.cpp e só reinicia o modelo quando ele está ocioso.")
h("3 e 5. Gerenciador de tarefas com Pixel Agents (fork)")
b("Gráficos de CPU, memória, uso da IA e gangorra; processos com marca IA e botão parar; lista de agentes com iniciar/parar.")
b("Escritório dos agentes: fork do Pixel Agents (pablodelucca/pixel-agents, MIT, commit 4dd14d6, v1.6.0) rodando como serviço nativo (agenteos-escritorio, porta 3100), alimentado pelos eventos do sistema via hooks. Cada agente tem mesa e personagem escolhido pelo comportamento (hardware, segurança, escrita, web, núcleo, código).")
b("Patches do fork: ferramenta 'AgenteOS', textos pt-BR, nome e personagem por diretório, sessões só-hooks não são mais removidas. Detalhes em FORK-AGENTEOS.md.")
h("4. Modo de nós e avatar sobre a janela")
b("Modo de nós: cada comando/evento vira um nó num grafo ao vivo (SSE), com setas de delegação entre agentes.")
b("Avatar sobre a janela: um avatar pixel transparente (clique passa através) aparece em cima do app onde o agente está agindo (terminal, navegador agêntico, Finder).")
h("6. Núcleo (fork do OpenClaw) integrado")
b("Novas ferramentas do Núcleo: agenteos_time (falar com o time de agentes) e agenteos_widget (criar widgets).")
b("Finder (Thunar): menu de contexto 'Núcleo: resumir / explicar / revisar este arquivo' — o resultado vira um .md ao lado do arquivo.")
h("7. O instalador sai depois da instalação")
b("pos-instalacao.sh remove Calamares, live-boot/live-config, user-setup, lançadores e arquivos do instalador; o comando agenteos-verificar-instalador confere (pacotes, arquivos, /lib/live, initramfs).")
h("8. Primeiro boot em etapas")
b("Ordem: dados do usuário → IA (cérebro, voz, contas) → agentes por perfil → resumo → 'Montar o sistema'.")
b("Programador: pergunta a stack e cria o time Arquiteto + Back-end + Front-end; instala VSCodium (ou VS Code), git, Node.js/npm, Python (pip/venv/pipx) e o que mais for marcado.")
b("Hacking (ético): instala Wireshark, tshark, nmap, tcpdump e cria o agente Sentinela, que só age dentro de um escopo autorizado escrito pelo usuário. Nenhuma trava de segurança dos modelos foi alterada.")
b("Tela 'Estamos trabalhando' bloqueia a sessão durante a montagem (instalação via polkit sem senha só enquanto o 1º boot está pendente), mostra o progresso e reinicia sozinha; o boot seguinte já vem pronto.")
h("Testado na VM (QEMU, 8 GB, 4 CPUs)")
for t in ["Live + Calamares 0.3 + instalação completa", "1º boot (perfil programador): 8/8 etapas; codium, git, node e python3 instalados sem senha; Coder 1.5B baixado; time criado; 3 widgets gerados",
          "Tela 'Estamos trabalhando' com progresso e reinício (aberta à mão na 1ª ISO — ver pendências)", "Boot pronto sem OOBE; instalador removido (verificar-instalador)",
          "Slice aplicada: CPUQuota 275%, MemoryHigh 2,9 GB, MemoryMax 6,7 GB, IOWeight 80", "Gerenciador de tarefas com Escritório e agentes nomeados; modo de nós; widget gerado ao vivo (15,6 s); página Gangorra",
          "Avatar sobre a janela (evento injetado) e sobre o Thunar (ação real do Finder); ações do Núcleo no Thunar geraram .md"]: b(t)
h("Pendências e bugs conhecidos")
for t in ["As correções finais (abrir a trava-tela sozinha, leitura do uso da IA no cgroup, Escritório sem recarregar, nós sem ruído de progresso) estão na ISO entregue, mas foram testadas só por partes; não refiz a instalação completa com ela.",
          "Perfil hacking não foi testado na VM.", "Delegação do Arquiteto para Back-end/Front-end é feita por modelos pequenos — funciona, mas o plano é simples; para resultados bons use Qwen3-4B ou nuvem.",
          "Numeração das etapas do OOBE inconsistente; resumo do Calamares mostra 'timezone para 1'; player de música do Pixel Agents visível; páginas da Central piscam ao atualizar.",
          "Sem testes em hardware real (GPU, Wi-Fi, som)."]: b(t)
h("Projetos usados e licenças")
for t in ["Debian 13 / live-build / Calamares (GPL)", "OpenClaw → Núcleo (MIT)", "Pixel Agents (MIT, (c) 2026 Pablo De Lucca) + arte Metro City de JIK-A-4 (licença do pacote, ver LICENSE do fork)",
          "llama.cpp (MIT)", "whisper.cpp (MIT)", "Qwen2.5 / Qwen2.5-Coder (Apache-2.0)", "Node.js (MIT)", "VSCodium (MIT), Wireshark (GPL-2.0), nmap (NPSL) — instalados no 1º boot conforme o perfil"]: b(t)
h("Capturas")
for f, l in [("08-primeiro-boot-perfil-programador.png", "1º boot: perfil"), ("11-trava-estamos-trabalhando.png", "Estamos trabalhando"), ("12-boot-pronto-widgets.png", "Boot pronto com widgets"),
             ("24-gerenciador-escritorio-pixel-agents.png", "Gerenciador + Escritório"), ("19-gangorra-pagina.png", "Gangorra"), ("17-modo-nos-time.png", "Modo de nós"),
             ("23-finder-nucleo-avatar-sobre-thunar.png", "Finder + avatar do Núcleo")]: img(f, l)
d.save("/workspace/agenteos-v03/entrega/AGENTE-OS_v0.3_Mudancas.docx")
