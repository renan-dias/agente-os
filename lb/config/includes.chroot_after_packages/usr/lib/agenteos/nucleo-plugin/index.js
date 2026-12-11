// AGENTE/OS 0.3 — plugin nativo do Núcleo (OpenClaw). Fala com o agenteosd em 127.0.0.1:7700.
const API = "http://127.0.0.1:7700";

async function api(caminho, dados) {
  const r = await fetch(API + caminho, {
    method: dados === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json", "X-AgenteOS": "1" },
    body: dados === undefined ? undefined : JSON.stringify(dados),
  });
  return r.json();
}
function evento(agente, tipo, texto, extra = {}) {
  api("/api/evento", { agente, tipo, texto: String(texto ?? "").slice(0, 300), origem: "nucleo", ...extra }).catch(() => {});
}
const texto = (t, details = {}) => ({ content: [{ type: "text", text: typeof t === "string" ? t : JSON.stringify(t, null, 1) }], details });
const agenteDaFerramenta = (n = "") =>
  n.startsWith("browser") || n.includes("web") ? "navegador" : n.includes("mouse") || n.includes("teclado") ? "maos" :
  n.includes("tela") ? "olho" : n.includes("falar") ? "voz" : n.includes("agenda") || n.includes("rotina") || n.includes("cron") ? "agendador" : "nucleo";

export default {
  id: "agenteos",
  name: "AGENTE/OS",
  description: "Ferramentas do desktop AGENTE/OS e eventos para os painéis.",
  register(api_) {
    const reg = (t) => api_.registerTool(t);
    // ---- AGENTE/OS 0.3
    reg({
      name: "agenteos_time",
      description: "Manda uma tarefa para um agente do time criado no primeiro boot (ex.: arquiteto, backend, frontend, sentinela). Use acao=listar para ver o time.",
      parameters: { type: "object", properties: { acao: { type: "string", enum: ["listar", "tarefa"] }, id: { type: "string" }, pedido: { type: "string" } }, required: ["acao"] },
      async execute(_id, p) {
        if (p.acao === "listar") return texto((await api("/api/v3/time")).agentes.map((a) => `${a.id} (${a.nome}, ${a.comportamento}) ${a.ativo ? "ativo" : "parado"}`).join("\n") || "sem time");
        return texto(await api("/api/v3/agente/tarefa", { id: p.id, pedido: p.pedido || "" }));
      },
    });
    reg({
      name: "agenteos_widget",
      description: "Cria um widget na área de trabalho a partir de um pedido em português (ex.: 'um medidor de CPU', 'atalhos para terminal e Finder').",
      parameters: { type: "object", properties: { pedido: { type: "string" } }, required: ["pedido"] },
      async execute(_id, p) { return texto(await api("/api/v3/widgets/gerar", { pedido: p.pedido })); },
    });
    reg({
      name: "agenteos_tela",
      description: "Lê a tela do computador do usuário. acao=ler (OCR da tela inteira), encontrar (acha um texto e devolve coordenadas), janelas (lista janelas abertas).",
      parameters: { type: "object", properties: { acao: { type: "string", enum: ["ler", "encontrar", "janelas"] }, texto: { type: "string" } }, required: ["acao"] },
      async execute(_id, p) {
        const m = { ler: { acao: "ler_tela" }, encontrar: { acao: "encontrar", texto: p.texto || "" }, janelas: { acao: "janelas" } }[p.acao];
        return texto((await api("/api/controle", m)).resultado);
      },
    });
    reg({
      name: "agenteos_mouse_teclado",
      description: "Controla o mouse e o teclado do usuário (X11). acao: mover(x,y), clicar(x,y opcional), duplo, clicar_em(texto visível na tela), digitar(texto), tecla(ex.: ctrl+s, Return), rolar(direcao cima|baixo), focar(nome da janela). Use agenteos_tela antes para saber onde clicar.",
      parameters: { type: "object", properties: {
        acao: { type: "string", enum: ["mover", "clicar", "duplo", "clicar_em", "digitar", "tecla", "rolar", "focar"] },
        x: { type: "integer" }, y: { type: "integer" }, texto: { type: "string" }, tecla: { type: "string" }, direcao: { type: "string" }, nome: { type: "string" } },
        required: ["acao"] },
      async execute(_id, p) { return texto((await api("/api/controle", p)).resultado); },
    });
    reg({
      name: "agenteos_falar",
      description: "Fala um texto em voz alta para o usuário (voz Piper em português).",
      parameters: { type: "object", properties: { texto: { type: "string" } }, required: ["texto"] },
      async execute(_id, p) { await api("/api/voz/falar", { texto: p.texto }); return texto("falado"); },
    });
    reg({
      name: "agenteos_agenda",
      description: "Agenda do usuário. acao=listar (próximos eventos) ou adicionar (titulo, inicio no formato AAAA-MM-DDTHH:MM, local, lembrete em minutos).",
      parameters: { type: "object", properties: { acao: { type: "string", enum: ["listar", "adicionar"] }, titulo: { type: "string" },
        inicio: { type: "string" }, local: { type: "string" }, lembrete: { type: "integer" } }, required: ["acao"] },
      async execute(_id, p) {
        if (p.acao === "adicionar") { const r = await api("/api/agenda", { titulo: p.titulo, inicio: p.inicio, local: p.local || "", lembrete: p.lembrete ?? 10 }); return texto(r.erro || "evento adicionado"); }
        const agora = new Date().toISOString().slice(0, 16);
        return texto((await api("/api/agenda")).filter((e) => e.inicio >= agora.slice(0, 10)).slice(0, 20));
      },
    });
    reg({
      name: "agenteos_rotinas",
      description: "Rotinas do AGENTE/OS. acao=listar, ou executar (id da rotina).",
      parameters: { type: "object", properties: { acao: { type: "string", enum: ["listar", "executar"] }, id: { type: "string" } }, required: ["acao"] },
      async execute(_id, p) {
        if (p.acao === "executar") { await api("/api/rotinas/executar", { id: p.id }); return texto("rotina iniciada"); }
        return texto((await api("/api/rotinas")).map((r) => ({ id: r.id, nome: r.nome, gatilho: r.gatilho })));
      },
    });

    // eventos reais do Núcleo -> painéis e Pixel Agents
    const on = (nome, fn) => { try { api_.on(nome, fn); } catch (e) { /* hook indisponível nesta versão */ } };
    on("message_received", (e) => evento("nucleo", "inicio", e?.content ?? e?.text ?? "mensagem recebida"));
    on("model_call_started", (e) => evento("escritor", "pensando", `modelo ${e?.model ?? e?.modelId ?? ""}`.trim()));
    on("model_call_ended", (e) => evento("escritor", "fim", `${e?.durationMs ? Math.round(e.durationMs / 100) / 10 + " s" : "resposta"}`));
    on("before_tool_call", (e) => { evento(agenteDaFerramenta(e?.toolName), "ferramenta", `${e?.toolName}: ${JSON.stringify(e?.params ?? {}).slice(0, 140)}`); });
    on("after_tool_call", (e) => evento(agenteDaFerramenta(e?.toolName), e?.error ? "erro" : "fim", `${e?.toolName}${e?.error ? ": " + e.error : " ok"}`));
    on("agent_end", (e) => evento("nucleo", "fim", e?.success === false ? "turno terminou com erro" : "turno concluído"));
    on("gateway_start", () => evento("nucleo", "pronto", "Núcleo no ar"));
  },
};
