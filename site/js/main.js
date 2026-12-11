/* ============================================================
   CONFIGURAÇÃO — edite só aqui.
   ============================================================ */
const AGENTEOS_CONFIG = {
  REPO_URL: "https://github.com/renan-dias/agente-os", 
  X_HANDLE: "progidyoo",
  // Página da release v0.3 no GitHub (ISO em 2 partes). Vazio = "Download em breve".
  DOWNLOAD_URL: "https://github.com/renan-dias/agente-os/releases/tag/v0.3",
  // DOAÇÃO: preencha UM ou os DOIS campos abaixo. Vazios = o bloco mostra "Em breve".
  DOACAO: {
    PIX_CHAVE: "",   // ex.: e-mail, telefone, CPF/CNPJ ou chave aleatória do Pix
    PIX_NOME: "",    // opcional: nome do recebedor, exibido junto da chave
    LINK: ""         // opcional: link de doação (Apoia.se, GitHub Sponsors etc.)
  }
};
/* ============================================================ */

(() => {
  const C = AGENTEOS_CONFIG, $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  document.documentElement.classList.add("js");

  $$("[data-repo]").forEach(a => a.href = C.REPO_URL);
  $$("[data-repo-issues]").forEach(a => a.href = C.REPO_URL + "/issues");
  $$("[data-repo-contrib]").forEach(a => a.href = C.REPO_URL + "#contribuindo");
  const shareText = "AGENTE/OS: uma distribuição Linux feita para agentes de IA, do prof. Renan Barbono (@" + C.X_HANDLE + ").";
  const sx = $("#share-x"); if (sx) sx.href = "https://x.com/intent/post?text=" + encodeURIComponent(shareText) + "&url=" + encodeURIComponent(location.origin + "/");

  if (C.DOWNLOAD_URL) {
    const b = $("#dl-btn"); b.href = C.DOWNLOAD_URL; b.target = "_blank"; b.rel = "noopener"; b.classList.remove("is-disabled"); b.removeAttribute("aria-disabled");
    $("#dl-label").textContent = "Baixar a ISO no GitHub (2 partes)";
    const bd = $(".dl__main .badge"); bd.className = "badge badge--ok"; bd.textContent = "Disponível · pré-release v0.3";
  } else { $("#dl-btn").addEventListener("click", e => e.preventDefault()); }

  (() => {
    const D = C.DOACAO, body = $("#donate-body"), txt = $("#donate-txt");
    if (!D.PIX_CHAVE && !D.LINK) return; // mantém "Em breve"
    body.innerHTML = ""; txt.textContent = "Toda ajuda mantém o desenvolvimento e os testes. Obrigado!";
    if (D.PIX_CHAVE) {
      const w = document.createElement("div"); w.className = "pix";
      const c = document.createElement("code"); c.textContent = D.PIX_CHAVE; c.id = "pix-key";
      const b = document.createElement("button"); b.className = "copy"; b.textContent = "Copiar Pix"; b.dataset.copyFrom = "pix-key";
      w.append(c, b); body.append(w);
      if (D.PIX_NOME) { const s = document.createElement("small"); s.className = "fine"; s.textContent = "Recebedor: " + D.PIX_NOME; body.append(s); }
    }
    if (D.LINK) { const a = document.createElement("a"); a.className = "btn btn--primary"; a.href = D.LINK; a.target = "_blank"; a.rel = "noopener"; a.textContent = "Apoiar com doação"; body.append(a); }
  })();

  document.addEventListener("click", async e => {
    const b = e.target.closest("[data-copy-from]"); if (!b) return;
    const t = document.getElementById(b.dataset.copyFrom).textContent.trim(), old = b.textContent;
    try { await navigator.clipboard.writeText(t); b.textContent = "Copiado ✓"; } catch { b.textContent = "Selecione e copie"; }
    setTimeout(() => b.textContent = old, 1800);
  });

  const nav = $("#nav"), burger = $("#burger"), menu = $("#menu");
  const onScroll = () => nav.classList.toggle("is-stuck", scrollY > 12);
  addEventListener("scroll", onScroll, { passive: true }); onScroll();
  const closeMenu = () => { menu.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); nav.classList.remove("open-bg"); };
  burger.addEventListener("click", () => { const o = menu.classList.toggle("open"); burger.setAttribute("aria-expanded", o); nav.classList.toggle("open-bg", o); });
  $$("a", menu).forEach(a => a.addEventListener("click", closeMenu));

  const rv = $$(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: .05 });
    rv.forEach(el => io.observe(el));
  } else rv.forEach(el => el.classList.add("in"));

  $$(".feat__vis").forEach(v => {
    const tabs = $$("[role=tab]", v), panes = $$(".pane", v); if (!tabs.length) return;
    tabs.forEach((t, i) => t.addEventListener("click", () => {
      tabs.forEach((x, j) => x.setAttribute("aria-selected", j === i)); panes.forEach((p, j) => p.classList.toggle("is-on", j === i));
    }));
  });

  // gangorra (ilustração do conceito, não é a medição real)
  const inp = $("#ss-in"), beam = $("#ss-beam");
  const upd = () => {
    const u = +inp.value, ia = Math.max(0, Math.min(75, 100 - u)); // sempre reserva ao menos 25% para o usuário
    $("#ss-val").textContent = u + "%"; $("#ss-you").textContent = u + "%"; $("#ss-ia").textContent = ia + "%";
    inp.style.setProperty("--p", u + "%");
    beam.style.transform = "rotate(" + ((u - ia) / 100 * 14).toFixed(1) + "deg)"; // como na tela real: o lado com mais folga sobe
  };
  inp.addEventListener("input", upd); upd();

  const tilt = $("[data-tilt]");
  if (tilt && matchMedia("(hover:hover) and (pointer:fine)").matches && !matchMedia("(prefers-reduced-motion:reduce)").matches) {
    const p = tilt.parentElement;
    p.addEventListener("pointermove", e => { const r = p.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5; tilt.style.transform = `perspective(1200px) rotateY(${x * 5}deg) rotateX(${-y * 4}deg)`; });
    p.addEventListener("pointerleave", () => tilt.style.transform = "");
  }

  const lb = $("#lightbox"), lbi = $("img", lb), lbp = $("p", lb);
  document.addEventListener("click", e => {
    const z = e.target.closest("[data-zoom]"); if (!z) return;
    lbi.src = z.dataset.zoom; lbi.alt = $("img", z).alt; lbp.textContent = z.dataset.cap || ""; lb.showModal();
  });
  lb.addEventListener("click", e => { if (e.target === lb || e.target.closest(".lb__x")) lb.close(); });
})();
