// Kaizen dentro de optimizo.ai (22-nov-2026). Sin dependencias. Las entradas .rv las maneja o.js (clase «visto»).
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
  const enVista = (n, fn, opt) => { if (!n) return; new IntersectionObserver((es) => es.forEach((e) => fn(e.isIntersecting)), opt || { threshold: .2 }).observe(n); };
  const AG = {}; try { JSON.parse($("#kz-agentes")?.textContent || "[]").forEach((a) => { AG[a.slug] = a; }); } catch {}

  /* ── avisos con el diseño real de iOS: foto de quien escribe + ícono de la app (logos oficiales) ── */
  const AV = { "María": "maria-avatar.jpg", "Claudio": "claudio-avatar.jpg", "Emilia": "emilia-avatar.jpg", "Sofía": "sofia-avatar.jpg", "Steve": "avatar_steve.jpg" };
  const logo = (k) => { const i = el("img"); i.src = `/img/kaizen/logos/${k}.svg`; i.alt = ""; return i; };
  const FONO = '<svg viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.8 19.8 0 0 1 11.2 19a19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>';
  const nt = (app, quien, tit, txt) => {
    const d = el("div", "nt"), ic = el("div", "nt-ic");
    if (quien) { const a = el("img", "nt-av"); a.src = `/img/kaizen/av/${AV[quien]}`; a.alt = ""; const b = logo(app); b.className = "nt-app"; ic.append(a, b); }
    else { ic.classList.add("solo"); ic.append(logo(app)); }
    const tx = el("div", "nt-tx"), f = el("div", "nt-f"); f.append(el("b", "", tit), el("em", "", "ahora")); tx.append(f, el("span", "", txt)); d.append(ic, tx); return d;
  };
  const wa = (q, t) => nt("whatsapp", q, q, t), outlook = (q, t) => nt("microsoftoutlook", q, q, t), gmail = (q, t) => nt("gmail", q, q, t), meet = (t) => nt("googlemeet", null, "Google Meet", t);
  const llamada = (q, sub) => { const d = el("div", "nt call"), i = el("img"); i.src = `/img/kaizen/av/${AV[q]}`; i.alt = ""; const tx = el("div", "nt-tx"); tx.append(el("b", "", q), el("span", "", sub));
    const bt = el("div", "bt"); bt.innerHTML = `<i class="rojo">${FONO}</i><i class="verde">${FONO}</i>`; d.append(i, tx, bt); return d; };

  const UI = { maria: () => wa("María", "Hola Camila, soy María. ¿Es para una bodega o una planta?"), claudio: () => wa("Claudio", "Hola Andrés, mañana a las 10:00 es nuestra reunión. Te dejo el enlace."),
    emilia: () => outlook("Emilia", "Orden de compra recibida"), sofia: () => wa("Sofía", "Hola Marcela, hace un tiempo hablamos de tableros. ¿Lo retomamos?") };
  $$("[data-ui]").forEach((c) => { const f = UI[c.dataset.ui]; if (f) c.append(f()); });

  /* pila de avisos de un día de trabajo, en orden; siempre llena, cada aviso nuevo entra arriba */
  (() => {
    const es = $("#kz-escena"); if (!es) return;
    const L = [() => wa("María", "Hola Camila, soy María. ¿Es para una bodega o una planta?"), () => llamada("María", "Llamada · lead nuevo del anuncio"), () => meet("Reunión confirmada · jueves 10:00"),
      () => outlook("Claudio", "Confirmación de reunión · jueves 10:00"), () => wa("Claudio", "Hola Andrés, mañana a las 10:00 es nuestra reunión. Te dejo el enlace."), () => gmail("Claudio", "Minuta de la reunión y próximos pasos"),
      () => wa("Emilia", "Retomé tu cotización: ¿pudiste revisarla?"), () => outlook("Emilia", "Orden de compra recibida"), () => wa("Sofía", "Hola Marcela, hace un tiempo hablamos de tableros. ¿Lo retomamos?"),
      () => wa("Steve", "Buenos días, Félix. Hoy tienes 2 reuniones. Te dejo la ficha de cada una.")];
    const pila = el("div", "kz-pila"); es.append(pila); let k = 0;
    const mete = (animar) => {
      const d = L[k++ % L.length](), antes = $$(".nt", pila).map((n) => n.getBoundingClientRect().top);
      pila.prepend(d);
      if (animar && !quieto) {
        $$(".nt", pila).slice(1).forEach((n, j) => { const dy = antes[j] - n.getBoundingClientRect().top; n.animate([{ transform: `translateY(${dy}px)` }, { transform: "none" }], { duration: 650, easing: "cubic-bezier(.16,1,.3,1)" }); });
        d.animate([{ opacity: 0, transform: "translateY(-14px) scale(.96)" }, { opacity: 1, transform: "none" }], { duration: 600, easing: "cubic-bezier(.16,1,.3,1)" });
      }
      $$(".nt", pila).slice(5).forEach((n) => n.remove());
    };
    for (let j = 0; j < 4; j++) mete(false);
    if (quieto) return;
    let t = null;
    enVista(es, (si) => { if (si && !t) t = setInterval(() => { if (!document.hidden) mete(true); }, 2600); else if (!si) { clearInterval(t); t = null; } }, { threshold: .15 });
  })();

  /* ── el mismo lead, dos caminos: cada paso se enciende al pasar por la pantalla ── */
  (() => {
    const dc = $("#kz-dc"); if (!dc) return; const ps = $$(".kz-dc-paso", dc), ol = $(".kz-dc-pasos", dc);
    const f = () => { const lim = innerHeight * .66; let n = 0; ps.forEach((p) => { const r = p.getBoundingClientRect(), on = quieto || r.top + r.height * .35 < lim; p.classList.toggle("on", on); if (on) n++; });
      ol.style.setProperty("--p", (n / ps.length).toFixed(3)); dc.classList.toggle("fin", n === ps.length); };
    addEventListener("scroll", f, { passive: true }); addEventListener("resize", f); f();
  })();

  /* ── carrusel de agentes: el del centro se expande con su ficha; vuelta sin fin (5 copias) ── */
  (() => {
    const car = $("#kz-car"), tr = $("#kz-track"); if (!car || !tr) return;
    const cs = [...tr.children], N = cs.length / 5; let i = 2 * N, tm = null;
    cs.forEach((c, k) => { if (k < 2 * N || k >= 3 * N) { c.setAttribute("aria-hidden", "true"); c.tabIndex = -1; } });
    const sonda = el("i"); sonda.style.cssText = "position:absolute;visibility:hidden;height:0"; tr.append(sonda);
    const ancho = (v) => { sonda.style.width = `var(${v})`; return sonda.offsetWidth; };
    const pos = () => { const w = ancho("--w"), a = ancho("--a"), g = parseFloat(getComputedStyle(tr).columnGap) || 24; return i * (w + g) + a / 2 - car.clientWidth / 2; };
    const ir = (animar) => { tr.classList.toggle("sin", !animar); cs.forEach((c, k) => c.classList.toggle("act", k === i)); tr.style.transform = `translateX(${-pos()}px)`; };
    const norm = () => { const ni = 2 * N + (((i % N) + N) % N); if (ni !== i) { i = ni; ir(false); } };
    const mover = (d) => { if (i + d < N || i + d >= 4 * N) norm(); i += d; ir(!quieto); clearTimeout(tm); tm = setTimeout(norm, 950); };
    $(".kz-carb.prev").addEventListener("click", () => mover(-1)); $(".kz-carb.next").addEventListener("click", () => mover(1));
    cs.forEach((c, k) => c.addEventListener("click", (e) => { if (k !== i) { e.preventDefault(); mover(k - i); } }));
    let x0 = null, y0 = null; car.addEventListener("pointerdown", (e) => { x0 = e.clientX; y0 = e.clientY; });
    addEventListener("pointerup", (e) => { if (x0 === null) return; const dx = e.clientX - x0, dy = e.clientY - y0; x0 = null; if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) mover(dx < 0 ? 1 : -1); });
    addEventListener("resize", () => ir(false)); ir(false);
  })();

  /* ── WhatsApp de iPhone: el agente le escribe al cliente (blanco) y el cliente responde (verde, ✓✓) ── */
  const TICKS = '<svg viewBox="0 0 16 11" aria-hidden="true"><path d="M1 6l3 3 6-7M6 8.5l1 1 6-7" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const Chat = (tel) => {
    const msgs = $(".kz-wa-chat", tel), est = $(".kz-wa-who small", tel), img = $(".kz-wa-hd img", tel), nom = $(".kz-wa-who b", tel); let slug = null, n = 0;
    const burbuja = (m, k) => { const lado = m[0] === "a" ? "in" : "out", b = el("div", `kz-m ${lado}`); b.dataset.lado = lado; b.append(document.createTextNode(m[1]));
      const h = el("span", "hr", "10:" + String(2 + k * 2).padStart(2, "0")); if (lado === "out") h.insertAdjacentHTML("beforeend", TICKS); b.append(h); return b; };
    const colas = () => { const bs = $$(".kz-m", msgs); bs.forEach((b, j) => { const s = bs[j + 1]; b.classList.toggle("cola", !s || s.dataset.lado !== b.dataset.lado); }); };
    return {
      agente(s) { if (s === slug) return; slug = s; const a = AG[s]; img.src = `/img/kaizen/av/${a.foto}`; nom.textContent = a.nombre; msgs.replaceChildren(el("div", "kz-wa-fecha", "Hoy")); n = 0; },
      total: () => AG[slug].chat.length,
      hasta(k, escribiendo) { const a = AG[slug]; k = Math.max(0, Math.min(a.chat.length, k));
        while (n < k) { msgs.append(burbuja(a.chat[n], n)); n++; }
        while (n > k) { const bs = $$(".kz-m", msgs); bs[bs.length - 1].remove(); n--; }
        colas(); est.textContent = escribiendo && n < a.chat.length && a.chat[n][0] === "a" ? "escribiendo…" : "en línea";
        msgs.scrollTo({ top: msgs.scrollHeight, behavior: quieto ? "auto" : "smooth" }); return n; },
    };
  };
  /* conversación de la página de Kaizen: escena fija; cada tramo de scroll muestra el mensaje siguiente */
  (() => {
    const sec = $("#conversacion"); if (!sec) return;
    const tel = $(".kz-ip", sec), ficha = $("#kz-ficha"), bs = $$(".kz-pest button", sec), barra = $("#kz-conv-barra"), c = Chat(tel); let actual = bs[0].dataset.ag;
    const pinta = (s) => { ficha.replaceChildren($("#kz-ficha-" + s).content.cloneNode(true)); ficha.classList.remove("cambia"); void ficha.offsetWidth; ficha.classList.add("cambia"); };
    const f = () => { const r = sec.getBoundingClientRect(), largo = Math.max(1, r.height - innerHeight); let p = Math.min(1, Math.max(0, -r.top / largo)); if (quieto) p = 1;
      const tot = c.total(), pos = 1 + p * (tot - .4), k = Math.min(tot, Math.floor(pos)), n = c.hasta(k, pos - k > .45);
      const lis = $$("li", ficha), on = Math.ceil(n / tot * lis.length); lis.forEach((l, j) => l.classList.toggle("on", j < on));
      if (barra) barra.style.transform = `scaleX(${p.toFixed(3)})`; };
    bs.forEach((b) => b.addEventListener("click", () => { bs.forEach((x) => x.setAttribute("aria-selected", x === b ? "true" : "false")); actual = b.dataset.ag; c.agente(actual); pinta(actual); f(); }));
    c.agente(actual); pinta(actual); addEventListener("scroll", f, { passive: true }); addEventListener("resize", f); f();
  })();
  /* páginas de cada agente: al verlo, la conversación aparece mensaje a mensaje */
  $$(".kz-ip[data-chat]").forEach((t) => { if (t.closest("#conversacion")) return; const c = Chat(t); let hecho = false; c.agente(t.dataset.chat);
    enVista(t, (si) => { if (!si || hecho) return; hecho = true; const tot = c.total(); if (quieto) { c.hasta(tot); return; } let k = 0; const sig = () => { c.hasta(k, true); if (k++ < tot) setTimeout(sig, k === 1 ? 200 : 650); }; sig(); }, { threshold: .35 }); });

  /* ── cómo funciona: la pieza del paso que está al centro ── */
  (() => {
    const ps = $$("[data-kz-paso]"); if (!ps.length) return; const vs = $$(".kz-pv"), n = $("#kz-pasos-n"); let act = -1;
    const f = () => { const c = innerHeight / 2; let mejor = 0, d = 1e9; ps.forEach((p, k) => { const r = p.getBoundingClientRect(), dd = Math.abs(r.top + r.height / 2 - c); if (dd < d) { d = dd; mejor = k; } });
      if (mejor === act) return; act = mejor; ps.forEach((p, k) => p.classList.toggle("on", k === act)); vs.forEach((v, k) => v.classList.toggle("on", k === act)); if (n) n.textContent = `0${act + 1} / 0${ps.length}`; };
    addEventListener("scroll", f, { passive: true }); f();
    $$(".kz-paso-vm").forEach((v) => enVista(v, (si) => { if (si) v.classList.add("on"); }, { threshold: .4 }));
  })();

  /* ── ¿cómo lo haces hoy?: la píldora se mueve y cambia la columna «Sin Kaizen» (rojo si no lo resuelve) ── */
  (() => {
    const c = $("#kz-cmp"); if (!c) return; const bs = $$(".kz-cmp-sel button", c), ind = $(".kz-cmp-sel > i", c), sin = $$(".kz-cmp-sin", c);
    const pos = (b) => { ind.style.width = b.offsetWidth + "px"; ind.style.transform = `translateX(${b.offsetLeft}px)`; };
    const elige = (i) => { bs.forEach((b, k) => b.setAttribute("aria-selected", k === i ? "true" : "false")); pos(bs[i]);
      sin.forEach((h, k) => { const v = JSON.parse(h.dataset.v)[i]; if (h.textContent === v) return; const pon = () => { h.textContent = v; h.classList.toggle("mal", v !== "Sí"); h.classList.remove("sale"); };
        if (quieto) pon(); else { h.classList.add("sale"); setTimeout(pon, 180 + k * 40); } }); };
    bs.forEach((b, i) => b.addEventListener("click", () => elige(i)));
    addEventListener("resize", () => pos($('[aria-selected="true"]', c)));
    (document.fonts?.ready || Promise.resolve()).then(() => pos(bs[0])); pos(bs[0]);
  })();

  /* ── preguntas: barra + sugeridas (como las soluciones de Neisstech). Responde con lo aprobado de esta página;
        si no sabe, ofrece el Discovery. La lista de abajo queda visible para Google. ── */
  $$("[data-kz-faq]").forEach((faq) => {
    let datos = {}; try { datos = JSON.parse($("[data-kz-faq-datos]", faq).textContent); } catch {}
    const log = $(".kz-faq-log", faq), form = $("form", faq), entrada = $("input", form); let ocupado = false;
    const sinT = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    const fin = () => log.scrollTo({ top: log.scrollHeight, behavior: quieto ? "auto" : "smooth" });
    const msg = (txt, quien) => { const d = el("div", `kz-fm kz-fm-${quien}`); if (quien === "ia") { const i = el("img"); i.src = "/img/marca/kaizen-iso.svg"; i.alt = ""; d.append(i); } const p = el("p"); if (txt) p.textContent = txt; d.append(p); log.append(d); fin(); return d; };
    const espera = (ms) => new Promise((r) => setTimeout(r, ms));
    const busca = (q) => { const t = sinT(q), pal = t.split(/[^a-z0-9ñ]+/).filter((w) => w.length > 2); let mejor = null, pts = 0;
      (datos.respuestas || []).forEach((r) => { let p = 0; r.k.forEach((k) => { const kk = sinT(k); if (kk.includes(" ")) { if (t.includes(kk)) p += 3; } else if (pal.includes(kk)) p += 2; else if (kk.length >= 5 && pal.some((w) => w.length >= 5 && (w.startsWith(kk) || kk.startsWith(w)))) p += 1; }); if (p > pts) { pts = p; mejor = r; } });
      return pts >= 2 ? mejor : null; };
    const pregunta = async (q, fija) => { q = (q || "").trim(); if (!q || ocupado) return; ocupado = true; msg(q, "yo"); faq.classList.add("con-log");
      const d = msg("", "ia"); d.classList.add("kz-pensando"); $("p", d).innerHTML = "<i></i><i></i><i></i>"; await espera(quieto ? 0 : 480);
      let texto = fija || "", cta = false; if (!texto) { const r = busca(q); if (r) texto = r.a; else { texto = datos.noSe; cta = true; } }
      d.classList.remove("kz-pensando"); const p = $("p", d); p.textContent = "";
      if (quieto) p.textContent = texto; else { const w = texto.split(" "); for (let i = 0; i < w.length; i++) { p.textContent = w.slice(0, i + 1).join(" "); if (i % 3 === 0) fin(); await espera(22); } }
      if (cta) { const x = el("div", "kz-fm-acc"), a = el("a", "btn btn--tinta btn--chico", "Agenda tu Discovery"); a.href = datos.disc || "/contacto/"; x.append(a); d.append(x); }
      fin(); ocupado = false; };
    form.addEventListener("submit", (e) => { e.preventDefault(); pregunta(entrada.value); entrada.value = ""; });
    $$(".kz-faq-sugs button", faq).forEach((b) => b.addEventListener("click", () => { pregunta(b.textContent, b.dataset.a); b.classList.add("usada"); }));
  });
})();
