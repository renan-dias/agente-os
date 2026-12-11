# Fork AGENTE/OS do Pixel Agents
Origem: https://github.com/pablodelucca/pixel-agents (pixel-agents-hq) — commit 4dd14d6, v1.6.0 — Licença MIT (c) 2026 Pablo De Lucca.
Arte dos personagens baseada em JIK-A-4 "Metro City" (pacote gratuito), conforme o README original.
Mudanças do AGENTE/OS:
- Ferramenta 'AgenteOS' no provider de hooks: o texto de status vem pronto (pt-BR) dos agentes do sistema.
- "Idle" → "Ocioso"; selo "AGENTE/OS · escritório (somente leitura)"; título da página.
- Roda nativo como serviço do usuário (agenteos-escritorio.service, standalone --no-terminal, porta 3100),
  alimentado pelo agenteosd via POST /api/hooks/claude (sessões hooks-only), com Diretórios por comportamento
  (hardware, web, código, segurança, escrita…) que definem o avatar de cada agente.
- Resolve nome e personagem do Directory pelo cwd nas sessões só-hooks do modo standalone (fileWatcher.ts).
- Não remove sessões só-hooks na checagem de agentes externos obsoletos (elas não têm JSONL; upstream removia a cada 30 s com hooks desligados).
