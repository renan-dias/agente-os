# Escritório — fork do Pixel Agents

O **Escritório** do AGENTE/OS 0.3 (a visão em pixel art dentro do gerenciador de tarefas) é um fork do
[Pixel Agents](https://github.com/pablodelucca/pixel-agents), de Pablo De Lucca, licença **MIT**.

Para manter este repositório leve e respeitar o projeto original, o código do Pixel Agents **não** é copiado aqui.
Ficam apenas:

- `agenteos-fork.patch` — as alterações do AGENTE/OS sobre o commit `4dd14d6` (v1.6.0);
- `FORK-AGENTEOS.md` — descrição das mudanças;
- `LICENSE` — a licença MIT original do Pixel Agents.

## Recriar o fork

```sh
git clone https://github.com/pablodelucca/pixel-agents vendor/pixel-agents/src
cd vendor/pixel-agents/src
git checkout 4dd14d6
git apply ../agenteos-fork.patch
npm ci
npm run build            # gera dist/cli.js e dist/webview
npm prune --omit=dev
cd ../../..
mkdir -p vendor/escritorio
cp -a vendor/pixel-agents/src/dist vendor/pixel-agents/src/package.json vendor/escritorio/
cp -a vendor/pixel-agents/src/node_modules vendor/escritorio/
cp vendor/pixel-agents/LICENSE vendor/pixel-agents/FORK-AGENTEOS.md vendor/escritorio/
```

`progresso/etapa-integrar.sh` copia `vendor/escritorio/` para `/opt/agenteos/escritorio/` na ISO, onde ele roda
como serviço do usuário (`agenteos-escritorio.service`, modo standalone, porta 3100).

A arte dos personagens é baseada no pacote gratuito "Metro City" de JIK-A-4, conforme o README do projeto original.
