// AGENTE/OS 0.3 — Central: gerenciador de tarefas (com o Escritório dos agentes), modo de nós, widgets gerados por IA,
// gangorra de desempenho, verificação do instalador e o novo primeiro boot (usuário → IA → agentes por perfil).
const NOMES_V3 = { ...NOMES_AG, gangorra: "Gangorra", montador: "Montador", widgets: "Widgets", arquiteto: "Arquiteto", backend: "Back-end", frontend: "Front-end", sentinela: "Sentinela" };
MENU[0][1].splice(1, 0, ["gerenciador", "Gerenciador de tarefas", "agentes"], ["nos", "Modo de nós", "rotinas"]);
MENU[0][1] = MENU[0][1].filter((x) => x[0] !== "pixel");
MENU[2][1].push(["widgets", "Widgets da IA", "pixel"], ["gangorra", "Gangorra", "config"]);
MENU[3][1].push(["sistema", "Instalador removido?", "perfis"]);

function spark(serie, w = 260, h = 54, cor = "#f2f2f2", max = 100) {
  if (!serie || serie.length < 2) return `<svg width="${w}" height="${h}"></svg>`;
  const pts = serie.map((v, i) => `${(i / (serie.length - 1)) * w},${h - (Math.min(max, v) / max) * (h - 4) - 2}`).join(" ");
  return `<svg width="100%" height="${h}" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><polyline points="0,${h} ${pts} ${w},${h}" fill="${cor}" fill-opacity=".08" stroke="none"/><polyline points="${pts}" fill="none" stroke="${cor}" stroke-width="1.6"/></svg>`;
}
const pct = (v) => (v == null ? "—" : Math.round(v) + "%");

// ---------------------------------------------------------------- GERENCIADOR DE TAREFAS
// O Escritório (iframe) fica fixo; só os números, gráficos, processos e agentes são redesenhados a cada 2,5 s.
async function dadosGer() {
  const [h, pr, tm, g, evs] = await Promise.all([api("/api/v3/historico"), api("/api/v3/processos"), api("/api/v3/time"), api("/api/v3/gangorra").catch(() => ({})), api("/api/eventos?desde=" + (Date.now() / 1000 - 3600))]);
  const ult = {}; evs.forEach((e) => (ult[e.agente] = e));
  const u = h[h.length - 1] || { cpu: 0, ram: 0, ia_cpu: 0, ia_mem: 0 };
  const card = (rot, v, serie, cor) => `<div class="cartao"><div class="topo"><span class="rot">${rot}</span><b class="mono">${v}</b></div>${spark(serie, 300, 60, cor)}</div>`;
  const agLinha = (a, sis) => `<tr><td><b>${esc(a.nome)}</b><div class="dim mono" style="font-size:11px">${esc(a.id)} · ${esc(a.comportamento)}</div></td>
    <td>${sis ? `<span class="dim">sistema</span>` : `${ponto(a.ativo, a.ativo && a.ultimo && Date.now() / 1000 - a.ultimo.ts < 20)} ${a.ativo ? "rodando" : "parado"}${a.fila ? ` · ${a.fila} na fila` : ""}`}</td>
    <td class="mono" style="font-size:12px;max-width:340px">${esc((a.ultimo?.texto || a.ultimo?.tipo || "—").slice(0, 90))}</td>
    <td style="white-space:nowrap">${sis ? "" : `${a.ativo ? `<button class="btn peq red" onclick="agAcao('${a.id}','parar')">Parar</button>` : `<button class="btn peq" onclick="agAcao('${a.id}','iniciar')">Iniciar</button>`} <button class="btn peq" onclick="agTarefa('${a.id}')">Tarefa…</button>`}</td></tr>`;
  return {
    cards: `${card("CPU", pct(u.cpu), h.map((x) => x.cpu))}${card("MEMÓRIA", pct(u.ram), h.map((x) => x.ram))}${card("IA (agenteos-ia.slice)", pct(u.ia_cpu) + " · " + bytes(u.ia_mem), h.map((x) => x.ia_cpu), "#ff2d2d")}
     <div class="cartao"><div class="topo"><span class="rot">GANGORRA</span><a href="#/gangorra" class="mono">${esc(g.resumo || "desligada")}</a></div>${gangorraSvg(g, 300, 60)}</div>`,
    proc: `<h3>Processos</h3><table class="tabela" style="width:100%;font-size:12px"><tr class="rot"><td>PID</td><td>NOME</td><td>CPU</td><td>RAM</td><td></td></tr>
       ${pr.map((p) => `<tr><td class="mono dim">${p.pid}</td><td>${esc(p.nome)}${p.ia ? ` <span class="rot" style="color:#ff2d2d">IA</span>` : ""}</td><td class="mono">${p.cpu}%</td><td class="mono">${bytes(p.rss)}</td><td>${p.meu ? `<button class="btn peq" onclick="pararProc(${p.pid})">×</button>` : ""}</td></tr>`).join("")}</table>`,
    ag: `<h3>Agentes</h3><table class="tabela" style="width:100%"><tr class="rot"><td>AGENTE</td><td>ESTADO</td><td>FAZENDO AGORA</td><td></td></tr>
     ${tm.agentes.map((a) => agLinha(a)).join("") || `<tr><td colspan=4 class="dim">Nenhum agente de time criado (o primeiro boot cria um time conforme o perfil).</td></tr>`}
     ${tm.sistema.map((a) => agLinha({ ...a, ultimo: ult[a.id] }, true)).join("")}</table>` };
}
async function atualizarGer() {
  if (!$("#ger-cards")) return;
  const d = await dadosGer(); $("#ger-cards").innerHTML = d.cards; $("#ger-proc").innerHTML = d.proc; $("#ger-ag").innerHTML = d.ag;
}
async function pgGerenciador() {
  const [d, es] = await Promise.all([dadosGer(), api("/api/v3/escritorio")]);
  setTimeout(() => TIMERS.push(setInterval(atualizarGer, 2500)), 100);
  return cab("SISTEMA", "Gerenciador de tarefas", `<span class="rot">atualiza a cada 2,5 s</span>`) +
    `<div class="grade" id="ger-cards" style="grid-template-columns:repeat(4,minmax(0,1fr))">${d.cards}</div>
    <div class="grade g2" style="margin-top:14px;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
     <div class="cartao"><div class="topo"><h3>Escritório dos agentes</h3><span class="rot">${esc(es.ok ? "fork do Pixel Agents · ao vivo" : "escritório desligado")}</span></div>
       ${es.ok ? `<iframe src="${es.url}" style="width:100%;height:380px;border:0;border-radius:10px;background:#000"></iframe>` : `<div class="vazio">O serviço agenteos-escritorio não está no ar. <button class="btn peq" onclick="servico('agenteos-escritorio.service','start')">Iniciar</button></div>`}</div>
     <div class="cartao" id="ger-proc">${d.proc}</div></div>
    <div class="cartao" id="ger-ag" style="margin-top:14px">${d.ag}</div>`;
}
async function agAcao(id, acao) { await api("/api/v3/agente", { id, acao }); toast(`${id}: ${acao}`); rota(); }
function agTarefa(id) {
  modal(`<h2>Tarefa para ${esc(NOMES_V3[id] || id)}</h2><textarea id="tp" rows="4" style="width:100%" placeholder="ex.: crie uma API de tarefas com testes"></textarea><div class="linha" style="margin-top:10px"><span class="esp" style="flex:1"></span><button class="btn pri" id="te">Enviar</button></div>`,
    (m, fechar) => { $("#te", m).onclick = async () => { await api("/api/v3/agente/tarefa", { id, pedido: $("#tp", m).value }); fechar(); toast("tarefa enviada"); location.hash = "#/nos"; }; });
}
async function pararProc(pid) { try { await api("/api/v3/processo/parar", { pid }); toast("sinal enviado"); } catch (e) { toast(e.message); } rota(true); }

// ---------------------------------------------------------------- GANGORRA
function gangorraSvg(g, w = 520, h = 150) {
  const voce = g.voce_pct || 0, ia = (g.cpu_quota_pct || 0) / (g.cpus || 1);
  const ang = Math.max(-14, Math.min(14, (ia - voce) / 6)), cx = w / 2, cy = h * 0.62, L = w * 0.42;
  const x1 = cx - L * Math.cos(ang * Math.PI / 180), y1 = cy + L * Math.sin(ang * Math.PI / 180), x2 = cx + L * Math.cos(ang * Math.PI / 180), y2 = cy - L * Math.sin(ang * Math.PI / 180);
  const pequeno = h < 100;
  return `<svg width="100%" height="${h}" viewBox="0 0 ${w} ${h}"><polygon points="${cx - 14},${h - 4} ${cx + 14},${h - 4} ${cx},${cy + 4}" fill="#333"/>
   <line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#f2f2f2" stroke-width="${pequeno ? 3 : 5}" stroke-linecap="round" style="transition:all .6s"/>
   <rect x="${x1 - (pequeno ? 14 : 28)}" y="${y1 - (pequeno ? 22 : 44)}" width="${pequeno ? 28 : 56}" height="${pequeno ? 20 : 40}" rx="6" fill="#f2f2f2"/>
   <rect x="${x2 - (pequeno ? 14 : 28)}" y="${y2 - (pequeno ? 22 : 44)}" width="${pequeno ? 28 : 56}" height="${pequeno ? 20 : 40}" rx="6" fill="#ff2d2d"/>
   ${pequeno ? "" : `<text x="${x1}" y="${y1 - 18}" text-anchor="middle" font-family="Geist Mono" font-size="12" fill="#050505">VOCÊ</text><text x="${x2}" y="${y2 - 18}" text-anchor="middle" font-family="Geist Mono" font-size="12" fill="#fff">IA</text>
   <text x="${x1}" y="${y1 + 26}" text-anchor="middle" font-family="Doto" font-weight="900" font-size="22" fill="#f2f2f2">${Math.round(voce)}%</text><text x="${x2}" y="${y2 + 26}" text-anchor="middle" font-family="Doto" font-weight="900" font-size="22" fill="#ff2d2d">${Math.round(ia)}%</text>`}</svg>`;
}
async function pgGangorra() {
  const g = await api("/api/v3/gangorra"); const cfg = (ESTADO && (await api("/api/config")).gangorra) || {};
  const h = g.hist || [];
  return cab("INTELIGÊNCIA", "Gangorra de desempenho", `<span class="rot">${g.daemon ? "daemon ligado" : "daemon parado"} · modo ${esc(g.modo)}</span>`) +
   `<div class="grade g2" style="grid-template-columns:1.3fr 1fr"><div class="cartao">${gangorraSvg(g)}<p class="dim" style="font-size:13px">Quanto mais você usa o computador, menos a IA pode usar. Você sempre fica com pelo menos ${g.reserva?.cpu_pct ?? cfg.reserva_cpu_pct}% da CPU e ${bytes(g.reserva?.ram)} de RAM. A IA roda presa no <span class="mono">agenteos-ia.slice</span> (cgroups v2).</p></div>
    <div class="cartao mono" style="font-size:12.5px;line-height:1.9">CPUQuota da IA · <b>${g.cpu_quota_pct ?? "—"}%</b> de ${(g.cpus || 0) * 100}%<br>MemoryHigh · <b>${bytes(g.mem_high)}</b> · MemoryMax ${bytes(g.mem_max)}<br>IOWeight · ${g.io_peso ?? "—"}<br>
     IA usando agora · ${pct(g.ia_pct)} da CPU · ${bytes(g.ia_mem)}<br>Você usando · ${pct(g.voce_pct)}<br>Pressão (PSI 10 s) · cpu ${g.psi?.cpu ?? 0} · mem ${g.psi?.memoria ?? 0} · io ${g.psi?.io ?? 0}<br>
     llama.cpp recomendado · <b>${g.threads_rec ?? "—"} threads · ${g.ngl_rec ?? 0} camadas na GPU</b><br>llama.cpp rodando · ${g.llm?.threads ?? "—"} threads · ${g.llm?.ngl ?? 0} camadas · ${esc(g.llm?.modelo || "")}<br>VRAM livre · ${g.vram?.total ? bytes(g.vram.livre) + " de " + bytes(g.vram.total) : "sem GPU dedicada"}</div></div>
   <div class="grade g2" style="margin-top:14px"><div class="cartao"><div class="topo"><span class="rot">VOCÊ × IA (CPU, últimos 2 min)</span></div>${spark(h.map((x) => x.cpu - x.ia_cpu), 520, 70)}${spark(h.map((x) => x.ia_cpu), 520, 70, "#ff2d2d")}</div>
    <div class="cartao"><h3>Ajustes</h3><label>Modo</label><select id="gm"><option value="auto" ${g.modo === "auto" ? "selected" : ""}>automático (gangorra)</option><option value="manual" ${g.modo === "manual" ? "selected" : ""}>fixo no teto</option></select>
     <label>Reserva mínima de CPU para você (%)</label><input id="gr" type="number" value="${cfg.reserva_cpu_pct ?? 25}"><label>Reserva de RAM para você (MB)</label><input id="gram" type="number" value="${cfg.reserva_ram_mb ?? 1536}">
     <label>Teto da IA (% da CPU)</label><input id="gt" type="number" value="${cfg.teto_ia_pct ?? 75}"><div class="linha" style="margin-top:10px"><button class="btn pri" onclick="salvarGang()">Salvar</button></div></div></div>
   <div class="cartao" style="margin-top:14px"><h3>Decisões recentes</h3>${(g.decisoes || []).slice().reverse().slice(0, 10).map((d) => `<div class="mono" style="font-size:12px;padding:2px 0"><span class="dim">${hora(d.ts)}</span> ${esc(d.texto)}</div>`).join("") || `<div class="dim">nenhuma ainda</div>`}</div>`;
}
async function salvarGang() { await api("/api/v3/gangorra", { modo: $("#gm").value, reserva_cpu_pct: +$("#gr").value, reserva_ram_mb: +$("#gram").value, teto_ia_pct: +$("#gt").value }); toast("Gangorra ajustada"); rota(); }

// ---------------------------------------------------------------- WIDGETS DA IA
async function pgWidgets() {
  const w = await api("/api/v3/widgets");
  return cab("INTELIGÊNCIA", "Widgets da IA", `<span class="rot">${w.coder ? "modelo de código no ar · " + esc(w.modelo.modelo || "") : "modelo de código parado — usa o LLM local"}</span>`) +
   `<div class="cartao"><h3>Peça um widget</h3><p class="dim" style="font-size:13px">A IA de código (Qwen2.5-Coder, rodando local) transforma o pedido numa <b>spec JSON validada</b> — nunca em código — e o motor desenha na área de trabalho.</p>
    <div class="linha"><input id="wp" class="esp" style="flex:1" placeholder="ex.: um gráfico da memória, atalhos para terminal e Finder…"><button class="btn pri" id="wg" onclick="gerarWidget()">Gerar</button></div>
    <div class="linha" style="margin-top:10px">${w.sugestoes.map((s) => `<button class="btn peq" onclick="$('#wp').value=this.textContent;gerarWidget()">${esc(s)}</button>`).join("")}</div><div id="wr" class="mono" style="font-size:12px;margin-top:10px"></div></div>
   <div class="grade" style="margin-top:14px">${w.widgets.map((x) => `<div class="cartao"><div class="topo"><b>${esc(x.titulo)}</b><button class="btn peq red" onclick="remWidget('${x.id}')">Remover</button></div>
     <div class="mono" style="font-size:11.5px;line-height:1.7">${esc(x.tipo)} · fonte <b>${esc(x.fonte)}</b> · a cada ${x.atualizar_s}s · ${esc(x.posicao)}<br><span class="dim">pedido:</span> ${esc(x.pedido || "")}<br><span class="dim">por quê:</span> ${esc(x.motivo || "")}<br><span class="dim">${esc(x.origem || "")} · ${esc(x.modelo || "")} · ${x.seg ?? "?"} s</span></div></div>`).join("") || `<div class="vazio">Nenhum widget ainda.</div>`}</div>`;
}
async function gerarWidget() {
  const p = $("#wp").value.trim(); if (!p) return; $("#wg").disabled = true; $("#wr").textContent = "o modelo de código está escrevendo a spec…";
  try { const s = await api("/api/v3/widgets/gerar", { pedido: p }); $("#wr").innerHTML = `<pre style="white-space:pre-wrap">${esc(JSON.stringify(s, null, 1))}</pre>`; setTimeout(rota, 1800); }
  catch (e) { $("#wr").textContent = "falhou: " + e.message; } $("#wg").disabled = false;
}
async function remWidget(id) { await api("/api/v3/widgets/remover", { id }); rota(); }

// ---------------------------------------------------------------- MODO DE NÓS
const NOS = { evs: [] };
async function pgNos() {
  NOS.evs = (await api("/api/eventos?desde=" + (Date.now() / 1000 - 1800))).filter((e) => e.agente && e.tipo !== "telemetria").slice(-80);
  setTimeout(() => { desenharNos(); FONTE = new EventSource("/api/eventos/stream"); FONTE.onmessage = (m) => { NOS.evs.push(JSON.parse(m.data)); NOS.evs = NOS.evs.slice(-80); desenharNos(); }; }, 30);
  return cab("SISTEMA", "Modo de nós", `<span class="rot">cada comando e cada passo de um agente vira um nó · ao vivo</span>`) + `<div class="cartao" style="overflow:auto"><div id="nos"></div></div>`;
}
function desenharNos() {
  const el = $("#nos"); if (!el) return;
  const ags = [...new Set(NOS.evs.map((e) => e.agente))]; const col = 190, linha = 62, top = 40;
  const pos = NOS.evs.map((e, i) => ({ e, x: 20 + ags.indexOf(e.agente) * col, y: top + i * linha }));
  const porTarefa = {}; const arestas = [];
  pos.forEach((p, i) => {
    const k = p.e.tarefa || null;
    if (k && porTarefa[k] !== undefined) arestas.push([porTarefa[k], i, "#ff2d2d"]); else if (i > 0 && !k && pos[i - 1].e.agente === p.e.agente) arestas.push([i - 1, i, "#333"]);
    if (k) porTarefa[k] = i;
    if (p.e.para) { const alvo = pos.findIndex((q, j) => j > i && q.e.agente === p.e.para); if (alvo > 0) arestas.push([i, alvo, "#ff2d2d"]); }
  });
  const W = Math.max(600, ags.length * col + 40), H = top + pos.length * linha + 20;
  const corTipo = (t) => (t === "erro" ? "#ff8a00" : ["fim", "pronto"].includes(t) ? "#f2f2f2" : ["executando", "trabalhando", "pensando"].includes(t) ? "#ff2d2d" : "#666");
  el.innerHTML = `<svg width="${W}" height="${H}">${ags.map((a, i) => `<text x="${20 + i * col}" y="20" font-family="Geist Mono" font-size="11" fill="#999" letter-spacing="2">${esc((NOMES_V3[a] || a).toUpperCase())}</text><line x1="${20 + i * col + 8}" y1="28" x2="${20 + i * col + 8}" y2="${H}" stroke="#151515"/>`).join("")}
    ${arestas.map(([a, b, c]) => `<path d="M${pos[a].x + 80},${pos[a].y + 40} C${pos[a].x + 80},${pos[a].y + 60} ${pos[b].x + 80},${pos[b].y - 20} ${pos[b].x + 80},${pos[b].y}" stroke="${c}" stroke-width="1.5" fill="none" marker-end="url(#seta)"/>`).join("")}
    <defs><marker id="seta" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="#ff2d2d"/></marker></defs>
    ${pos.map(({ e, x, y }) => `<g><rect x="${x}" y="${y}" width="170" height="40" rx="8" fill="#0d0d0d" stroke="${corTipo(e.tipo)}"/><circle cx="${x + 12}" cy="${y + 13}" r="3.5" fill="${corTipo(e.tipo)}"/>
      <text x="${x + 22}" y="${y + 16}" font-family="Geist Mono" font-size="9.5" fill="#888">${esc(e.tipo)} · ${hora(e.ts)}${e.ferramenta ? " · " + esc(e.ferramenta) : ""}</text>
      <text x="${x + 10}" y="${y + 31}" font-family="Geist" font-size="11" fill="#eee">${esc((e.texto || "").slice(0, 28))}</text><title>${esc(e.texto || "")}</title></g>`).join("")}</svg>`;
  const pg = $("#pg"); if (pg && pg.scrollHeight - pg.scrollTop - pg.clientHeight < 300) pg.scrollTop = pg.scrollHeight;
}

// ---------------------------------------------------------------- INSTALADOR REMOVIDO?
async function pgSistema() {
  const v = await api("/api/v3/instalador");
  return cab("AJUSTES", "O instalador foi removido?", v.itens ? `<span class="big" style="font-size:26px;color:${v.falhas ? "#ff8a00" : "#f2f2f2"}">${v.falhas ? v.falhas + " PENDÊNCIA(S)" : "TUDO LIMPO"}</span>` : "") +
    (v.itens ? `<div class="cartao"><table class="tabela" style="width:100%;font-size:12.5px">${v.itens.map((i) => `<tr><td>${ponto(i.ok)}</td><td class="mono">${esc(i.item)}</td><td class="dim">${esc(i.det)}</td></tr>`).join("")}</table></div>` : `<div class="vazio">${esc(v.erro || "")}</div>`);
}

Object.assign(ROTAS, { gerenciador: pgGerenciador, gangorra: pgGangorra, widgets: pgWidgets, nos: pgNos, sistema: pgSistema });
Object.assign(TITULOS, { gerenciador: "Gerenciador de tarefas", gangorra: "Gangorra", widgets: "Widgets da IA", nos: "Modo de nós", sistema: "Instalador removido?" });
window.addEventListener("hashchange", () => { if (location.hash.replace(/^#\/?/, "") === "gangorra") TIMERS.push(setInterval(() => rota(true), 3000)); });
if (location.hash.replace(/^#\/?/, "") === "gangorra") setTimeout(() => TIMERS.push(setInterval(() => rota(true), 3000)), 500);

// ---------------------------------------------------------------- PRIMEIRO BOOT (OOBE 0.3)
PASSOS_OOBE.splice(0, PASSOS_OOBE.length, "boas", "usuario", "nome", "logo", "cerebro", "voz", "contas", "agentes", "stack", "escopo", "perfis", "privacidade", "resumo", "final");
const PULAR = { stack: () => !(OOBE.escolha.perfis_time || []).includes("programador"), escopo: () => !(OOBE.escolha.perfis_time || []).includes("hacking") };
const pgOobe02 = pgOobe, coletar02 = oobeColetar;
const PERFIS_V3 = [["programador", "PROGRAMADOR", "Time de IA de back-end e front-end. Instala o editor, git, Node e Python.", "agentes"],
                   ["hacking", "HACKING ÉTICO", "Agente de segurança estilo agente de código, com Wireshark e nmap — só no SEU laboratório.", "config"]];
async function pgOobeV3() {
  if (!OOBE.d) await pgOobe02();
  const e = OOBE.escolha, p = PASSOS_OOBE[OOBE.passo];
  e.perfis_time = e.perfis_time || []; e.usuario_dados = e.usuario_dados || { nome: "", apelido: e.usuario || "", email: "", cidade: "" };
  e.stack = e.stack || { foco: "full-stack", backend: "Python (FastAPI)", frontend: "React" }; e.ferramentas = e.ferramentas || ["vscodium", "node", "python"];
  let corpo = null, txtProx = "Continuar";
  if (p === "usuario") corpo = `<div class="rot">1 · VOCÊ</div><h1 style="margin:10px 0 20px">Primeiro, sobre você</h1><label>Nome completo</label><input id="uu" value="${esc(e.usuario_dados.nome)}" placeholder="Renan Barbono">
    <label>Como os agentes devem chamar você</label><input id="ua" value="${esc(e.usuario_dados.apelido)}" placeholder="Renan"><label>E-mail (opcional, fica só neste computador)</label><input id="ue" value="${esc(e.usuario_dados.email)}">
    <label>Cidade (para clima e agenda)</label><input id="uc" value="${esc(e.usuario_dados.cidade)}" placeholder="Varginha">`;
  if (p === "agentes") corpo = `<div class="rot">8 · TIME DE AGENTES</div><h1 style="margin:10px 0 8px">Que time de agentes você quer?</h1><p class="dim">Cada perfil cria agentes com prompt e ferramentas próprios e instala os pacotes que eles usam. Pode escolher mais de um — ou nenhum.</p>
    <div class="opcoes" style="grid-template-columns:repeat(2,1fr)">${PERFIS_V3.map(([id, n, d, gl]) => `<div class="opcao ${e.perfis_time.includes(id) ? "sel" : ""}" onclick="const a=OOBE.escolha.perfis_time;a.includes('${id}')?a.splice(a.indexOf('${id}'),1):a.push('${id}');rota()">${glifo(gl, 44)}<div class="big" style="font-size:24px;margin-top:6px">${n}</div><p style="font-size:12.5px">${d}</p></div>`).join("")}</div>`;
  if (p === "stack") { const F = [["vscodium", "VSCodium"], ["vscode", "VS Code (Microsoft)"], ["node", "Node.js + npm"], ["python", "Python + venv"], ["docker", "Docker"], ["sqlite", "SQLite"], ["java", "Java (JDK)"]];
    corpo = `<div class="rot">8.1 · PROGRAMADOR</div><h1 style="margin:10px 0 14px">Qual é a sua stack?</h1><label>Foco do time</label><select id="sf">${["full-stack", "back-end", "front-end"].map((x) => `<option ${x === e.stack.foco ? "selected" : ""}>${x}</option>`).join("")}</select>
     <label>Back-end</label><input id="sb" value="${esc(e.stack.backend)}"><label>Front-end</label><input id="sfr" value="${esc(e.stack.frontend)}"><label>Ferramentas para instalar</label>
     <div class="linha">${F.map(([k, n]) => `<label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd;margin:0 14px 0 0"><input type="checkbox" class="sfe" value="${k}" style="width:auto" ${e.ferramentas.includes(k) ? "checked" : ""}> ${n}</label>`).join("")}</div>
     <p class="dim" style="font-size:12px">O time: <b>Arquiteto</b> (divide o trabalho), <b>Back-end</b> e <b>Front-end</b>, conforme o foco. Git sempre vai junto.</p>`; }
  if (p === "escopo") corpo = `<div class="rot">8.2 · HACKING ÉTICO</div><h1 style="margin:10px 0 14px">Qual é o seu laboratório?</h1><p>O agente <b>Sentinela</b> só varre, captura e testa o que estiver no escopo abaixo. Coloque <b>apenas redes e máquinas que são suas</b> ou que você tem autorização por escrito para testar.</p>
    <label>Escopo autorizado (IPs ou redes, separados por vírgula)</label><input id="es" value="${esc(e.escopo || "127.0.0.1, 192.168.122.0/24")}">
    <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd"><input type="checkbox" id="eok" style="width:auto" ${e.etica ? "checked" : ""}> Confirmo que vou usar só no meu laboratório e para fins legais e educativos.</label>`;
  if (p === "resumo") { const r = await pgOobe02(); return r.replace("APRENDER ·", `TIME · ${esc(e.perfis_time.join(", ") || "nenhum")}${e.perfis_time.includes("programador") ? " · " + esc(e.stack.foco) + " · " + esc(e.ferramentas.join(", ")) : ""}${e.perfis_time.includes("hacking") ? " · escopo " + esc(e.escopo) : ""}<br>VOCÊ · ${esc(e.usuario_dados.nome || e.usuario_dados.apelido)}<br>APRENDER ·`).replace("Configurar agora", "Montar o sistema"); }
  if (p === "final") { setTimeout(iniciarPrimeiroBoot, 50); corpo = `<div class="rot">MONTANDO</div><h1 style="margin:10px 0 16px">Estamos trabalhando…</h1><p>A tela vai travar enquanto o sistema é montado. No fim ele reinicia sozinho.</p>`; }
  if (corpo === null) return (await pgOobe02()).replace(/AGENTE\/OS 0\.2/g, "AGENTE/OS 0.3");
  const pts = PASSOS_OOBE.map((_, i) => `<span class="${i < OOBE.passo ? "on" : i === OOBE.passo ? "at" : ""}"></span>`).join("");
  return `<div class="oobe"><div class="oobe-caixa"><div class="linha"><img src="/logos/${esc(e.logo)}-48.png" style="width:26px"><span class="rot">AGENTE/OS 0.3 · PRIMEIRO BOOT</span></div><div class="corpo" style="margin-top:18px">${corpo}</div>
    <div class="oobe-pe"><div class="pontos">${pts}</div><span class="esp"></span>${p !== "final" ? `<button class="btn" onclick="oobeVoltar()">Voltar</button>` : ""}<button class="btn pri" id="oprox" ${p === "final" ? "disabled" : ""} onclick="oobeProx()">${txtProx}</button></div></div></div>`;
}
oobeColetar = function () {
  const e = OOBE.escolha, p = PASSOS_OOBE[OOBE.passo];
  if (p === "usuario") { e.usuario_dados = { nome: $("#uu").value.trim(), apelido: $("#ua").value.trim(), email: $("#ue").value.trim(), cidade: $("#uc").value.trim() }; e.usuario = e.usuario_dados.apelido || e.usuario_dados.nome.split(" ")[0]; }
  else if (p === "stack") { e.stack = { foco: $("#sf").value, backend: $("#sb").value.trim(), frontend: $("#sfr").value.trim() }; e.ferramentas = $$(".sfe").filter((x) => x.checked).map((x) => x.value); }
  else if (p === "escopo") { e.escopo = $("#es").value.trim(); e.etica = $("#eok").checked; }
  else if (p !== "agentes" && p !== "resumo" && p !== "final") coletar02();
};
oobeProx = function () {
  if (PASSOS_OOBE[OOBE.passo] === "escopo") { oobeColetar(); if (!OOBE.escolha.etica) { toast("Confirme o uso ético para criar o agente de segurança"); return; } }
  oobeColetar(); do OOBE.passo++; while (PULAR[PASSOS_OOBE[OOBE.passo]]?.()); rota();
};
oobeVoltar = function () { oobeColetar(); do OOBE.passo--; while (OOBE.passo > 0 && PULAR[PASSOS_OOBE[OOBE.passo]]?.()); rota(); };
async function iniciarPrimeiroBoot() {
  const e = OOBE.escolha; const corpo = { ...e, baixar: e.baixar ? { repo: e.baixar.repo, arquivo: e.baixar.arquivo } : null };
  try { await api("/api/v3/primeiro-boot/iniciar", corpo); setTimeout(() => window.close(), 4000); } catch (err) { toast("falhou: " + err.message); }
}
ROTAS.oobe = pgOobeV3;
rota();
