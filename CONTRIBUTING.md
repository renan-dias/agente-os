# Como contribuir com o AGENTE/OS

Obrigado pelo interesse. O AGENTE/OS é um projeto de pesquisa e de ensino, e contribuições de todos os níveis são bem-vindas.

## Formas de ajudar

- **Testar**: rode a ISO em uma máquina virtual (QEMU, VirtualBox ou similar) e relate o que aconteceu.
- **Reportar bugs**: abra uma [issue](https://github.com/renan-dias/agente-os/issues/new/choose) usando o modelo de relato de bug, com a versão, o ambiente (VM ou hardware, RAM, CPUs), os passos para reproduzir e, se possível, uma captura ou o log.
- **Código**: serviços Python em `lb/config/includes.chroot_after_packages/usr/lib/agenteos/`, interface web em `.../usr/share/agenteos/web/`, scripts de shell e unidades systemd.
- **Documentação e tradução**: melhorar textos, tutoriais e exemplos.

## Fluxo

1. Faça um fork do repositório e crie uma branch (`git checkout -b minha-melhoria`).
2. Faça mudanças pequenas e focadas, com mensagens de commit claras.
3. Preencha o modelo de pull request, que aparece automaticamente ao abrir o PR.
4. Se mexer no sistema, construa a ISO ([docs/CONSTRUIR.md](docs/CONSTRUIR.md)) e teste em uma VM.
5. Abra um pull request explicando o que mudou e como foi testado.

## Cuidados

- Não envie senhas, chaves de API, tokens ou dados pessoais.
- Mantenha a identidade visual (monocromático, vermelho só como acento, fontes OFL).
- Componentes de terceiros mantêm as próprias licenças; veja `CREDITOS.md`.
- Ao contribuir, você concorda que sua contribuição será licenciada sob a licença MIT do projeto.
