(() => {
  const C = window.WHYNOT;
  const ehNatal = document.body.dataset.mapa === "natal";
  const cfg = (ehNatal ? C.mapaNatal : C.camarotes) || {};
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  $$('[data-bind="instagramHandle"]').forEach((el) => { el.textContent = C.instagramHandle; });
  $$('[data-href="instagram"]').forEach((el) => { el.href = C.instagram; });

  // mapa do dia 18 (body data-mapa="natal"): espaços e imagem vêm do config
  if (ehNatal) {
    const pronto = !!cfg.imagem;
    document.getElementById("mapa-breve").hidden = pronto;
    document.getElementById("mapa-pronto").hidden = !pronto;
    const g = document.getElementById("mapa-grupo");
    if (C.grupo) { g.href = C.grupo; g.hidden = false; }
    if (!pronto) return;
    const img = document.getElementById("mapa-img");
    img.width = cfg.largura; img.height = cfg.altura; img.alt = cfg.alt || "Mapa da festa"; img.src = `${cfg.imagem}?v=2`;
    const svg = document.getElementById("mapa-spots");
    svg.setAttribute("viewBox", `0 0 ${cfg.largura} ${cfg.altura}`);
    const NS = "http://www.w3.org/2000/svg", grupos = new Map();
    cfg.espacos.forEach((e) => {
      const a = document.createElementNS(NS, "a"), pol = document.createElementNS(NS, "polygon");
      a.setAttribute("class", "spot"); a.dataset.espaco = e.nome;
      pol.setAttribute("points", e.pontos); a.append(pol); svg.append(a);
      if (!grupos.has(e.grupo)) {
        const bloco = document.createElement("div"), rot = document.createElement("p"), chips = document.createElement("div");
        bloco.className = "cam__group"; rot.className = "cam__label"; chips.className = "cam__chips";
        rot.textContent = e.grupo; bloco.append(rot, chips);
        document.getElementById("mapa-lista").append(bloco); grupos.set(e.grupo, chips);
      }
      const c = document.createElement("a");
      c.className = "chip"; c.dataset.espaco = e.nome; c.textContent = e.nome;
      grupos.get(e.grupo).append(c);
    });
    cfg.reservados = cfg.espacos.filter((e) => e.reservado).map((e) => e.nome);
  }

  // data da próxima quinta (ou de hoje, se hoje for quinta), no fuso de Brasília: "19/11"
  const proximaQuinta = () => {
    const [y, m, d] = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date()).split("-").map(Number);
    const hoje = new Date(Date.UTC(y, m - 1, d));
    const faltam = (4 - hoje.getUTCDay() + 7) % 7;      // 4 = quinta
    hoje.setUTCDate(hoje.getUTCDate() + faltam);
    return `${String(hoje.getUTCDate()).padStart(2, "0")}/${String(hoje.getUTCMonth() + 1).padStart(2, "0")}`;
  };
  // camarotes.html?festa=after → reserva para o after (nome e data vêm de config.after.camarote)
  const after = new URLSearchParams(location.search).get("festa") === "after" && C.after?.camarote;
  const festa = ehNatal ? cfg.festa : after ? after.nome : "quinta, por que não?";
  const data = ehNatal ? cfg.data : after ? after.data : proximaQuinta();
  const quando = document.getElementById("cam-quando");
  if (quando) quando.textContent = `${festa} · ${data}`;
  if (after) document.title = `Camarotes · ${festa}`;

  // cada espaço (área do mapa ou botão da lista) vira um link de WhatsApp com mensagem pronta
  const link = (espaco) => {
    const msg = (cfg.mensagem || "")
      .replaceAll("{espaco}", espaco)
      .replaceAll("{local}", cfg.local || "")
      .replaceAll("{festa}", festa)
      .replaceAll("{data}", data);
    return `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(msg)}`;
  };

  const reservados = new Set(cfg.reservados || []);

  $$("[data-espaco]").forEach((el) => {
    const espaco = el.dataset.espaco;
    if (reservados.has(espaco)) {
      // reservado: sem link, apagado e com aviso
      el.classList.add("is-reserved");
      el.setAttribute("aria-disabled", "true");
      el.setAttribute("aria-label", `${espaco} já reservado`);
      if (el instanceof SVGElement) el.setAttribute("tabindex", "0");
      else el.innerHTML = `${espaco} <small>reservado</small>`;
      return;
    }
    const href = link(espaco);
    if (el instanceof SVGElement) el.setAttribute("href", href);
    else el.href = href;
    el.setAttribute("aria-label", `Reservar ${espaco} pelo WhatsApp`);
    el.setAttribute("target", "_blank");
    el.setAttribute("rel", "noopener");
  });

  // etiqueta com o nome do espaço ao passar o mouse / focar no mapa
  const tip = document.getElementById("map-tip");
  const map = document.querySelector(".map");
  const show = (spot) => {
    const box = spot.getBoundingClientRect();
    const host = map.getBoundingClientRect();
    tip.textContent = `${spot.dataset.espaco} · ${spot.classList.contains("is-reserved") ? "reservado" : "reservar"}`;
    tip.style.left = `${box.left - host.left + box.width / 2}px`;
    tip.style.top = `${box.top - host.top}px`;
    tip.classList.add("is-on");
  };
  const hide = () => tip.classList.remove("is-on");
  $$(".spot").forEach((spot) => {
    spot.addEventListener("pointerenter", () => show(spot));
    spot.addEventListener("pointerleave", hide);
    spot.addEventListener("focus", () => show(spot));
    spot.addEventListener("blur", hide);
  });
})();
