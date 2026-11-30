(() => {
  const C = window.WHYNOT;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- conteúdo vindo do config ---------- */
  $$('[data-bind="instagramHandle"]').forEach((el) => { el.textContent = C.instagramHandle; });
  $$('[data-href="instagram"]').forEach((el) => { el.href = C.instagram; });

  // botão do grupo VIP: só aparece quando o link está preenchido no config
  const grupoBtn = $("#grupo-btn");
  if (grupoBtn && C.grupo) { grupoBtn.href = C.grupo; grupoBtn.hidden = false; }

  // botões "Comprar ingresso": um para cada festa em planejamento/confirmada no CRM
  const ingressos = $("#ingressos");
  if (ingressos && C.crm) carregarIngressos();

  async function carregarIngressos() {
    try {
      const res = await fetch(`${C.crm.replace(/\/$/, "")}/api/festas-publicas`);
      if (!res.ok) return;
      const { festas } = await res.json();
      if (!festas?.length) return;
      const dia = (iso) => {
        if (!iso) return "";
        const [y, m, d] = iso.split("-").map(Number);
        return new Date(y, m - 1, d).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
      };
      const varias = festas.length > 1;
      for (const f of festas) {
        const a = document.createElement("a");
        a.className = "btn btn--ember";
        a.href = `/ingressos/${encodeURIComponent(f.ref)}`; // a página de vendas fica neste domínio (vercel.json repassa para o CRM)
        a.textContent = varias ? `Ingresso · ${f.nome}${f.data ? ` · ${dia(f.data)}` : ""}` : "Comprar ingresso";
        ingressos.append(a);
      }
      ingressos.hidden = false;
    } catch {
      // sem conexão com o CRM: o site segue sem o botão
    }
  }

  /* ---------- quinta, por que não? (Bally Club) ----------
     Horário e local vêm do config. O banner da line-up aparece até o dia da quinta
     configurada (fuso de Brasília) e some sozinho depois, até entrar o da semana seguinte. */
  if (document.body.classList.contains("quinta")) { setupAfter(); setupQuinta(); setupParceria(); }

  /* ---------- parceria da quinta: tema temporário até config.parceria.ate ---------- */
  function setupParceria() {
    const p = C.parceria;
    if (!p?.ate || !(Date.parse(p.ate) > Date.now())) return;
    document.body.classList.add(`tema-${p.tema}`);
    const [l1, l2] = p.titulo || [];
    if (l1) $("#q-title-1").textContent = l1;
    if (l2) $("#q-title-2").innerHTML = l2;
    const tit = $("#q-title"); tit.setAttribute("aria-label", [l1, l2].join(" ").replace(/<[^>]+>/g, ""));
    if (p.quando) $("#q-quando").textContent = p.quando;
    $("#q-especial").hidden = true;
    $("#q-parceria-com").textContent = p.com || "";
    const logo = $("#q-parceria-logo");
    if (p.logo) { logo.src = p.logo; logo.alt = p.logoAlt || p.com || ""; } else logo.remove();
    const ol = $("#q-line");
    (p.lineup || []).forEach(([h, n]) => {
      const li = document.createElement("li");
      li.innerHTML = `<span class="q-line__h"></span><span class="q-line__n"></span>`;
      li.firstChild.textContent = h; li.lastChild.textContent = n;
      ol.append(li);
    });
    if (!ol.children.length) ol.remove();
    if (p.ingressos) { const b = $("#q-ingresso"); b.href = p.ingressos; b.hidden = false; }
    $("#q-parceria").hidden = false;
    document.title = `${[l1, l2].join(" ").replace(/<[^>]+>/g, "")} · why not? × Bally Club`;
  }

  /* ---------- afterzin: destaque até config.after.ate ----------
     Ativo: vira o topo da página (com a logo viva) e a quinta desce, menor.
     Depois do fim, o bloco sai e o site volta a ser só a quinta. */
  function setupAfter() {
    const a = C.after;
    const box = $("#after");
    if (!box) return;
    const fim = a?.ate ? Date.parse(a.ate) : 0;
    if (!a || !(fim > Date.now())) { box.remove(); return; }

    box.hidden = false;
    document.body.classList.add("com-after");
    // a logo viva passa a ser o "afterzin"; o "quinta," fica com extrusão fixa
    const q = $(".q-stack");
    q.classList.remove("hero__stack");
    $(".af__stack").classList.add("hero__stack");
    $("#q-antes").hidden = false;

    if (a.quando) $("#af-quando").textContent = a.quando;
    if (a.nota) $("#af-nota").textContent = a.nota;
    const btn = $("#af-ingresso");
    if (a.ingressos) { btn.href = a.ingressos; btn.hidden = false; }

    const ul = $("#af-lineup");
    if (a.lineup?.length) a.lineup.forEach((n, i) => {
      const li = document.createElement("li");
      if (i === 0 && a.logoHeadliner) {
        const img = new Image(); img.src = `${a.logoHeadliner}?v=1`; img.alt = n; img.className = "af__logo";
        li.append(img);
      } else li.textContent = n;
      ul.append(li);
    });
    else ul.remove();
    if (a.poster) {
      const img = $("#af-poster");
      img.src = `${a.poster}?v=4`;
      img.alt = `afterzin why not? na Bally Club, ${a.quando || ""}.${a.lineup?.length ? ` Line-up: ${a.lineup.join(", ")}.` : ""}`;
    } else $(".af__poster").remove();

    // relógio: conta até o início; durante o after mostra "rolando agora"
    const ini = Date.parse(a.inicio);
    const dig = $("#af-digitos"), rot = $("#af-relogio-rotulo");
    const pad = (n) => String(n).padStart(2, "0");
    const tick = () => {
      const now = Date.now();
      if (now >= fim) { box.remove(); document.body.classList.remove("com-after"); return; }
      if (!(ini > now)) { rot.textContent = "rolando agora"; dig.innerHTML = '<b class="af__live">ao vivo na bally</b>'; return; }
      let s = Math.floor((ini - now) / 1000);
      const d = Math.floor(s / 86400); s %= 86400;
      const h = Math.floor(s / 3600); s %= 3600;
      const m = Math.floor(s / 60); s %= 60;
      dig.innerHTML = [[d, "dias"], [h, "h"], [m, "min"], [s, "s"]]
        .map(([v, u]) => `<span><b>${pad(v)}</b><small>${u}</small></span>`).join("");
      setTimeout(tick, 1000 - (now % 1000));
    };
    tick();
  }

  function setupQuinta() {
    const q = C.quinta || {};
    const quando = $("#q-quando");
    if (quando && q.horario) quando.textContent = `toda quinta · ${q.horario} · ${(q.local || "Bally Club").toLowerCase()}`;

    const sem = C.semana || {};
    const hojeSP = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date());
    const esp = $("#q-especial");
    if (esp && sem.especial && sem.data && sem.data >= hojeSP) {
      const [, mm, dd] = sem.data.split("-");
      esp.textContent = `${sem.data === hojeSP ? "hoje" : `quinta ${dd}.${mm}`} · ${sem.especial.replace(/^edição /, "")}`;
      esp.hidden = false;
    }
    const box = $("#q-semana");
    const img = $("#q-banner");
    if (!box || !img || !sem.banner || !sem.data) return;
    const hoje = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date());
    if (sem.data < hoje) return;   // quinta já passou: espera o banner novo
    const [, m, d] = sem.data.split("-");
    img.src = `${sem.banner}?v=${sem.data}`;
    img.alt = `Line-up da quinta, por que não? do dia ${d}/${m} na Bally Club`;
    $("#q-semana-titulo").textContent = sem.data === hoje ? "é hoje · line-up" : `line-up · quinta ${d}.${m}`;
    box.hidden = false;
  }

  /* ---------- coming soon: lanterna + falha de luz ----------
     A tela fica no breu e a "lanterna" acompanha o mouse (ou o dedo). Dentro do facho
     aparecem frases escritas na parede. Sem mouse, a luz vagueia sozinha.
     A cada 10 s a logo pisca, como uma lâmpada falhando. */
  if (document.body.classList.contains("soon")) setupSoon();

  function setupSoon() {
    pumpkinsIn();
    const root = document.body.style;
    const radius = () => Math.max(130, Math.min(innerWidth, innerHeight) * 0.24);
    let tx = innerWidth / 2, ty = innerHeight * 0.45, x = tx, y = ty, r = radius();
    let lastInput = -1e9;
    const set = () => {
      root.setProperty("--lx", `${x.toFixed(1)}px`);
      root.setProperty("--ly", `${y.toFixed(1)}px`);
      root.setProperty("--lr", `${r.toFixed(1)}px`);
    };
    set();
    addEventListener("resize", () => { r = radius(); set(); });

    if (reduceMotion) {
      // sem movimento: luz parada, um pouco maior
      r = radius() * 1.6; set();
      return;
    }

    const follow = (e) => { tx = e.clientX; ty = e.clientY; lastInput = performance.now(); };
    addEventListener("pointermove", follow, { passive: true });
    addEventListener("pointerdown", follow, { passive: true });

    const tick = (now) => {
      // 3 s sem mexer: a luz passa a vagar sozinha pela tela
      if (now - lastInput > 3000) {
        tx = innerWidth * (0.5 + 0.38 * Math.sin(now * 0.00031));
        ty = innerHeight * (0.5 + 0.32 * Math.sin(now * 0.00047 + 1.3));
      }
      x += (tx - x) * 0.09;
      y += (ty - y) * 0.09;
      // a lanterna "respira" de leve, como chama
      r = radius() * (1 + Math.sin(now * 0.004) * 0.015 + Math.sin(now * 0.0113) * 0.01);
      set();
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);

    // falha de luz na logo: pisca a cada 10 s
    const logo = $(".hero__stack");
    const flicker = () => {
      logo.classList.remove("is-flicker");
      void logo.offsetWidth;
      logo.classList.add("is-flicker");
    };
    setInterval(flicker, 10000);
  }

  /* ---------- abóboras: entrada ----------
     A entrada só começa quando a página está visível e as fontes carregaram
     (ou depois de 1,2 s, o que vier antes). Também repete quando a pessoa
     volta pro site pelo botão "voltar" do navegador. */
  function pumpkinsIn() {
    const body = document.body;
    const go = () => {
      if (document.hidden) {
        document.addEventListener("visibilitychange", go, { once: true });
        return;
      }
      body.classList.remove("pk-in");
      void body.offsetWidth;
      body.classList.add("pk-in");
    };
    const ready = Promise.race([
      document.fonts ? document.fonts.ready : Promise.resolve(),
      new Promise((r) => setTimeout(r, 1200)),
    ]);
    ready.then(() => requestAnimationFrame(go));
    addEventListener("pageshow", (e) => { if (e.persisted) go(); });
  }

  /* ---------- logo viva ----------
     Cada letra tem a própria extrusão 3D. Uma onda lenta passa pelas letras,
     as que ficam perto do cursor saltam pra frente, e um clique/toque solta
     uma onda de choque a partir do ponto tocado. A "luz" segue o mouse; no
     celular ela gira sozinha. */
  const stack = $(".hero__stack");
  // menos camadas em telas pequenas (celular mais leve), mesma profundidade total
  const layers = matchMedia("(max-width: 640px)").matches ? 12 : 20;
  // cores da extrusão: quintas = lavanda → breu; tema "em breve" = osso → brasa → breu; senão, gelo → breu
  const soon = document.body.classList.contains("soon");
  const quinta = document.body.classList.contains("quinta");
  const comAfter = document.body.classList.contains("com-after");
  const baruc = document.body.classList.contains("tema-baruc") && !comAfter;
  const natal = document.body.classList.contains("tema-natal");
  const ramp = (() => {
    const stops = natal   // dourado, vermelho, vinho
      ? [[0, [0xf3, 0xd9, 0x8f]], [0.22, [0xd6, 0x1c, 0x2a]], [0.6, [0x6a, 0x0b, 0x17]], [1, [0x17, 0x04, 0x07]]]
      : baruc
      ? [[0, [0xf0, 0xb8, 0xbc]], [0.3, [0xe3, 0x26, 0x2e]], [0.65, [0x6e, 0x12, 0x22]], [1, [0x0c, 0x06, 0x08]]]
      : comAfter
      ? [[0, [0xd6, 0xd8, 0xda]], [0.35, [0x8a, 0x8e, 0x92]], [0.7, [0x26, 0x28, 0x2b]], [1, [0x08, 0x09, 0x0a]]]
      : quinta
      ? [[0, [0xd9, 0xd0, 0xe8]], [0.35, [0x8f, 0x80, 0xa8]], [0.7, [0x2a, 0x22, 0x36]], [1, [0x09, 0x08, 0x0c]]]
      : soon
      ? [[0, [0xd8, 0xcd, 0xb6]], [0.3, [0xb0, 0x4a, 0x1a]], [0.65, [0x3a, 0x12, 0x06]], [1, [0x05, 0x04, 0x04]]]
      : [[0, [0xc6, 0xdd, 0xe3]], [1, [0x03, 0x09, 0x0b]]];
    const at = (t) => {
      let i = 0;
      while (i < stops.length - 2 && t > stops[i + 1][0]) i++;
      const [t0, c0] = stops[i], [t1, c1] = stops[i + 1];
      const k = (t - t0) / (t1 - t0);
      return "rgb(" + c0.map((v, j) => Math.round(v + (c1[j] - v) * k)).join(",") + ")";
    };
    return Array.from({ length: layers }, (_, i) => at(Math.pow(i / (layers - 1), 0.8)));
  })();
  // text-shadow: usado só no modo sem animação
  const shadow = (dx, dy) =>
    ramp.map((c, i) => `${(dx * (i + 1)).toFixed(2)}px ${(dy * (i + 1)).toFixed(2)}px 0 ${c}`).join(",");

  // profundidade proporcional ao tamanho da letra (fica igual no celular e no desktop)
  let unit = 1, fontPx = 120;
  const measureFont = () => { fontPx = parseFloat(getComputedStyle(stack).fontSize); unit = (fontPx / 120) * (20 / layers); };
  measureFont();

  if (reduceMotion) {
    const still = () => $$(".extrude", stack).forEach((el) => (el.style.textShadow = shadow(-unit, unit)));
    still();
    addEventListener("resize", () => { measureFont(); still(); });
    return;
  }

  // Cada linha vira uma pilha de cópias: a de cima é a face, as de baixo são
  // as camadas da extrusão (como os "degraus" da logo original). Assim a
  // profundidade de todas as letras fica sempre atrás da face de todas.
  const letters = [];
  $$(".extrude", stack).forEach((line, L) => {
    const chars = [...line.textContent];
    line.textContent = "";
    line.style.textShadow = "none";
    const copies = [];
    for (let k = layers; k >= 0; k--) {           // da mais funda (k = layers) até a face (k = 0)
      const copy = document.createElement("span");
      copy.className = k ? "ex-layer" : "ex-face";
      if (k) copy.style.color = ramp[k - 1];
      copy.setAttribute("aria-hidden", "true");
      chars.forEach((ch) => {
        const el = document.createElement("span");
        el.className = "ch";
        el.textContent = ch === " " ? " " : ch;
        copy.appendChild(el);
      });
      line.appendChild(copy);
      copies[k] = copy;
    }
    chars.forEach((_, i) => {
      letters.push({
        el: copies[0].children[i],
        layers: copies.slice(1).map((c) => c.children[i]),   // layers[0] = camada 1 (logo atrás da face)
        L, i, order: L * 8 + i, cx: 0, cy: 0, kick: -1e9,
      });
    });
  });

  const measureLetters = () => {
    measureFont();
    letters.forEach((l) => {
      const r = l.el.getBoundingClientRect();
      l.cx = r.left + r.width / 2 + scrollX;
      l.cy = r.top + r.height / 2 + scrollY;
    });
  };
  measureLetters();
  document.fonts?.ready.then(measureLetters);
  addEventListener("resize", measureLetters);

  const finePointer = matchMedia("(pointer: fine)").matches;
  const ptr = { x: -1e4, y: -1e4, on: false };
  if (finePointer) {
    addEventListener("pointermove", (e) => { ptr.x = e.clientX + scrollX; ptr.y = e.clientY + scrollY; ptr.on = true; }, { passive: true });
    document.documentElement.addEventListener("pointerleave", () => { ptr.on = false; });
  }

  // clique/toque na logo: onda de choque a partir do ponto
  stack.addEventListener("pointerdown", (e) => {
    const now = performance.now(), x = e.clientX + scrollX, y = e.clientY + scrollY;
    letters.forEach((l) => { l.kick = now + Math.hypot(l.cx - x, l.cy - y) * 0.9; });
  });

  const ease = (p) => 1 - Math.pow(1 - p, 3);
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  let lx = -1, ly = 1;        // direção atual da extrusão (luz)
  let running = true, t0 = performance.now();

  function frame(now) {
    if (!running) return;
    const t = now - t0;

    // luz: segue o mouse; sem mouse, gira devagar sozinha
    let tx, ty;
    if (ptr.on) {
      tx = -1 - ((ptr.x - scrollX) / innerWidth - 0.5) * 1.4;
      ty = 1 - ((ptr.y - scrollY) / innerHeight - 0.5) * 1.4;
    } else {
      tx = -1 + 0.45 * Math.cos(t * 0.0005);
      ty = 1 + 0.45 * Math.sin(t * 0.0005);
    }
    lx += (tx - lx) * 0.08;
    ly += (ty - ly) * 0.08;

    const reach = fontPx * 0.9;
    for (const l of letters) {
      const intro = ease(clamp01((t - 200 - l.order * 55) / 800));
      const wave = (Math.sin(t * 0.0016 - (l.i * 0.55 + l.L * 0.9)) + 1) / 2;
      const d = ptr.on ? Math.hypot(ptr.x - l.cx, ptr.y - l.cy) / reach : 99;
      const hover = Math.exp(-d * d);
      const age = now - l.kick;
      const kick = age > 0 && age < 480 ? Math.sin((Math.PI * age) / 480) : 0;

      const lift = 0.3 * wave + 1.1 * hover + 1.3 * kick;
      const depth = unit * intro * (1 + 0.4 * lift);      // px por camada
      const mx = 0.035 * lift * fontPx;                   // a face sobe contra a sombra
      const my = -mx + (1 - intro) * 0.35 * fontPx;
      const op = intro.toFixed(3);
      l.el.style.transform = `translate(${mx.toFixed(1)}px,${my.toFixed(1)}px)`;
      l.el.style.opacity = op;
      for (let k = 0; k < l.layers.length; k++) {
        const s = l.layers[k].style;
        s.transform = `translate(${(mx + lx * depth * (k + 1)).toFixed(1)}px,${(my + ly * depth * (k + 1)).toFixed(1)}px)`;
        s.opacity = op;
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  // pausa quando a logo sai da tela
  new IntersectionObserver(([e]) => {
    const was = running;
    running = e.isIntersecting;
    if (running && !was) requestAnimationFrame(frame);
  }).observe(stack);
})();
