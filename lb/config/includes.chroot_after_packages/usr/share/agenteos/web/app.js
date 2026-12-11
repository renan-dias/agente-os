// AGENTE/OS 0.3 — Central: painéis, gerenciador de modelos, Pixel Agents, configurações e o OOBE.
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
async function api(p, dados) {
  const r = await fetch(p, dados === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json", "X-AgenteOS": "1" }, body: JSON.stringify(dados) });
  const j = await r.json(); if (j && j.erro && !r.ok) throw new Error(j.erro); return j;
}
const bytes = (b) => !b ? "—" : b > 1e9 ? (b / 1e9).toFixed(1).replace(".", ",") + " GB" : b > 1e6 ? (b / 1e6).toFixed(0) + " MB" : (b / 1e3).toFixed(0) + " KB";
const hora = (ts) => new Date(ts * 1000).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
const dataHora = (iso) => new Date(iso).toLocaleString("pt-BR", { weekday: "short", day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
function toast(m) { const d = document.createElement("div"); d.className = "toast"; d.textContent = m; document.body.appendChild(d); setTimeout(() => d.remove(), 2600); }
function modal(html, aoMontar) {
  const f = document.createElement("div"); f.className = "modal-fundo"; f.innerHTML = `<div class="modal">${html}</div>`;
  f.addEventListener("click", (e) => { if (e.target === f) f.remove(); }); document.body.appendChild(f); aoMontar && aoMontar(f.firstChild, () => f.remove()); return f;
}
let ESTADO = null, TIMERS = [], FONTE = null;
function limpar() { TIMERS.forEach(clearInterval); TIMERS = []; if (FONTE) { FONTE.close(); FONTE = null; } }
const NOMES_AG = { nucleo: "Núcleo", escritor: "Escritor", navegador: "Navegador", olho: "Olho", maos: "Mãos", voz: "Voz", ouvido: "Ouvido", agendador: "Agendador", aprendiz: "Aprendiz" };

const MENU = [
  ["SISTEMA", [["inicio", "Início", "inicio"], ["agentes", "Agentes", "agentes"], ["pixel", "Pixel Agents", "pixel"]]],
  ["ORGANIZAÇÃO", [["tarefas", "Tarefas (cron)", "tarefas"], ["agenda", "Agenda", "agenda"], ["rotinas", "Rotinas", "rotinas"], ["aprendizado", "Aprendizado", "aprender"]]],
  ["INTELIGÊNCIA", [["modelos", "Modelos", "modelos"], ["navegadores", "Navegadores", "web"]]],
  ["AJUSTES", [["config", "Configurações", "config"], ["perfis", "Perfis do sistema", "perfis"]]],
];

function casca(rota, conteudo) {
  const a = ESTADO?.agente || { nome: "Agente", logo: "1-orbe" };
  return `<div class="layout"><nav class="lateral">
    <div class="marca"><img src="/logos/${esc(a.logo)}-128.png" alt=""><div><b>${esc(a.nome.toUpperCase())}</b><small>AGENTE/OS ${ESTADO?.versao || ""}</small></div></div>
    ${MENU.map(([g, itens]) => `<div class="grupo">${g}</div>` + itens.map(([id, nome, gl]) => `<a class="item ${rota === id ? "ativo" : ""}" href="#/${id}">${glifo(gl, 16)}<span>${nome}</span></a>`).join("")).join("")}
    <div class="esp" style="flex:1"></div>
    <div class="item" onclick="api('/api/abrir',{app:'barra'})">${glifo("mais", 16)}<span>Abrir a barra</span><span class="n">⇧ shake</span></div>
  </nav><main class="principal" id="pg">${conteudo}</main></div>`;
}
function cab(rotulo, titulo, extra = "") { return `<div class="cab"><div><div class="rot">${rotulo}</div><h1>${titulo}</h1></div><div class="esp"></div>${extra}</div>`; }
const ponto = (ok, pulsa) => `<span class="ponto ${ok ? "on" : "red"} ${pulsa ? "pulsa" : ""}"></span>`;

// ---------------------------------------------------------------- INÍCIO
async function pgInicio() {
  const [st, ag, ap, ags] = await Promise.all([api("/api/estado"), api("/api/agenda"), api("/api/aprendizado").catch(() => ({ sugestoes: [] })), api("/api/agentes")]);
  const h = new Date().getHours(), saud = h < 12 ? "Bom dia" : h < 18 ? "Boa tarde" : "Boa noite";
  const ram = 100 - (st.ram.livre / st.ram.total) * 100, disco = 100 - (st.disco.livre / st.disco.total) * 100;
  const prox = ag.filter((e) => new Date(e.inicio) >= new Date(Date.now() - 36e5)).slice(0, 4);
  const evs = await api("/api/eventos?desde=0");
  return cab("PAINEL", `${saud}${st.usuario ? ", " + esc(st.usuario) : ""}.`, `<button class="btn" onclick="api('/api/abrir',{app:'barra'})">Chacoalhe o mouse ou clique aqui</button>`) + `
  <div class="grade">
    <div class="cartao claro" style="grid-column: span 2"><div class="topo"><span class="rot" style="color:#555">SEU AGENTE</span><span class="rot" style="color:#555">${st.llm.modo === "nuvem" ? "NUVEM · " + esc(st.llm.nuvem.provedor) : "IA LOCAL"}</span></div>
      <div class="linha"><img src="/logos/${esc(st.agente.logo)}-128.png" style="width:86px;height:86px;border-radius:50%;background:#000">
      <div><div class="big" style="color:#050505">${esc(st.agente.nome.toUpperCase())}</div>
      <div class="mono" style="font-size:12px;margin-top:6px">${esc(st.llm.modelo)}</div></div></div>
      <div class="linha" style="margin-top:12px;gap:16px;font-family:'Geist Mono';font-size:11px">
        <span>${ponto(st.nucleo.ok)} NÚCLEO</span><span>${ponto(st.llm.ok)} LLM</span><span>${ponto(st.voz.ok)} VOZ</span><span>${ponto(st.ouvido.ok)} OUVIDO</span><span>${ponto(st.navegador_agentico)} NAV. AGÊNTICO</span></div></div>
    <div class="cartao" style="text-align:center">${anel(st.cpu, 130, 36, Math.round(st.cpu) + "%", "CPU · " + st.nucleos + " NÚCLEOS")}</div>
    <div class="cartao" style="text-align:center">${anel(ram, 130, 36, Math.round(ram) + "%", "RAM · " + bytes(st.ram.total))}</div>
    <div class="cartao" style="text-align:center">${anel(disco, 130, 36, bytes(st.disco.livre).replace(" ", ""), "LIVRE NO DISCO")}</div>
    <div class="cartao"><div class="topo"><span class="rot">AGENDA</span><a class="rot" href="#/agenda">ABRIR ›</a></div>
      ${prox.length ? prox.map((e) => `<div class="ev"><span class="t">${new Date(e.inicio).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</span><span>${esc(e.titulo)}<br><span class="dim" style="font-size:12px">${new Date(e.inicio).toLocaleDateString("pt-BR", { weekday: "long", day: "2-digit", month: "short" })}</span></span></div>`).join("") : `<p class="dim">Nada marcado. Peça ao agente: “marque reunião amanhã às 10h”.</p>`}</div>
    <div class="cartao"><div class="topo"><span class="rot">AGENTES TRABALHANDO</span><a class="rot" href="#/pixel">VER ›</a></div>
      ${ags.agentes.map((a) => `<div class="linha" style="padding:3px 0;flex-wrap:nowrap;min-width:0">${ponto(a.estado !== "trabalhando", a.estado === "trabalhando")}<span style="min-width:90px;flex:none">${a.nome}</span><span class="dim" style="font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1">${esc(a.ultimo?.texto || a.papel)}</span></div>`).join("")}</div>
    <div class="cartao"><div class="topo"><span class="rot">O SISTEMA APRENDEU</span><a class="rot" href="#/aprendizado">VER ›</a></div>
      ${ap.sugestoes.length ? ap.sugestoes.slice(0, 3).map((s) => `<h3>${esc(s.titulo)}</h3><p class="dim" style="margin:0 0 8px;font-size:12px">${esc(s.motivo)}</p>`).join("") : `<p class="dim">Use o computador normalmente: o Aprendiz registra os apps e sugere rotinas aqui.</p>`}</div>
    <div class="cartao" style="grid-column: span 2"><div class="topo"><span class="rot">ATIVIDADE RECENTE</span><a class="rot" href="#/agentes">TUDO ›</a></div>
      ${evs.slice(-7).reverse().map((e) => `<div class="ev"><span class="t">${hora(e.ts)}</span><span class="a">${NOMES_AG[e.agente] || e.agente}</span><span>${esc(e.texto || e.tipo)}</span></div>`).join("") || `<p class="dim">Sem eventos ainda.</p>`}</div>
  </div>`;
}

// ---------------------------------------------------------------- AGENTES
async function pgAgentes() {
  const [d, n] = await Promise.all([api("/api/agentes"), api("/api/nucleo")]);
  setTimeout(() => {
    const lista = $("#evlista"); if (!lista) return;
    api("/api/eventos?desde=0").then((evs) => evs.slice(-60).forEach(add));
    function add(e) { const div = document.createElement("div"); div.className = "ev"; div.innerHTML = `<span class="t">${hora(e.ts)}</span><span class="a">${NOMES_AG[e.agente] || e.agente}</span><span><span class="pilula ${e.tipo === "erro" ? "red" : ""}">${esc(e.tipo)}</span> ${esc(e.texto)}</span>`; lista.prepend(div); while (lista.children.length > 120) lista.lastChild.remove(); }
    FONTE = new EventSource("/api/eventos/stream"); FONTE.onmessage = (m) => add(JSON.parse(m.data));
  });
  return cab("DASHBOARD", "Agentes", `<a class="btn" href="#/pixel">${glifo("pixel", 14)} Ver no Pixel Agents</a>`) + `
  <div class="grade">${d.agentes.map((a) => `<div class="cartao"><div class="topo"><span class="rot">${esc(a.papel)}</span>${a.estado === "trabalhando" ? '<span class="pilula red">trabalhando</span>' : '<span class="pilula">ocioso</span>'}</div>
     <h2>${a.nome.toUpperCase()}</h2>
     <p class="dim" style="font-size:12px;min-height:34px">${a.ultimo ? hora(a.ultimo.ts) + " · " + esc(a.ultimo.texto || a.ultimo.tipo) : "sem atividade registrada"}</p>
     ${a.unidade ? `<div class="linha"><span class="mono" style="font-size:11px">${ponto(a.servico === "ativo")} ${esc(a.unidade)}</span><span class="esp"></span><button class="btn peq" onclick="servico('${a.unidade}','restart')">Reiniciar</button></div>` : ""}</div>`).join("")}</div>
  <div class="grade g2" style="margin-top:14px">
    <div class="cartao"><div class="topo"><span class="rot">NÚCLEO · FORK NATIVO DO OPENCLAW</span>${ponto(n.ok)}</div>
      <p>O Núcleo é o agente principal: roda como serviço do usuário (<span class="mono">agenteos-nucleo.service</span>), tem ferramentas para navegador, arquivos, terminal, agenda e para o mouse e o teclado.</p>
      <p class="mono dim" style="font-size:12px">${esc(n.versao || "versão indisponível")}</p>
      <div class="linha"><button class="btn pri" onclick="api('/api/abrir',{app:'nucleo-painel'})">Abrir painel do Núcleo</button><button class="btn" onclick="servico('agenteos-nucleo.service','restart')">Reiniciar</button></div></div>
    <div class="cartao"><div class="topo"><span class="rot">O QUE O NAVEGADOR AGÊNTICO ESTÁ VENDO</span>${ponto(d.abas.length > 0)}</div>
      ${d.abas.length ? d.abas.map((t) => `<div class="ev"><span class="a">ABA</span><span>${esc(t.titulo)}<br><span class="dim mono" style="font-size:11px">${esc(t.url)}</span></span></div>`).join("") : `<p class="dim">Navegador agêntico fechado.</p><button class="btn" onclick="api('/api/abrir',{app:'navegador-agentico'})">Abrir navegador agêntico</button>`}</div>
  </div>
  <div class="cartao" style="margin-top:14px"><div class="topo"><span class="rot">EVENTOS AO VIVO</span><span class="ponto red pulsa"></span></div><div id="evlista" style="max-height:420px;overflow:auto"></div></div>`;
}
async function servico(u, acao) { const r = await api("/api/servico", { unidade: u, acao }); toast(`${u}: ${r.ativo ? "ativo" : "parado"}`); rota(); }

// ---------------------------------------------------------------- PIXEL AGENTS
async function pgPixel() {
  setTimeout(() => {
    const log = $("#pxlog");
    FONTE = PixelAgents.montar($("#px"), (e) => { const d = document.createElement("div"); d.className = "ev"; d.innerHTML = `<span class="t">${hora(e.ts)}</span><span class="a">${NOMES_AG[e.agente] || e.agente}</span><span>${esc(e.texto || e.tipo)}</span>`; log.prepend(d); while (log.children.length > 80) log.lastChild.remove(); });
    api("/api/eventos?desde=0").then((evs) => evs.slice(-25).forEach((e) => { const d = document.createElement("div"); d.className = "ev"; d.innerHTML = `<span class="t">${hora(e.ts)}</span><span class="a">${NOMES_AG[e.agente] || e.agente}</span><span>${esc(e.texto || e.tipo)}</span>`; log.prepend(d); }));
  });
  return cab("AO VIVO", "Pixel Agents", `<button class="btn" onclick="demoPixel()">Testar com uma tarefa</button>`) + `
  <div class="pixel-wrap"><canvas id="px"></canvas><div class="pixel-lado">
    <div class="cartao"><div class="rot">COMO LER</div><p style="font-size:12.5px;margin:6px 0 0">Cada boneco é um agente real do sistema. Quando ele trabalha, o monitor acende e o balão mostra o evento. O pacote vermelho é o Núcleo delegando para outro agente. O servidor “LLM” pisca quando o modelo está pensando.</p></div>
    <div class="log" id="pxlog"></div></div></div>`;
}
async function demoPixel() {
  toast("Pedindo ao agente um texto curto…");
  api("/api/conversar", { texto: "Escreva uma frase curta de boas-vindas para a turma de Desenvolvimento de Sistemas.", modo: "rapido" }).then((r) => { if (r.texto) api("/api/voz/falar", { texto: r.texto }); });
}

// ---------------------------------------------------------------- TAREFAS (cron)
const PRESETS = [["0 8 * * *", "todo dia às 08:00"], ["30 7 * * 1-5", "dias úteis às 07:30"], ["0 * * * *", "a cada hora"], ["*/15 * * * *", "a cada 15 minutos"], ["0 18 * * 5", "sextas às 18:00"], ["@reboot", "ao ligar o computador"]];
const TIPOS = [["agente", "Pedir ao agente"], ["comando", "Rodar comando"], ["falar", "Falar em voz alta"], ["notificar", "Notificação"], ["abrir", "Abrir app"], ["rotina", "Rodar rotina"]];
function descCron(c) { const p = PRESETS.find((x) => x[0] === c); return p ? p[1] : c; }
async function pgTarefas() {
  const d = await api("/api/tarefas");
  return cab("AGENDADOR", "Tarefas", `<button class="btn pri" onclick="editarTarefa()">+ Nova tarefa</button>`) + `
  <div class="cartao">${d.tarefas.length ? `<table><tr><th>Ativa</th><th>Nome</th><th>Quando</th><th>Ação</th><th></th></tr>
    ${d.tarefas.map((t) => `<tr><td><span class="ponto ${t.ativa ? "on" : ""}"></span></td><td><b>${esc(t.nome)}</b></td><td class="mono" style="font-size:12px">${esc(descCron(t.quando))}<br><span class="dim">${esc(t.quando)}</span></td>
      <td><span class="pilula">${esc((TIPOS.find((x) => x[0] === t.acao.tipo) || [0, t.acao.tipo])[1])}</span> <span class="dim">${esc(String(t.acao.valor).slice(0, 60))}</span></td>
      <td style="text-align:right;white-space:nowrap"><button class="btn peq" onclick="api('/api/tarefas/executar',{id:'${t.id}'}).then(()=>toast('Executando…'))">${glifo("play", 10)} Rodar</button>
      <button class="btn peq" onclick='editarTarefa(${JSON.stringify(t).replace(/'/g, "&#39;")})'>Editar</button>
      <button class="btn peq red" onclick="api('/api/tarefas',{id:'${t.id}',remover:true}).then(rota)">×</button></td></tr>`).join("")}</table>`
    : `<div class="vazio">Nenhuma tarefa. Crie uma — por exemplo, “todo dia às 08:00, pedir ao agente um resumo das notícias de tecnologia”.</div>`}</div>
  <div class="grade g2" style="margin-top:14px">
    <div class="cartao"><div class="rot">HISTÓRICO</div>${d.historico.length ? d.historico.map((h) => `<div class="ev"><span class="t">${hora(h.ts)}</span><span class="a">${h.tipo}</span><span>${ponto(h.ok)} ${esc(h.nome)}<br><span class="dim mono" style="font-size:11px">${esc(String(h.saida).slice(0, 140))}</span></span></div>`).join("") : `<p class="dim">Nada executado ainda.</p>`}</div>
    <div class="cartao"><div class="rot">CRONTAB DO USUÁRIO (GERADO)</div><div class="log">${esc(d.crontab || "(vazio)")}</div><p class="dim" style="font-size:12px">O painel só mexe no bloco “AGENTE/OS”; o resto do seu crontab fica intacto.</p></div></div>`;
}
function editarTarefa(t) {
  t = t || { nome: "", quando: "0 8 * * *", acao: { tipo: "agente", valor: "" }, ativa: true };
  modal(`<h2>${t.id ? "Editar" : "Nova"} tarefa</h2>
    <label>Nome</label><input id="tn" value="${esc(t.nome)}" placeholder="Resumo da manhã">
    <label>Quando</label><div class="linha"><select id="tp" style="width:220px"><option value="">personalizado…</option>${PRESETS.map((p) => `<option value="${p[0]}" ${p[0] === t.quando ? "selected" : ""}>${p[1]}</option>`).join("")}</select><input id="tq" class="esp" value="${esc(t.quando)}" style="width:auto"></div>
    <p class="dim mono" style="font-size:11px">Formato cron: minuto hora dia mês dia-da-semana (ex.: 30 7 * * 1-5)</p>
    <label>Ação</label><select id="tt">${TIPOS.map((x) => `<option value="${x[0]}" ${x[0] === t.acao.tipo ? "selected" : ""}>${x[1]}</option>`).join("")}</select>
    <label>Detalhe</label><textarea id="tv" placeholder="Texto, comando ou pedido">${esc(t.acao.valor)}</textarea>
    <label><input type="checkbox" id="ta" ${t.ativa ? "checked" : ""} style="width:auto"> ativa</label>
    <div class="linha" style="margin-top:14px"><span class="esp"></span><button class="btn" id="cx">Cancelar</button><button class="btn pri" id="ok">Salvar</button></div>`, (m, fechar) => {
    $("#tp", m).onchange = (e) => { if (e.target.value) $("#tq", m).value = e.target.value; };
    $("#cx", m).onclick = fechar;
    $("#ok", m).onclick = async () => { try { await api("/api/tarefas", { id: t.id, nome: $("#tn", m).value || "Tarefa", quando: $("#tq", m).value, acao: { tipo: $("#tt", m).value, valor: $("#tv", m).value }, ativa: $("#ta", m).checked }); fechar(); toast("Tarefa salva e crontab atualizado"); rota(); } catch (e) { toast(e.message); } };
  });
}

// ---------------------------------------------------------------- AGENDA
let MES = new Date();
async function pgAgenda() {
  const es = await api("/api/agenda"); const ano = MES.getFullYear(), mes = MES.getMonth();
  const ini = new Date(ano, mes, 1); const off = ini.getDay(); const dias = [];
  for (let i = 0; i < 42; i++) dias.push(new Date(ano, mes, 1 - off + i));
  const hoje = new Date().toDateString(); const k = (d) => d.toISOString().slice(0, 10);
  const loc = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const prox = es.filter((e) => new Date(e.inicio) >= new Date()).slice(0, 8);
  return cab("AGENDA", MES.toLocaleDateString("pt-BR", { month: "long", year: "numeric" }).replace(/^\w/, (c) => c.toUpperCase()),
    `<button class="btn" onclick="MES=new Date(MES.getFullYear(),MES.getMonth()-1,1);rota()">‹</button><button class="btn" onclick="MES=new Date();rota()">Hoje</button><button class="btn" onclick="MES=new Date(MES.getFullYear(),MES.getMonth()+1,1);rota()">›</button><button class="btn pri" onclick="editarEvento()">+ Evento</button>`) + `
  <div style="display:grid;grid-template-columns: 1fr 300px; gap: 14px">
  <div><div class="cal">${["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"].map((d) => `<div class="rot" style="text-align:center">${d}</div>`).join("")}
    ${dias.map((d) => { const ev = es.filter((e) => e.inicio.slice(0, 10) === loc(d)); return `<div class="d ${d.toDateString() === hoje ? "hoje" : ""} ${d.getMonth() !== mes ? "fora" : ""}" onclick="editarEvento(null,'${loc(d)}')"><div class="num">${d.getDate()}</div>${ev.map((e) => `<div class="e" onclick='event.stopPropagation();editarEvento(${JSON.stringify(e).replace(/'/g, "&#39;")})'>${e.inicio.slice(11, 16)} ${esc(e.titulo)}</div>`).join("")}</div>`; }).join("")}</div></div>
  <div class="cartao"><div class="rot">PRÓXIMOS</div>${prox.length ? prox.map((e) => `<div class="ev"><span>${ponto(true)}</span><span><b>${esc(e.titulo)}</b><br><span class="dim" style="font-size:12px">${dataHora(e.inicio)}${e.local ? " · " + esc(e.local) : ""}</span></span></div>`).join("") : `<p class="dim">Nenhum evento futuro.</p>`}
    <p class="dim" style="font-size:12px;margin-top:14px">Lembretes chegam como notificação e, se a voz estiver ligada, o agente fala. O Núcleo também lê e cria eventos (ferramenta <span class="mono">agenteos_agenda</span>). Exportado em <span class="mono">~/.agenteos/agenda.ics</span>.</p></div></div>`;
}
function editarEvento(e, dia) {
  e = e || { titulo: "", inicio: (dia || new Date().toISOString().slice(0, 10)) + "T09:00", local: "", notas: "", lembrete: 10 };
  modal(`<h2>${e.id ? "Editar" : "Novo"} evento</h2><label>Título</label><input id="et" value="${esc(e.titulo)}">
    <div class="linha"><div class="esp"><label>Início</label><input id="ei" type="datetime-local" value="${esc(e.inicio.slice(0, 16))}"></div><div class="esp"><label>Lembrete (min antes)</label><input id="el" type="number" value="${e.lembrete ?? 10}"></div></div>
    <label>Local</label><input id="eo" value="${esc(e.local || "")}"><label>Notas</label><textarea id="en">${esc(e.notas || "")}</textarea>
    <div class="linha" style="margin-top:14px">${e.id ? `<button class="btn red" id="rm">Excluir</button>` : ""}<span class="esp"></span><button class="btn" id="cx">Cancelar</button><button class="btn pri" id="ok">Salvar</button></div>`, (m, fechar) => {
    $("#cx", m).onclick = fechar;
    if (e.id) $("#rm", m).onclick = async () => { await api("/api/agenda", { id: e.id, remover: true }); fechar(); rota(); };
    $("#ok", m).onclick = async () => { await api("/api/agenda", { id: e.id, titulo: $("#et", m).value || "Evento", inicio: $("#ei", m).value, local: $("#eo", m).value, notas: $("#en", m).value, lembrete: +$("#el", m).value }); fechar(); toast("Evento salvo"); rota(); };
  });
}

// ---------------------------------------------------------------- ROTINAS
const PASSOS = [["abrir", "Abrir app"], ["comando", "Comando"], ["falar", "Falar"], ["agente", "Pedir ao agente"], ["notificar", "Notificar"], ["esperar", "Esperar (s)"]];
function descGatilho(g) { return g?.tipo === "horario" ? `às ${g.valor} · ${{ todos: "todo dia", uteis: "dias úteis", fds: "fim de semana" }[g.dias || "todos"]}` : g?.tipo === "login" ? "ao entrar na sessão" : "manual"; }
async function pgRotinas() {
  const rs = await api("/api/rotinas");
  return cab("AUTOMAÇÃO", "Rotinas", `<button class="btn pri" onclick="editarRotina()">+ Nova rotina</button>`) + `
  <div class="grade g2">${rs.length ? rs.map((r) => `<div class="cartao"><div class="topo"><span class="rot">${esc(descGatilho(r.gatilho))}</span>${r.origem === "aprendiz" ? '<span class="pilula red">sugerida pelo aprendiz</span>' : ""}</div>
    <h2>${esc(r.nome)}</h2>${(r.passos || []).map((p, i) => `<div class="mono" style="font-size:12px;padding:2px 0"><span class="dim">${i + 1}.</span> ${esc((PASSOS.find((x) => x[0] === p.tipo) || [0, p.tipo])[1])} — ${esc(String(p.valor).slice(0, 70))}</div>`).join("")}
    <div class="linha" style="margin-top:10px"><span>${ponto(r.ativa)}</span><span class="esp"></span><button class="btn peq" onclick="api('/api/rotinas/executar',{id:'${r.id}'}).then(()=>toast('Rotina em execução — veja no Pixel Agents'))">${glifo("play", 10)} Rodar</button>
    <button class="btn peq" onclick='editarRotina(${JSON.stringify(r).replace(/'/g, "&#39;")})'>Editar</button><button class="btn peq red" onclick="api('/api/rotinas',{id:'${r.id}',remover:true}).then(rota)">×</button></div></div>`).join("")
    : `<div class="vazio" style="grid-column:1/-1">Rotinas são sequências de passos: abrir apps, falar, rodar comandos, pedir algo ao agente. Disparam num horário, ao entrar na sessão ou quando você quiser.</div>`}</div>`;
}
function editarRotina(r) {
  r = r || { nome: "", gatilho: { tipo: "manual" }, passos: [{ tipo: "falar", valor: "" }], ativa: true };
  const passoHtml = (p) => `<div class="passo"><select>${PASSOS.map((x) => `<option value="${x[0]}" ${x[0] === p.tipo ? "selected" : ""}>${x[1]}</option>`).join("")}</select><input value="${esc(p.valor)}"><button class="btn peq red" onclick="this.parentNode.remove()">×</button></div>`;
  modal(`<h2>${r.id ? "Editar" : "Nova"} rotina</h2><label>Nome</label><input id="rn" value="${esc(r.nome)}" placeholder="Começar a aula">
    <label>Gatilho</label><div class="linha"><select id="rg" style="width:200px"><option value="manual">manual</option><option value="horario">horário</option><option value="login">ao entrar na sessão</option></select>
    <input id="rh" type="time" value="${esc(r.gatilho.valor || "08:00")}" style="width:120px"><select id="rd" style="width:150px"><option value="todos">todo dia</option><option value="uteis">dias úteis</option><option value="fds">fim de semana</option></select></div>
    <label>Passos</label><div id="rp">${r.passos.map(passoHtml).join("")}</div><button class="btn peq" id="add">+ passo</button>
    <div class="linha" style="margin-top:14px"><span class="esp"></span><button class="btn" id="cx">Cancelar</button><button class="btn pri" id="ok">Salvar</button></div>`, (m, fechar) => {
    $("#rg", m).value = r.gatilho.tipo; $("#rd", m).value = r.gatilho.dias || "todos";
    $("#add", m).onclick = () => $("#rp", m).insertAdjacentHTML("beforeend", passoHtml({ tipo: "abrir", valor: "" }));
    $("#cx", m).onclick = fechar;
    $("#ok", m).onclick = async () => {
      const passos = $$(".passo", m).map((d) => ({ tipo: $("select", d).value, valor: $("input", d).value }));
      const g = $("#rg", m).value; await api("/api/rotinas", { id: r.id, nome: $("#rn", m).value || "Rotina", gatilho: g === "horario" ? { tipo: g, valor: $("#rh", m).value, dias: $("#rd", m).value } : { tipo: g }, passos, ativa: true });
      fechar(); toast("Rotina salva"); rota();
    };
  });
}

// ---------------------------------------------------------------- APRENDIZADO
async function pgAprendizado() {
  const d = await api("/api/aprendizado"); const max = Math.max(1, ...d.top.map((a) => a.seg)); const hmax = Math.max(1, ...Object.values(d.horas));
  return cab("APRENDE COM VOCÊ", "Aprendizado", `<button class="btn red" onclick="if(confirm('Apagar todo o histórico de uso?'))api('/api/aprendizado/limpar',{}).then(rota)">Apagar histórico</button>`) + `
  <div class="grade g2">
    <div class="cartao"><div class="rot">O QUE É REGISTRADO</div>
      <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd"><input type="checkbox" style="width:auto" ${d.config.apps ? "checked" : ""} onchange="api('/api/config',{aprender:{apps:this.checked}})"> Apps em foco e tempo de uso</label>
      <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd"><input type="checkbox" style="width:auto" ${d.config.comandos ? "checked" : ""} onchange="api('/api/config',{aprender:{comandos:this.checked}})"> Comandos do terminal (filtra senhas e chaves)</label>
      <p class="dim" style="font-size:12px">Tudo fica em <span class="mono">~/.agenteos/uso.db</span>, só neste computador. ${d.amostras} registros${d.desde ? " desde " + new Date(d.desde * 1000).toLocaleDateString("pt-BR") : ""}.</p></div>
    <div class="cartao"><div class="rot">QUANDO VOCÊ USA (ÚLTIMOS 7 DIAS)</div><div class="mapa-horas" style="margin-top:12px">${Array.from({ length: 24 }, (_, h) => { const v = (d.horas[h] || 0) / hmax; return `<div title="${h}h" style="background:${v > 0.66 ? "#f2f2f2" : v > 0.33 ? "#8a8a8a" : v > 0 ? "#3d3d3d" : "#161616"}"></div>`; }).join("")}</div>
      <div class="linha mono dim" style="font-size:10px;justify-content:space-between;margin-top:4px"><span>00h</span><span>06h</span><span>12h</span><span>18h</span><span>23h</span></div></div>
    <div class="cartao"><div class="rot">APPS MAIS USADOS</div>${d.top.length ? d.top.map((a) => `<div style="margin:8px 0"><div class="linha"><span>${esc(a.nome)}</span><span class="esp"></span><span class="mono dim" style="font-size:11px">${Math.round(a.seg / 60)} min</span></div><div class="barra"><i style="width:${(a.seg / max) * 100}%"></i></div></div>`).join("") : `<p class="dim">Ainda aprendendo…</p>`}</div>
    <div class="cartao"><div class="rot">COMANDOS FREQUENTES</div>${d.comandos.length ? d.comandos.map((c) => `<div class="ev"><span class="t">${c.n}×</span><span class="mono" style="font-size:12px">${esc(c.cmd)}</span></div>`).join("") : `<p class="dim">${d.config.comandos ? "Nenhum comando ainda." : "Desligado. Ligue acima se quiser sugestões a partir do terminal."}</p>`}</div>
  </div>
  <h2 style="margin-top:22px">Sugestões</h2>
  <div class="grade g2">${d.sugestoes.length ? d.sugestoes.map((s, i) => `<div class="cartao"><div class="rot">${glifo("aprender", 12)} SUGESTÃO</div><h3 style="margin-top:6px">${esc(s.titulo)}</h3><p class="dim" style="font-size:12.5px">${esc(s.motivo)}</p>
    <div class="linha"><button class="btn pri peq" onclick='api("/api/aprendizado/aceitar",{sugestao:${JSON.stringify(s).replace(/'/g, "&#39;")}}).then(()=>{toast("Rotina criada");rota()})'>Criar rotina</button><button class="btn peq" onclick="api('/api/aprendizado/rejeitar',{chave:${JSON.stringify(s.chave).replace(/"/g, "&quot;")}}).then(rota)">Ignorar</button></div></div>`).join("") : `<div class="vazio" style="grid-column:1/-1">Sem sugestões por enquanto. Elas aparecem depois de alguns dias de uso.</div>`}</div>`;
}

// ---------------------------------------------------------------- MODELOS (estilo LM Studio)
let ABA_MOD = "meus";
async function pgModelos() {
  const d = await api("/api/modelos");
  const abas = [["meus", "Meus modelos"], ["descobrir", "Descobrir"], ["downloads", "Downloads" + (d.downloads.filter((x) => x.estado === "baixando").length ? " ●" : "")], ["nuvem", "Nuvem"], ["testar", "Testar"]];
  let corpo = "";
  if (ABA_MOD === "meus") corpo = `<div class="cartao"><table><tr><th></th><th>Modelo (GGUF)</th><th>Tamanho</th><th>Origem</th><th></th></tr>
    ${d.locais.map((m) => `<tr><td>${m.ativo ? '<span class="ponto red"></span>' : '<span class="ponto"></span>'}</td><td><b>${esc(m.arquivo)}</b></td><td class="mono">${bytes(m.tamanho)}</td><td><span class="pilula">${m.origem}</span></td>
    <td style="text-align:right">${m.ativo ? '<span class="pilula on">em uso</span>' : `<button class="btn peq pri" onclick="ativarModelo('${esc(m.arquivo)}')">Carregar</button>`} ${m.origem === "baixado" && !m.ativo ? `<button class="btn peq red" onclick="api('/api/modelos/remover',{arquivo:'${esc(m.arquivo)}'}).then(rota)">×</button>` : ""}</td></tr>`).join("")}</table></div>
    <div class="cartao" style="margin-top:14px"><div class="topo"><span class="rot">SERVIDOR LOCAL · llama.cpp · 127.0.0.1:8088 (API OpenAI)</span>${ponto(d.ok)}</div>
      <div class="linha"><div><label>Contexto (tokens)</label><select id="pc" style="width:140px">${[2048, 4096, 8192, 16384, 32768].map((v) => `<option ${v == d.llm.contexto ? "selected" : ""}>${v}</option>`).join("")}</select></div>
      <div><label>Threads (0 = auto)</label><input id="pt" type="number" value="${d.llm.threads}" style="width:110px"></div>
      <div><label>Temperatura</label><input id="pp" type="number" step="0.1" value="${d.llm.temperatura}" style="width:110px"></div>
      <div style="padding-top:22px"><button class="btn" onclick="api('/api/modelos/parametros',{contexto:+$('#pc').value,threads:+$('#pt').value,temperatura:+$('#pp').value}).then(()=>toast('Servidor reiniciado com os novos parâmetros'))">Aplicar</button></div></div>
      <p class="dim" style="font-size:12px">Modo atual: <b>${d.llm.modo === "nuvem" ? "nuvem (" + esc(d.llm.nuvem.provedor) + " · " + esc(d.llm.nuvem.modelo) + ")" : "local"}</b>. O Núcleo e a barra usam esse modelo; o local fica de reserva quando a nuvem falha.</p></div>`;
  if (ABA_MOD === "descobrir") corpo = `<div class="linha"><input id="q" class="esp" placeholder="Buscar no Hugging Face (ex.: qwen, llama, gemma, phi, mistral)…" style="width:auto"><button class="btn pri" onclick="buscarHF()">Buscar</button></div>
    <h2 style="margin-top:18px">Recomendados para este computador</h2><div class="grade">${d.catalogo.map((m) => `<div class="cartao"><div class="topo"><span class="rot">${esc(m.familia)}</span><span class="pilula">${esc(m.ram)} RAM</span></div><h3>${esc(m.nome)}</h3>
      <p class="dim" style="font-size:12px;min-height:48px">${esc(m.desc)}</p><div class="linha"><span class="mono dim" style="font-size:11px">${esc(m.tamanho)} · ${esc(m.licenca)}</span><span class="esp"></span><button class="btn peq pri" onclick="baixar('${esc(m.repo)}','${esc(m.arquivo)}')">Baixar</button></div></div>`).join("")}</div>
    <div id="hf" style="margin-top:18px"></div>`;
  if (ABA_MOD === "downloads") { corpo = d.downloads.length ? `<div class="cartao">${d.downloads.map((x) => `<div style="margin:10px 0"><div class="linha"><b>${esc(x.arquivo)}</b><span class="dim mono" style="font-size:11px">${esc(x.repo)}</span><span class="esp"></span><span class="mono" style="font-size:12px">${bytes(x.baixado)} / ${bytes(x.total)} ${x.vel ? "· " + bytes(x.vel) + "/s" : ""}</span><span class="pilula ${x.estado === "erro" ? "red" : x.estado === "pronto" ? "on" : ""}">${x.estado}</span>${x.estado === "baixando" ? `<button class="btn peq red" onclick="api('/api/modelos/cancelar',{id:'${x.id}'})">Cancelar</button>` : ""}</div><div class="barra ${x.estado === "baixando" ? "red" : ""}" style="margin-top:6px"><i style="width:${x.total ? (x.baixado / x.total) * 100 : 0}%"></i></div>${x.erro ? `<p class="dim">${esc(x.erro)}</p>` : ""}</div>`).join("")}</div>` : `<div class="vazio">Nenhum download nesta sessão.</div>`; TIMERS.push(setInterval(() => ABA_MOD === "downloads" && rota(true), 1500)); }
  if (ABA_MOD === "nuvem") corpo = `<p class="dim">As chaves ficam em <span class="mono">~/.agenteos/provedores.json</span> (permissão 600) e são passadas ao Núcleo. Nada é enviado à nuvem se você não escolher um provedor.</p><div class="grade g2">${Object.entries(d.provedores).map(([k, p]) => `<div class="cartao"><div class="topo"><span class="rot">${esc(p.base)}</span>${p.configurado ? '<span class="pilula on">conectado ' + esc(p.chave_fim) + "</span>" : '<span class="pilula">sem chave</span>'}</div>
     <h2>${esc(p.nome.toUpperCase())}</h2><label>Chave de API</label><input type="password" id="k_${k}" placeholder="${p.configurado ? "•••••• (já salva)" : "cole a chave aqui"}"><label>Modelo</label><input id="m_${k}" value="${esc(p.modelo_escolhido)}">
     <div class="linha" style="margin-top:10px"><button class="btn peq" onclick="salvarProv('${k}')">Salvar</button><button class="btn peq" onclick="testarProv('${k}')">Testar</button><button class="btn peq pri" onclick="usarNuvem('${k}')">Usar como principal</button>${p.configurado ? `<button class="btn peq red" onclick="api('/api/provedores',{id:'${k}',remover:true}).then(rota)">Remover</button>` : ""}</div><div id="t_${k}" class="dim mono" style="font-size:11px;margin-top:6px"></div></div>`).join("")}</div>
     ${d.llm.modo === "nuvem" ? `<button class="btn" style="margin-top:14px" onclick="ativarModelo('${esc(d.llm.modelo)}')">Voltar para o modelo local</button>` : ""}`;
  if (ABA_MOD === "testar") corpo = `<div class="cartao"><div id="chat" style="min-height:240px;max-height:52vh;overflow:auto"></div><div class="linha" style="margin-top:10px"><select id="cm" style="width:170px"><option value="rapido">Rápido (LLM)</option><option value="agente">Agente (Núcleo)</option></select><input id="ci" class="esp" style="width:auto" placeholder="Escreva uma mensagem…" onkeydown="if(event.key==='Enter')enviarChat()"><button class="btn pri" onclick="enviarChat()">Enviar</button></div></div>`;
  return cab("COMO O LM STUDIO, SÓ QUE NATIVO", "Modelos") + `<div class="abas">${abas.map(([id, n]) => `<div class="aba ${ABA_MOD === id ? "ativa" : ""}" onclick="ABA_MOD='${id}';rota()">${n}</div>`).join("")}</div>` + corpo;
}
async function ativarModelo(a) { toast("Carregando modelo…"); try { await api("/api/modelos/ativar", { arquivo: a }); toast("Modelo carregado"); } catch (e) { toast(e.message); } rota(); }
async function baixar(repo, arq) { await api("/api/modelos/baixar", { repo, arquivo: arq }); ABA_MOD = "downloads"; toast("Download iniciado"); rota(); }
async function buscarHF() {
  const q = $("#q").value || "gguf"; $("#hf").innerHTML = `<div class="anim-pontos"><span></span><span></span><span></span></div>`;
  try { const r = await api("/api/modelos/hf?q=" + encodeURIComponent(q));
    $("#hf").innerHTML = `<h2>Hugging Face · “${esc(q)}”</h2><div class="cartao"><table><tr><th>Repositório</th><th>Downloads</th><th>Curtidas</th><th></th></tr>${r.map((m) => `<tr><td><b>${esc(m.id)}</b></td><td class="mono">${m.downloads.toLocaleString("pt-BR")}</td><td class="mono">${m.likes}</td><td style="text-align:right"><button class="btn peq" onclick="arquivosHF('${esc(m.id)}')">Ver arquivos</button></td></tr>`).join("")}</table></div>`;
  } catch (e) { $("#hf").innerHTML = `<div class="vazio">Sem internet ou o Hugging Face não respondeu (${esc(e.message)}).</div>`; }
}
async function arquivosHF(repo) {
  const fs = await api("/api/modelos/hf/arquivos?repo=" + encodeURIComponent(repo)); const ram = ESTADO?.ram?.total || 8e9;
  modal(`<h2>${esc(repo)}</h2><p class="dim" style="font-size:12px">Regra prática: o arquivo precisa caber na RAM com folga (este computador tem ${bytes(ram)}).</p><table>${fs.filter((f) => !f.mmproj).map((f) => `<tr><td class="mono" style="font-size:12px">${esc(f.arquivo)}</td><td><span class="pilula">${esc(f.quant)}</span></td><td class="mono">${bytes(f.tamanho)}</td><td>${f.tamanho < ram * 0.6 ? ponto(true) : '<span class="ponto red" title="pode não caber na RAM"></span>'}</td><td><button class="btn peq pri" onclick="baixar('${esc(repo)}','${esc(f.arquivo)}');this.closest('.modal-fundo').remove()">Baixar</button></td></tr>`).join("")}</table>`);
}
async function salvarProv(k) { await api("/api/provedores", { id: k, chave: $("#k_" + k).value, modelo: $("#m_" + k).value }); toast("Salvo"); rota(); }
async function testarProv(k) { $("#t_" + k).textContent = "testando…"; const r = await api("/api/provedores/testar", { id: k }); $("#t_" + k).textContent = r.ok ? "ok · " + (r.modelos || []).slice(0, 6).join(", ") : "falhou: " + r.erro; }
async function usarNuvem(k) { await api("/api/modelos/nuvem", { provedor: k, modelo: $("#m_" + k).value }); toast("Provedor de nuvem definido como principal"); rota(); }
const HIST_CHAT = [];
async function enviarChat() {
  const t = $("#ci").value.trim(); if (!t) return; $("#ci").value = ""; HIST_CHAT.push({ role: "user", content: t });
  const c = $("#chat"); c.insertAdjacentHTML("beforeend", `<div class="ev"><span class="a">VOCÊ</span><span>${esc(t)}</span></div><div class="ev" id="pend"><span class="a">${esc(ESTADO.agente.nome)}</span><span class="anim-pontos"><span></span><span></span><span></span></span></div>`); c.scrollTop = 1e9;
  const t0 = Date.now(); const r = await api("/api/conversar", { mensagens: HIST_CHAT.slice(-8), modo: $("#cm").value });
  $("#pend").remove(); const txt = r.texto || r.erro; HIST_CHAT.push({ role: "assistant", content: txt });
  c.insertAdjacentHTML("beforeend", `<div class="ev"><span class="a">${esc(ESTADO.agente.nome)}</span><span style="white-space:pre-wrap">${esc(txt)}<br><span class="dim mono" style="font-size:10px">${esc(r.via || "")} · ${((Date.now() - t0) / 1000).toFixed(1)} s</span></span></div>`); c.scrollTop = 1e9;
}

// ---------------------------------------------------------------- NAVEGADORES
async function pgNavegadores() {
  const [st, ag] = await Promise.all([api("/api/estado"), api("/api/agentes")]);
  return cab("WEB", "Navegadores") + `<div class="grade g2">
    <div class="cartao"><div class="topo"><span class="rot">NAVEGADOR DO DIA A DIA</span><span class="pilula">Chromium</span></div><h2>CHROMIUM</h2>
      <p>Navegador nativo do sistema (sem Firefox). Perfil normal, suas senhas e abas ficam só com você — o agente <b>não</b> tem acesso a ele.</p><button class="btn pri" onclick="api('/api/abrir',{app:'chromium'})">Abrir</button></div>
    <div class="cartao claro"><div class="topo"><span class="rot" style="color:#555">WEB AGÊNTICA · CDP 127.0.0.1:9222</span>${ponto(st.navegador_agentico)}</div><h2 style="color:#050505">NAVEGADOR AGÊNTICO</h2>
      <p>Uma janela separada (perfil próprio, moldura vermelha) que o Núcleo controla pelo Chrome DevTools Protocol, com o Playwright do OpenClaw: abre páginas, lê, clica e preenche. Você vê tudo acontecendo e pode assumir quando quiser.</p>
      <div class="linha"><button class="btn pri" style="background:#050505;color:#fff" onclick="api('/api/abrir',{app:'navegador-agentico'}).then(()=>setTimeout(rota,2500))">Abrir navegador agêntico</button></div></div>
    <div class="cartao" style="grid-column:1/-1"><div class="rot">PEÇA ALGO NA WEB</div><div class="linha" style="margin-top:8px"><input id="wq" class="esp" style="width:auto" placeholder="Ex.: abra o site do IFSULDEMINAS e me diga as datas do próximo vestibular"><button class="btn pri" onclick="pedirWeb()">Mandar para o Núcleo</button></div><div id="wr" style="margin-top:10px"></div></div>
    <div class="cartao" style="grid-column:1/-1"><div class="rot">ABAS ABERTAS NO NAVEGADOR AGÊNTICO</div>${ag.abas.length ? ag.abas.map((t) => `<div class="ev"><span class="a">ABA</span><span>${esc(t.titulo)}<br><span class="dim mono" style="font-size:11px">${esc(t.url)}</span></span></div>`).join("") : `<p class="dim">Fechado.</p>`}</div></div>`;
}
async function pedirWeb() {
  const t = $("#wq").value.trim(); if (!t) return; $("#wr").innerHTML = `<div class="anim-pontos"><span></span><span></span><span></span></div><p class="dim">O Núcleo está navegando. Acompanhe no Pixel Agents.</p>`;
  const r = await api("/api/conversar", { texto: "Use o navegador (perfil agentico) para isto: " + t, modo: "agente" }); $("#wr").innerHTML = `<p style="white-space:pre-wrap">${esc(r.texto || r.erro)}</p><p class="dim mono" style="font-size:11px">${esc(r.via || "")}</p>`;
}

// ---------------------------------------------------------------- CONFIGURAÇÕES
let ABA_CFG = "agente";
async function pgConfig() {
  const [c, o, vz, st] = await Promise.all([api("/api/config"), api("/api/oobe"), api("/api/vozes"), api("/api/estado")]);
  const abas = [["agente", "Agente"], ["voz", "Voz e escuta"], ["chacoalhar", "Chacoalhar"], ["sistema", "Sistema"]];
  let corpo = "";
  if (ABA_CFG === "agente") corpo = `<div class="cartao"><label>Nome do agente</label><input id="cn" value="${esc(c.nome)}"><label>Como ele deve te chamar</label><input id="cu" value="${esc(c.usuario)}"><label>Personalidade</label><input id="cp" value="${esc(c.personalidade)}">
    <label>Logo</label><div class="opcoes">${o.logos.map(([k, n]) => `<div class="opcao ${k === c.logo ? "sel" : ""}" data-k="${k}" onclick="$$('.opcao').forEach(x=>x.classList.remove('sel'));this.classList.add('sel')"><img src="/logos/${k}-128.png"><div class="rot">${esc(n)}</div></div>`).join("")}</div>
    <div class="linha" style="margin-top:14px"><span class="esp"></span><button class="btn pri" onclick="salvarAgente()">Salvar</button></div></div>`;
  if (ABA_CFG === "voz") corpo = `<div class="grade g2"><div class="cartao"><div class="rot">VOZ (PIPER · PT-BR)</div>${vz.map((v) => `<div class="linha" style="padding:6px 0"><span>${v.id === c.voz.voz ? '<span class="ponto red"></span>' : ponto(v.pronta)}</span><span>${esc(v.nome)}</span><span class="esp"></span>${v.pronta ? `<button class="btn peq" onclick="api('/api/config',{voz:{voz:'${v.id}'}}).then(()=>api('/api/voz/falar',{texto:'Olá! Esta é a minha nova voz.'})).then(rota)">Usar</button>` : `<button class="btn peq" onclick="this.textContent='baixando…';api('/api/voz/baixar',{id:'${v.id}'}).then(rota)">Baixar</button>`}</div>`).join("")}
      <label>Velocidade</label><input type="range" min="0.6" max="1.6" step="0.1" value="${c.voz.velocidade}" onchange="api('/api/config',{voz:{velocidade:+this.value}})">
      <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd"><input type="checkbox" style="width:auto" ${c.voz.ativa ? "checked" : ""} onchange="api('/api/config',{voz:{ativa:this.checked}})"> Falar lembretes e respostas de rotinas</label>
      <button class="btn" onclick="api('/api/voz/falar',{texto:'Olá! Eu sou ${esc(c.nome)}, o seu agente.'})">Testar voz</button></div>
    <div class="cartao"><div class="rot">ESCUTA (WHISPER.CPP)</div><p>Reconhecimento de fala local com o modelo <span class="mono">${esc(c.voz.whisper)}</span>. Use o botão ◉ da barra do chacoalhar.</p>${ponto(st.ouvido.ok)} <span class="mono" style="font-size:12px">${st.ouvido.ok ? "pronto" : "indisponível"}</span>
      <div style="margin-top:12px"><button class="btn" onclick="this.textContent='ouvindo 5 s…';api('/api/voz/ouvir',{segundos:5}).then(r=>{this.textContent='Testar microfone';toast('Ouvi: '+(r.texto||'(nada)'))})">Testar microfone</button></div></div></div>`;
  if (ABA_CFG === "chacoalhar") corpo = `<div class="cartao"><h2>CHACOALHE O MOUSE</h2><p>Mexa o mouse de um lado para o outro, rápido, para abrir a barra do agente onde o cursor está. Na barra você pode perguntar, <b>recortar uma área</b> da tela (o texto é lido por OCR) ou <b>capturar o bloco</b> de informação que estava sob o cursor. Atalho: <span class="kbd">Super</span> + <span class="kbd">Espaço</span>.</p>
    <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd"><input type="checkbox" style="width:auto" ${c.chacoalhar.ativo ? "checked" : ""} onchange="api('/api/config',{chacoalhar:{ativo:this.checked}})"> Gesto ativo</label>
    <label>Sensibilidade (${c.chacoalhar.sensibilidade})</label><input type="range" min="1" max="10" value="${c.chacoalhar.sensibilidade}" onchange="api('/api/config',{chacoalhar:{sensibilidade:+this.value}}).then(rota)">
    <button class="btn pri" style="margin-top:10px" onclick="api('/api/abrir',{app:'barra'})">Abrir a barra agora</button></div>`;
  if (ABA_CFG === "sistema") corpo = `<div class="grade g2"><div class="cartao"><div class="rot">SOBRE</div><h2>AGENTE/OS ${st.versao}</h2><p class="mono" style="font-size:12px">Base Debian 13 (trixie) · XFCE + Plank + picom<br>GPU: ${esc(st.gpu)}<br>RAM: ${bytes(st.ram.total)} · ${st.nucleos} núcleos</p></div>
    <div class="cartao"><div class="rot">CONFIGURAÇÃO INICIAL</div><p>Refaça o assistente de configuração agêntica (nome, logo, cérebro, voz, perfis e contas).</p><button class="btn" onclick="api('/api/oobe/refazer',{}).then(()=>location.hash='#/oobe')">Refazer configuração</button></div>
    <div class="cartao"><div class="rot">SERVIÇOS DO USUÁRIO</div>${["agenteosd", "agenteos-llm", "agenteos-nucleo"].map((u) => `<div class="linha" style="padding:4px 0"><span class="mono" style="font-size:12px">${u}.service</span><span class="esp"></span><button class="btn peq" onclick="servico('${u}.service','restart')">Reiniciar</button></div>`).join("")}</div></div>`;
  return cab("AJUSTES", "Configurações") + `<div class="abas">${abas.map(([id, n]) => `<div class="aba ${ABA_CFG === id ? "ativa" : ""}" onclick="ABA_CFG='${id}';rota()">${n}</div>`).join("")}</div>` + corpo;
}
async function salvarAgente() { await api("/api/config", { nome: $("#cn").value, usuario: $("#cu").value, personalidade: $("#cp").value, logo: $(".opcao.sel")?.dataset.k }); await api("/api/servico", { unidade: "agenteos-nucleo.service", acao: "try-restart" }).catch(() => {}); toast("Salvo"); ESTADO = await api("/api/estado"); rota(); }

// ---------------------------------------------------------------- PERFIS
async function pgPerfis() {
  const ps = await api("/api/perfis"); const ativo = ps.find((p) => p.job?.estado === "instalando");
  if (ativo) TIMERS.push(setInterval(async () => { const l = await api("/api/perfis/log?id=" + ativo.id); const el = $("#plog"); if (el) { el.textContent = l.log; el.scrollTop = 1e9; } }, 1500), setInterval(() => rota(true), 8000));
  return cab("DISTRIBUA O SISTEMA DO SEU JEITO", "Perfis do sistema") + `<p class="dim" style="max-width:780px">Cada perfil instala um conjunto de pacotes do Debian e aplica ajustes. O sistema base fica enxuto; você liga o que precisar. A instalação usa a internet e pede permissão de administrador uma vez.</p>
  <div class="grade g2">${ps.map((p) => `<div class="cartao"><div class="topo"><span class="rot">${esc(p.rotulo)}</span><span class="pilula ${p.instalados === p.total ? "on" : ""}">${p.instalados}/${p.total} pacotes</span></div>
    <div class="linha">${glifo(p.glifo, 34)}<h2 style="margin:0">${esc(p.nome.toUpperCase())}</h2></div><p style="font-size:13px">${esc(p.desc)}</p>
    <div class="mono dim" style="font-size:11px;line-height:1.6">${p.pacotes.map(esc).join(" · ")}</div>${p.ajustes?.length ? `<div style="margin-top:8px">${p.ajustes.map((a) => `<div class="check" style="font-size:12px">${esc(a)}</div>`).join("")}</div>` : ""}
    <div class="linha" style="margin-top:12px"><span class="esp"></span>${p.job?.estado === "instalando" ? '<span class="pilula red">instalando…</span>' : p.job?.estado === "erro" ? '<span class="pilula red">falhou</span>' : ""}<button class="btn pri" ${ativo ? "disabled" : ""} onclick="api('/api/perfis/instalar',{id:'${p.id}'}).then(()=>{toast('Instalando ${esc(p.nome)}…');rota()})">${p.instalados === p.total ? "Reinstalar" : "Instalar perfil"}</button></div></div>`).join("")}</div>
  ${ativo || ps.some((p) => p.job) ? `<div class="cartao" style="margin-top:14px"><div class="rot">REGISTRO DA INSTALAÇÃO</div><div class="log" id="plog">…</div></div>` : ""}`;
}

// ---------------------------------------------------------------- OOBE (configuração agêntica, depois do instalador)
const OOBE = { passo: 0, d: null, escolha: {} };
const PASSOS_OOBE = ["boas", "nome", "logo", "cerebro", "voz", "perfis", "contas", "privacidade", "resumo", "final"];
async function pgOobe() {
  if (!OOBE.d) { OOBE.d = await api("/api/oobe"); const c = OOBE.d.config; OOBE.escolha = { nome: c.nome === "Agente" ? "" : c.nome, usuario: c.usuario || "", personalidade: c.personalidade, logo: c.logo, llm: c.llm, voz: c.voz, perfis_instalar: [], provedores: {}, aprender: c.aprender, baixar: null }; }
  const d = OOBE.d, e = OOBE.escolha, p = PASSOS_OOBE[OOBE.passo]; let corpo = "", podeVoltar = OOBE.passo > 0 && p !== "final", txtProx = "Continuar";
  const ram = d.hardware.ram;
  if (p === "boas") { corpo = `<div class="rot">CONFIGURAÇÃO AGÊNTICA · O SISTEMA JÁ ESTÁ INSTALADO</div><div class="hero" style="margin-top:20px">Agora vamos<br>dar vida ao<br>seu agente.</div><p style="max-width:560px;margin-top:22px">O instalador colocou o Linux no disco. Este assistente configura a parte agêntica: o nome e o rosto do seu agente, o cérebro (LLM local ou na nuvem), a voz, os perfis do sistema e o que ele pode aprender com você.</p><p class="mono dim" style="font-size:12px">${bytes(ram)} de RAM · ${d.hardware.cpus} núcleos · ${esc(d.hardware.gpu.split(":").pop().trim().slice(0, 60))}</p>`; txtProx = "Começar"; podeVoltar = false; }
  if (p === "nome") corpo = `<div class="rot">1 · IDENTIDADE</div><h1 style="margin:10px 0 20px">Como o agente vai se chamar?</h1><label>Nome do agente</label><input id="on" value="${esc(e.nome)}" placeholder="Jarvis, Sexta, Ada, Babbage…" style="font-size:22px;font-family:Doto;font-weight:900">
    <label>Como ele deve chamar você</label><input id="ou" value="${esc(e.usuario)}" placeholder="Renan"><label>Personalidade</label><select id="op">${["prestativo, direto e gentil", "professor paciente, explica passo a passo", "formal e objetivo", "bem-humorado e criativo", "irônico, mas sempre útil"].map((x) => `<option ${x === e.personalidade ? "selected" : ""}>${x}</option>`).join("")}</select>`;
  if (p === "logo") corpo = `<div class="rot">2 · ROSTO</div><h1 style="margin:10px 0 20px">Escolha a logo de ${esc(e.nome || "seu agente")}</h1><div class="opcoes">${d.logos.map(([k, n]) => `<div class="opcao ${k === e.logo ? "sel" : ""}" onclick="OOBE.escolha.logo='${k}';rota()"><img src="/logos/${k}-128.png"><div class="rot">${esc(n)}</div></div>`).join("")}</div>`;
  if (p === "cerebro") {
    const loc = d.modelos.filter((m) => m.origem === "sistema");
    corpo = `<div class="rot">3 · CÉREBRO</div><h1 style="margin:10px 0 14px">Onde o agente pensa?</h1><div class="opcoes" style="grid-template-columns:repeat(3,1fr)">
      <div class="opcao ${e.llm.modo === "local" && !e.baixar ? "sel" : ""}" onclick="OOBE.escolha.llm.modo='local';OOBE.escolha.baixar=null;rota()"><div class="big" style="font-size:30px">LOCAL</div><div class="rot">já incluso · ${esc(loc[0]?.arquivo || "")}</div><p style="font-size:12px">Funciona offline, privado. Rápido para escrever e conversar; limitado para tarefas longas.</p></div>
      <div class="opcao ${e.baixar ? "sel" : ""}" onclick="OOBE.escolha.llm.modo='local';OOBE.escolha.baixar=OOBE.d.catalogo.find(m=>m.recomendado_oobe)||OOBE.d.catalogo[0];rota()"><div class="big" style="font-size:30px">MAIOR</div><div class="rot">baixar agora</div><p style="font-size:12px">Baixa um modelo local mais capaz em segundo plano, depois de terminar.</p></div>
      <div class="opcao ${e.llm.modo === "nuvem" ? "sel" : ""}" onclick="OOBE.escolha.llm.modo='nuvem';rota()"><div class="big" style="font-size:30px">NUVEM</div><div class="rot">OpenAI · Anthropic · Gemini · OpenRouter</div><p style="font-size:12px">Mais inteligente e rápido. Precisa de internet e de uma chave de API.</p></div></div>
      ${e.baixar ? `<label>Modelo para baixar</label><select id="ob">${d.catalogo.map((m, i) => `<option value="${i}" ${m.arquivo === e.baixar.arquivo ? "selected" : ""}>${esc(m.nome)} — ${esc(m.tamanho)} · pede ${esc(m.ram)} de RAM</option>`).join("")}</select>` : ""}
      ${e.llm.modo === "nuvem" ? `<div class="linha" style="margin-top:12px"><select id="onp" style="width:200px">${Object.entries(d.provedores).map(([k, v]) => `<option value="${k}" ${k === e.llm.nuvem.provedor ? "selected" : ""}>${esc(v.nome)}</option>`).join("")}</select><input id="onk" class="esp" type="password" placeholder="chave de API" style="width:auto" value="${esc(e.provedores[e.llm.nuvem.provedor || "openai"]?.chave || "")}"><input id="onm" placeholder="modelo" style="width:200px" value="${esc(e.llm.nuvem.modelo || "")}"></div><p class="dim" style="font-size:12px">O modelo local continua instalado como reserva, para quando estiver sem internet.</p>` : ""}
      <p class="dim mono" style="font-size:11px;margin-top:12px">Este computador tem ${bytes(ram)} de RAM. Você pode trocar de modelo quando quiser no app Modelos.</p>`;
  }
  if (p === "voz") corpo = `<div class="rot">4 · VOZ</div><h1 style="margin:10px 0 14px">Como ${esc(e.nome || "o agente")} fala?</h1><div class="opcoes">${d.vozes.map((v) => `<div class="opcao ${v.id === e.voz.voz ? "sel" : ""}" onclick="OOBE.escolha.voz.voz='${v.id}';rota()"><div class="big" style="font-size:26px">${esc(v.nome.split(" ")[0].toUpperCase())}</div><div class="rot">${v.pronta ? "pronta" : "baixa depois"}</div></div>`).join("")}</div>
    <div class="linha" style="margin-top:14px"><button class="btn" onclick="api('/api/voz/falar',{texto:'Olá! Eu sou ${esc(e.nome || "o seu agente")}. É assim que eu falo.',voz:OOBE.escolha.voz.voz})">▶ Ouvir</button>
    <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd;margin:0"><input type="checkbox" style="width:auto" id="ova" ${e.voz.ativa ? "checked" : ""}> falar lembretes e respostas</label>
    <label style="text-transform:none;font-family:Geist;font-size:14px;color:#ddd;margin:0"><input type="checkbox" style="width:auto" id="ovo" ${e.voz.ouvir ? "checked" : ""}> ouvir pelo microfone (whisper.cpp)</label></div>`;
  if (p === "perfis") corpo = `<div class="rot">5 · PERFIS DO SISTEMA</div><h1 style="margin:10px 0 8px">Para que você vai usar este computador?</h1><p class="dim">Os perfis escolhidos são instalados em segundo plano depois da configuração (precisa de internet). Dá para mudar depois em Perfis do sistema.</p><div class="opcoes">${d.perfis.map((pf) => `<div class="opcao ${e.perfis_instalar.includes(pf.id) ? "sel" : ""}" onclick="const a=OOBE.escolha.perfis_instalar;a.includes('${pf.id}')?a.splice(a.indexOf('${pf.id}'),1):a.push('${pf.id}');rota()">${glifo(pf.glifo, 44)}<div class="big" style="font-size:22px;margin-top:6px">${esc(pf.nome.toUpperCase())}</div><p style="font-size:12px">${esc(pf.desc_curta)}</p></div>`).join("")}</div>`;
  if (p === "contas") corpo = `<div class="rot">6 · CONTAS NA NUVEM (OPCIONAL)</div><h1 style="margin:10px 0 8px">Quer conectar outras IAs?</h1><p class="dim">Pule se quiser ficar só no local. As chaves ficam só neste computador.</p><div class="grade g2">${Object.entries(d.provedores).map(([k, v]) => `<div class="cartao"><h3>${esc(v.nome)}</h3><input type="password" id="pk_${k}" placeholder="chave de API" value="${esc(e.provedores[k]?.chave || "")}"><input id="pm_${k}" style="margin-top:6px" value="${esc(e.provedores[k]?.modelo || v.modelo)}"></div>`).join("")}</div>`;
  if (p === "privacidade") corpo = `<div class="rot">7 · APRENDER COM VOCÊ</div><h1 style="margin:10px 0 14px">O que o sistema pode aprender?</h1><div class="cartao"><label style="text-transform:none;font-family:Geist;font-size:15px;color:#eee"><input type="checkbox" style="width:auto" id="oaa" ${e.aprender.apps ? "checked" : ""}> Quais apps eu uso e em que horário, para sugerir rotinas</label>
    <label style="text-transform:none;font-family:Geist;font-size:15px;color:#eee"><input type="checkbox" style="width:auto" id="oac" ${e.aprender.comandos ? "checked" : ""}> Os comandos que digito no terminal (senhas e chaves são filtradas)</label><p class="dim" style="font-size:12px">Os dados ficam em ~/.agenteos/uso.db e nunca saem do computador. Você apaga tudo com um clique no painel Aprendizado.</p></div>`;
  if (p === "resumo") { corpo = `<div class="rot">8 · TUDO CERTO?</div><h1 style="margin:10px 0 16px">Resumo</h1><div class="grade g2"><div class="cartao"><div class="linha"><img src="/logos/${e.logo}-128.png" style="width:70px"><div><div class="big" style="font-size:34px">${esc((e.nome || "Agente").toUpperCase())}</div><div class="dim">${esc(e.personalidade)}</div></div></div></div>
    <div class="cartao mono" style="font-size:12.5px;line-height:1.8">CÉREBRO · ${e.llm.modo === "nuvem" ? esc(e.llm.nuvem.provedor + " / " + (e.llm.nuvem.modelo || "padrão")) + " + local de reserva" : e.baixar ? "local + baixar " + esc(e.baixar.nome) : "local (" + esc(e.llm.modelo) + ")"}<br>VOZ · ${esc(e.voz.voz)}${e.voz.ouvir ? " · ouvindo" : ""}<br>PERFIS · ${e.perfis_instalar.join(", ") || "nenhum"}<br>NUVEM · ${Object.keys(e.provedores).filter((k) => e.provedores[k].chave).join(", ") || "nenhuma"}<br>APRENDER · ${e.aprender.apps ? "apps" : "—"}${e.aprender.comandos ? " + comandos" : ""}</div></div>`; txtProx = "Configurar agora"; }
  if (p === "final") { corpo = `<div class="rot">CONFIGURANDO</div><h1 style="margin:10px 0 16px" id="fh">Preparando ${esc(e.nome || "o agente")}…</h1><div id="fp"><div class="anim-pontos"><span></span><span></span><span></span></div></div>`; txtProx = "Ir para a área de trabalho"; podeVoltar = false; setTimeout(concluirOobe, 50); }
  const pts = PASSOS_OOBE.map((_, i) => `<span class="${i < OOBE.passo ? "on" : i === OOBE.passo ? "at" : ""}"></span>`).join("");
  return `<div class="oobe"><div class="oobe-caixa"><div class="linha"><img src="/logos/${esc(e.logo)}-48.png" style="width:26px"><span class="rot">AGENTE/OS ${esc(d.config ? "0.3" : "")} · CONFIGURAÇÃO AGÊNTICA</span></div><div class="corpo" style="margin-top:18px">${corpo}</div>
    <div class="oobe-pe"><div class="pontos">${pts}</div><span class="esp"></span>${podeVoltar ? `<button class="btn" onclick="oobeVoltar()">Voltar</button>` : ""}<button class="btn pri" id="oprox" ${p === "final" ? "disabled" : ""} onclick="oobeProx()">${txtProx}</button></div></div></div>`;
}
function oobeColetar() {
  const e = OOBE.escolha, p = PASSOS_OOBE[OOBE.passo];
  if (p === "nome") { e.nome = $("#on").value.trim() || "Agente"; e.usuario = $("#ou").value.trim(); e.personalidade = $("#op").value; }
  if (p === "cerebro") { if ($("#ob")) e.baixar = OOBE.d.catalogo[+$("#ob").value]; if (e.llm.modo === "nuvem") { const k = $("#onp").value; e.llm.nuvem = { provedor: k, modelo: $("#onm").value.trim() }; e.provedores[k] = { chave: $("#onk").value.trim(), modelo: $("#onm").value.trim() }; } }
  if (p === "voz") { e.voz.ativa = $("#ova").checked; e.voz.ouvir = $("#ovo").checked; }
  if (p === "contas") Object.keys(OOBE.d.provedores).forEach((k) => { const ch = $("#pk_" + k).value.trim(); if (ch || e.provedores[k]) e.provedores[k] = { chave: ch || e.provedores[k]?.chave || "", modelo: $("#pm_" + k).value.trim() }; });
  if (p === "privacidade") e.aprender = { apps: $("#oaa").checked, comandos: $("#oac").checked };
}
function oobeProx() { if (PASSOS_OOBE[OOBE.passo] === "final") { window.close(); return; } oobeColetar(); OOBE.passo++; rota(); }
function oobeVoltar() { oobeColetar(); OOBE.passo--; rota(); }
async function concluirOobe() {
  const e = OOBE.escolha; const corpo = { ...e, baixar: e.baixar ? { repo: e.baixar.repo, arquivo: e.baixar.arquivo } : null };
  try {
    const r = await api("/api/oobe/concluir", corpo);
    $("#fp").innerHTML = r.passos.map((s) => `<div class="check">${esc(s)}</div>`).join("") + `<div id="fs" style="margin-top:14px"></div>`;
    let n = 0; const t = setInterval(async () => {
      const st = await api("/api/estado"); n++;
      $("#fs").innerHTML = `<div class="mono" style="font-size:12px">${ponto(st.llm.ok, !st.llm.ok)} LLM local ${st.llm.ok ? "no ar" : "carregando…"} &nbsp; ${ponto(st.nucleo.ok, !st.nucleo.ok)} Núcleo ${st.nucleo.ok ? "no ar" : "iniciando…"} &nbsp; ${ponto(st.voz.ok)} Voz</div>`;
      if ((st.llm.ok && st.nucleo.ok) || n > 60) { clearInterval(t); $("#fh").textContent = `${e.nome || "Agente"} está pronto.`; $("#oprox").disabled = false; $("#fs").insertAdjacentHTML("beforeend", `<p style="margin-top:16px">Dica: <b>chacoalhe o mouse</b> em qualquer lugar para chamar ${esc(e.nome)}. Os painéis ficam no dock.</p>`); }
    }, 2000);
  } catch (err) { $("#fp").innerHTML = `<p>Falhou: ${esc(err.message)}</p>`; $("#oprox").disabled = false; }
}

// ---------------------------------------------------------------- roteador
const ROTAS = { inicio: pgInicio, agentes: pgAgentes, pixel: pgPixel, tarefas: pgTarefas, agenda: pgAgenda, rotinas: pgRotinas, aprendizado: pgAprendizado, modelos: pgModelos, navegadores: pgNavegadores, config: pgConfig, perfis: pgPerfis, oobe: pgOobe };
const TITULOS = { inicio: "Início", agentes: "Agentes", pixel: "Pixel Agents", tarefas: "Tarefas", agenda: "Agenda", rotinas: "Rotinas", aprendizado: "Aprendizado", modelos: "Modelos", navegadores: "Navegadores", config: "Configurações", perfis: "Perfis do sistema", oobe: "Configuração agêntica" };
async function rota(silencioso) {
  const id = (location.hash.replace(/^#\/?/, "").split("?")[0]) || "inicio"; const fn = ROTAS[id] || pgInicio;
  if (!silencioso) limpar();
  try { if (!ESTADO || !silencioso) ESTADO = await api("/api/estado"); } catch (e) { document.body.innerHTML = `<div class="oobe"><div class="vazio">O serviço agenteosd não respondeu. Tentando de novo…</div></div>`; setTimeout(() => location.reload(), 3000); return; }
  const scroll = $("#pg")?.scrollTop || 0;
  const html = await fn();
  document.title = `${TITULOS[id] || "AGENTE/OS"} · AGENTE/OS`;
  $("#app").innerHTML = id === "oobe" ? html : casca(id, html);
  if (silencioso && $("#pg")) $("#pg").scrollTop = scroll;
  if (id === "inicio") TIMERS.push(setInterval(() => rota(true), 5000));
}
window.addEventListener("hashchange", () => rota());
// rota() inicial é chamada no fim do v03.js
