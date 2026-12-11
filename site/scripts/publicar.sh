#!/bin/sh
# Publica o site AGENTE/OS na Vercel (produção). O domínio do projeto (agenteos-linux.vercel.app) acompanha o deploy de produção.
set -e
cd "$(dirname "$0")/.."
vercel deploy --prod --yes
