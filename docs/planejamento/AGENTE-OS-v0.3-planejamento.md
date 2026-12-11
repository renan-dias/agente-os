# AGENTE/OS v0.3 — Planejamento

**Status:** PENDENTE — implementação futura. Nada foi implementado ainda.
**Origem:** ditado pelo Renan Barbono em chamada de voz, 23/11/2026.
**Base:** AGENTE/OS v0.2 (fork do OpenClaw como "Núcleo", Calamares + OOBE, Central de dashboards).

---

## 1. Widgets dinâmicos criados pela IA
- O agente observa e entende o uso do usuário e **cria widgets na tela dinamicamente** (gera, posiciona e atualiza).
- **Modelo de codificação integrado, rodando local** (Qwen3-Coder ou DeepSeek-Coder) para escrever o código dos widgets na hora.
- Os widgets seguem a identidade visual do sistema (Nothing OS + macOS).

## 2. Desempenho máximo de IA sem travar o computador
- Extrair o máximo do hardware para IA **sem travar o sistema**.
- **Balanceamento dinâmico ("gangorra") entre CPU, RAM e GPU**: mover camadas e carga de inferência conforme a disponibilidade.
- **Reserva no nível do kernel** (por exemplo cgroups v2, prioridades do escalonador, memória reservada) para a IA nunca consumir tudo — evitar o comportamento do LM Studio no Windows, que toma a máquina inteira.

## 3. Gerenciador de tarefas reinventado
- Além dos gráficos de desempenho, **Pixel Agents dentro do gerenciador de tarefas**.
- Instanciar agentes e ver visualmente o que cada um faz.
- **Avatares/bonequinhos configuráveis por comportamento**, por exemplo:
  - avatar trabalhando no hardware, com um computadorzinho;
  - avatar navegando na web;
  - outros papéis definidos pelo usuário.

## 4. Sistema visual, mas baseado em texto
- **Texto como esqueleto, visual como pele.**
- Os comandos viram **nós na tela**.
- Os agentes aparecem **executando no lugar certo** da interface (no app ou na janela em que estão agindo).

## 5. Pixel Agents bem feito
- Nada de bonequinho travado: animação fluida, estados reais e ligados aos eventos do agente.
- **Fazer fork de um repositório open source parecido** (por exemplo Pixel Agents) e criar uma experiência **nativa** do sistema.

## 6. Escritório nativo = o computador
- A metáfora do escritório É o próprio computador.
- **OpenBot (concorrente do Grok Bot) integrado nativamente**, rodando junto do sistema e presente nas interfaces.

## 7. Instalador separado de verdade
- **Depois da instalação, todo o sistema de instalação sai** (Calamares, atalhos, pacotes e restos do modo live); fica só o sistema operacional.
- Corrige o problema das versões anteriores, que deixavam o instalador no sistema instalado.

## 8. Primeiro boot (configuração inicial)
- Depois do reinício pós-instalação do Linux, o sistema abre a **configuração inicial**: primeiro os **dados do usuário**, depois a **configuração da IA**.
- Na etapa de IA o usuário **cria os agentes**: descreve o que quer e o perfil. Exemplos:
  - **Área de hacking:** o sistema baixa e instala os apps, como o **Wireshark**, e cria um **agente específico da área**, com modificações no estilo do **Claude Code** que permitem à IA gerar conteúdo de cibersegurança e fazer testes.
  - **Programador:** o sistema pergunta quais ferramentas a pessoa usa, se é **back-end ou front-end**, e monta um **time de IA** que baixa as aplicações e configura tudo.
- O sistema **avisa que vai demorar**, mostra o estado **"estamos trabalhando"** e **mantém a tela bloqueada** durante o processo. Ao terminar, **o boot seguinte já vem com tudo pronto**.

---

## Pendências herdadas da v0.2 (para considerar na v0.3)
- O modo agente precisa de modelo com ≥4B (Qwen3-4B); de 0,5B a 1,5B só conversa e escreve.
- Testar em hardware real (Wi-Fi, GPU, som, microfone) e os perfis Gráficos, IA e Gaming.
- Detalhes visuais do Calamares e do OOBE.
