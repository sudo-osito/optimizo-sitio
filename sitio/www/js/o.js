// Optimizo · sitio completo. Sin dependencias.
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Cabecera: blanca sólida apenas se baja (o siempre en páginas sin héroe con imagen)
  const hdr = $("#hdr");
  const alBajar = () => hdr.classList.toggle("solida", scrollY > 24 || !document.body.classList.contains("hdr-claro"));
  alBajar(); addEventListener("scroll", alBajar, { passive: true });

  // Menú del celular
  const menu = $("#menu"), abrir = $("#menu-abrir"), cerrar = $("#menu-cerrar");
  const setMenu = (on) => { menu.hidden = !on; abrir.setAttribute("aria-expanded", on); document.documentElement.style.overflow = on ? "hidden" : ""; if (on) cerrar.focus(); else abrir.focus(); };
  abrir?.addEventListener("click", () => setMenu(true));
  cerrar?.addEventListener("click", () => setMenu(false));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && !menu.hidden) setMenu(false); });

  // Entradas al aparecer
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("visto"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px", threshold: .08 });
  $$(".rv, .paso").forEach((el) => quieto ? el.classList.add("visto") : io.observe(el));

  // Videos: solo corren mientras se ven (ahorra batería y CPU)
  const vio = new IntersectionObserver((es) => es.forEach((e) => {
    const v = e.target;
    if (e.isIntersecting && !quieto) { const p = v.play(); p && p.catch(() => {}); } else v.pause();
  }), { threshold: .15 });
  $$("video[data-auto]").forEach((v) => { v.muted = true; v.playsInline = true; vio.observe(v); });

  // Palabra que se escribe y se borra, como teclado (héroe de la portada)
  const viva = $("[data-palabras]");
  if (viva) {
    const pal = viva.dataset.palabras.split("|");
    if (!quieto && pal.length > 1) {
      let i = 0;
      const escribir = async () => {
        const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
        for (;;) {
          await esperar(2600);
          viva.classList.add("escribiendo");
          for (let t = viva.textContent; t.length; t = t.slice(0, -1)) { viva.textContent = t.slice(0, -1); await esperar(45); }
          i = (i + 1) % pal.length;
          for (const c of pal[i]) { viva.textContent += c; await esperar(85); }
          viva.classList.remove("escribiendo");
        }
      };
      escribir();
    }
  }

  // Formulario del Discovery: arma el mensaje y lo abre en WhatsApp de Optimizo
  const f = $("#f-discovery");
  if (f) {
    const borr = "optimizo_discovery";
    try { const g = JSON.parse(localStorage.getItem(borr) || "{}"); for (const [k, v] of Object.entries(g)) { const el = f.elements[k]; if (el && el.type !== "checkbox") el.value = v; } } catch {}
    f.addEventListener("input", () => { try { const d = {}; for (const el of f.elements) if (el.name && el.type !== "checkbox") d[el.name] = el.value; localStorage.setItem(borr, JSON.stringify(d)); } catch {} });
    f.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!f.reportValidity()) return;
      const d = new FormData(f), int = d.getAll("interes");
      const txt = [
        "Hola, quiero agendar un Discovery con Optimizo.",
        `Nombre: ${d.get("nombre")}`,
        `Empresa: ${d.get("empresa")}`,
        d.get("cargo") ? `Cargo: ${d.get("cargo")}` : "",
        d.get("equipo") ? `Equipo comercial: ${d.get("equipo")}` : "",
        `Correo: ${d.get("correo")}`,
        d.get("telefono") ? `Teléfono: ${d.get("telefono")}` : "",
        int.length ? `Me interesa: ${int.join(", ")}` : "",
        d.get("mensaje") ? `Qué quiero mejorar: ${d.get("mensaje")}` : "",
      ].filter(Boolean).join("\n");
      window.open(`https://wa.me/${f.dataset.wa}?text=${encodeURIComponent(txt)}`, "_blank", "noopener");
      const ok = $("#f-ok"); if (ok) { ok.hidden = false; ok.focus(); }
    });
    // ?interes=Lumina marca la casilla al llegar desde una solución
    const q = new URLSearchParams(location.search).get("interes");
    if (q) $$('input[name="interes"]', f).forEach((c) => { if (c.value.toLowerCase() === q.toLowerCase()) c.checked = true; });
  }

  // Blog: filtro por tema (sin JS se ven todos)
  const fil = $$(".filtros .chip");
  fil.forEach((b) => b.addEventListener("click", () => {
    fil.forEach((x) => x.classList.toggle("activo", x === b));
    const k = b.dataset.filtro;
    $$("#posts .post").forEach((p) => { p.hidden = !!k && p.dataset.cat !== k; if (!p.hidden) p.classList.add("visto"); });
  }));

  const y = $("#anio"); if (y) y.textContent = new Date().getFullYear();
})();
