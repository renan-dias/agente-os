// AGENTE/OS 0.2 — Pixel Agents nativo: um escritório em pixel art onde cada agente do sistema trabalha
// de verdade. Os eventos vêm do agenteosd (SSE), emitidos pelo Núcleo (plugin OpenClaw), pela barra, pelo cron etc.
// Inspirado no Pixel Agents (pablodelucca, MIT); todos os desenhos aqui são originais e gerados por código.
const PixelAgents = (() => {
  const W = 384, H = 216, B = "#f2f2f2", R = "#E8302A", D = "#0b0b0b";
  const POS = { nucleo: [176, 52], escritor: [56, 92], navegador: [176, 112], olho: [296, 92], maos: [56, 152], voz: [116, 172], ouvido: [236, 172], agendador: [296, 152], aprendiz: [176, 172] };
  const NOMES = { nucleo: "NÚCLEO", escritor: "ESCRITOR", navegador: "NAVEGADOR", olho: "OLHO", maos: "MÃOS", voz: "VOZ", ouvido: "OUVIDO", agendador: "AGENDA", aprendiz: "APRENDIZ" };
  let ctx, t = 0, agentes = {}, pacotes = [], aoLog = null;
  function px(x, y, w = 1, h = 1, c = B) { ctx.fillStyle = c; ctx.fillRect(Math.round(x), Math.round(y), w, h); }
  function texto(s, x, y, c = B, tam = 5) { ctx.fillStyle = c; ctx.font = `${tam}px Pixel`; ctx.textAlign = "center"; ctx.fillText(s, Math.round(x), Math.round(y)); }
  function chao() {
    px(0, 0, W, H, "#050505");
    for (let y = 30; y < H; y += 12) for (let x = (y / 12) % 2 ? 0 : 12; x < W; x += 24) px(x, y, 12, 12, "#0c0c0c");
    px(0, 0, W, 30, "#111"); px(0, 30, W, 1, "#2a2a2a");
    for (let i = 0; i < 3; i++) { const x = 30 + i * 120; px(x, 6, 44, 18, "#1c1c1c"); px(x + 2, 8, 40, 14, "#060606");
      for (let k = 0; k < 6; k++) px(x + 6 + k * 6, 12 + ((t / 20 + k + i) % 6 < 1 ? 1 : 0), 1, 1, "#444"); px(x + 21, 8, 1, 14, "#1c1c1c"); }
    // servidor do LLM (pisca quando o Escritor pensa)
    const pens = agentes.escritor?.estado === "trabalhando";
    px(350, 36, 26, 60, "#161616"); px(350, 36, 26, 1, "#333");
    for (let i = 0; i < 6; i++) { px(353, 41 + i * 9, 20, 6, "#0a0a0a"); px(355, 43 + i * 9, 2, 2, pens && (t / 4 + i) % 3 < 1.5 ? R : "#2d2d2d"); px(360, 43 + i * 9, 10, 1, "#222"); }
    texto("LLM", 363, 104, "#666", 5);
    // relógio do escritório
    const d = new Date(); texto(`${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`, 192, 20, "#777", 6);
  }
  function mesa(x, y, ativo) {
    px(x - 20, y + 8, 40, 3, "#2a2a2a"); px(x - 20, y + 11, 40, 7, "#181818"); px(x - 18, y + 18, 2, 6, "#222"); px(x + 16, y + 18, 2, 6, "#222");
    px(x - 9, y - 6, 18, 13, "#222"); px(x - 8, y - 5, 16, 10, ativo ? "#0e0e0e" : "#070707");
    if (ativo) for (let i = 0; i < 4; i++) px(x - 6, y - 3 + i * 2, 4 + ((t / 3 + i * 7) % 10), 1, i === 1 ? R : "#bbb");
    px(x - 2, y + 7, 4, 1, "#333");
  }
  function boneco(id, x, y, a) {
    const trab = a.estado === "trabalhando", bob = trab ? 0 : Math.round(Math.sin(t / 18 + x) * 0.6);
    const yy = y + 12 + bob;
    px(x - 4, yy + 6, 8, 7, "#d9d9d9"); px(x - 4, yy + 12, 8, 1, "#999");   // corpo
    px(x - 3, yy - 2, 6, 7, B); px(x - 4, yy - 1, 8, 5, B);                  // cabeça
    const pisca = (t + x) % 160 < 4;
    px(x - 2, yy + 1, 1, pisca ? 0.5 : 1, D); px(x + 1, yy + 1, 1, pisca ? 0.5 : 1, D);
    if (trab) { const f = Math.floor(t / 4) % 2; px(x - 6, yy + 7 - f, 2, 2, B); px(x + 4, yy + 6 + f, 2, 2, B); }
    else { px(x - 5, yy + 8, 1, 4, "#bbb"); px(x + 4, yy + 8, 1, 4, "#bbb"); }
    // acessórios próprios de cada agente
    if (id === "nucleo") { px(x, yy - 6, 1, 4, B); px(x - 1, yy - 8, 3, 2, R); }
    if (id === "voz" || id === "ouvido") { px(x - 5, yy - 1, 1, 4, "#777"); px(x + 4, yy - 1, 1, 4, "#777"); px(x - 4, yy - 3, 8, 1, "#777"); if (id === "voz") px(x + 4, yy + 3, 3, 1, R); }
    if (id === "olho") { px(x - 3, yy - 4, 6, 1, "#777"); px(x - 1, yy, 2, 2, R); }
    if (id === "navegador") { px(x - 3, yy - 4, 6, 2, "#888"); px(x - 1, yy - 4, 2, 2, R); }
    if (id === "maos") { px(x - 7, yy + 6, 3, 3, "#888"); px(x + 4, yy + 6, 3, 3, "#888"); }
    if (id === "escritor") { px(x + 5, yy - 3, 1, 6, R); }
    if (id === "agendador") { px(x - 2, yy - 5, 4, 2, "#888"); }
    if (id === "aprendiz") { px(x - 4, yy - 4, 8, 2, "#888"); px(x + 3, yy - 3, 2, 1, R); }
    texto(NOMES[id], x, y + 33, trab ? B : "#777", 5);
    if (trab) px(x + 17, y + 27, 2, 2, (t / 6) % 2 < 1 ? R : "#400");
    // balão de fala com o evento real
    const ult = a.ultimo;
    if (ult && (Date.now() / 1000 - ult.ts) < 9) {
      let s = (ult.texto || ult.tipo || "").replace(/\s+/g, " ").toUpperCase(); if (s.length > 22) s = s.slice(0, 21) + "…";
      ctx.font = "5px Pixel"; const w = Math.max(24, ctx.measureText(s).width + 8), bx = Math.max(2, Math.min(W - w - 2, x - w / 2)), by = y - 22;
      px(bx, by, w, 11, ult.tipo === "erro" ? R : B); px(x - 1, by + 11, 3, 2, ult.tipo === "erro" ? R : B);
      ctx.fillStyle = D; ctx.textAlign = "left"; ctx.fillText(s, bx + 4, by + 8);
    } else if (!trab && ult && (Date.now() / 1000 - ult.ts) > 90) { texto("z", x + 8, yy - 6 - (t / 12 % 4), "#555", 5); }
  }
  function frame() {
    t++; chao();
    for (const [id, [x, y]] of Object.entries(POS)) { const a = agentes[id] || { estado: "ocioso" }; mesa(x, y, a.estado === "trabalhando"); boneco(id, x, y, a); }
    pacotes = pacotes.filter((p) => p.k < 1);
    for (const p of pacotes) { p.k += 0.025; const x = p.x0 + (p.x1 - p.x0) * p.k, y = p.y0 + (p.y1 - p.y0) * p.k - Math.sin(p.k * Math.PI) * 18; px(x - 1, y - 1, 3, 3, R); px(x - 3 - (p.x1 - p.x0) * 0.02, y, 1, 1, "#822"); }
    for (const [id, a] of Object.entries(agentes)) if (a.ultimo && a.estado === "trabalhando" && Date.now() / 1000 - a.ultimo.ts > 12) a.estado = "ocioso";
    requestAnimationFrame(frame);
  }
  function receber(e) {
    const a = agentes[e.agente] || (agentes[e.agente] = { estado: "ocioso" });
    a.ultimo = e; a.estado = ["fim", "erro", "pronto", "info"].includes(e.tipo) ? "ocioso" : "trabalhando";
    if (e.origem === "nucleo" && e.agente !== "nucleo" && POS[e.agente]) { const [x0, y0] = POS.nucleo, [x1, y1] = POS[e.agente]; pacotes.push({ x0, y0: y0 + 10, x1, y1: y1 + 10, k: 0 }); }
    if (aoLog) aoLog(e);
  }
  function montar(canvas, log) {
    canvas.width = W; canvas.height = H; ctx = canvas.getContext("2d"); ctx.imageSmoothingEnabled = false; aoLog = log;
    fetch("/api/agentes").then((r) => r.json()).then((d) => d.agentes.forEach((a) => { agentes[a.id] = { estado: a.estado, ultimo: a.ultimo }; }));
    const es = new EventSource("/api/eventos/stream"); es.onmessage = (m) => receber(JSON.parse(m.data));
    document.fonts.load("5px Pixel").finally(() => requestAnimationFrame(frame));
    return es;
  }
  return { montar, NOMES };
})();
