"""Blog de Optimizo (22-nov-2026).

Cada artículo es un .md en sitio/blog/ con cabecera simple (clave: valor) y cuerpo en Markdown mínimo:
párrafos, ## y ###, listas con - o 1., **negrita**, *cursiva*, [enlaces](url) y > nota.
La sección «## Preguntas frecuentes» se convierte en preguntas desplegables + JSON-LD FAQPage.
Lo llama construir.py: blog.paginas(c) arma /blog/ y /blog/<slug>/; blog.teaser(c, sol) arma la sección de 3 artículos.
"""
import datetime, html, pathlib, re

DIR = pathlib.Path(__file__).resolve().parent / "blog"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
SOL = {  # a qué página lleva «Llévalo a tu empresa»
    "kaizen": ("Kaizen", "/img/marca/kaizen.svg", "Agentes de IA para tu equipo comercial: atienden, agendan, siguen y reactivan por WhatsApp, llamada y correo.", "/soluciones/kaizen/", "Kaizen"),
    "lumina": ("Lumina", "/img/marca/lumina.svg", "Visión artificial con IA: cámaras que detectan riesgos, avisan en el momento y dejan la evidencia lista.", "/soluciones/lumina/", "Lumina"),
    "medula": ("Medula", "/img/marca/medula.svg", "La memoria de tu IA: tu ChatGPT o Claude con memoria y acceso a tus apps. Empieza gratis.", "/soluciones/medula/", "Medula"),
    "agentes": ("Agentes de IA", "/img/marca/optimizo.svg", "Flujos de agentes para ventas, operaciones, logística y finanzas, conectados a lo que ya usas.", "/soluciones/agentes-de-ia/", "Automatización"),
    "optimizo": ("Optimizo", "/img/marca/optimizo.svg", "Armamos sistemas con inteligencia artificial, software y automatización alrededor de tu operación.", "/servicios/", ""),
}


def fecha_txt(f):
    d = datetime.date.fromisoformat(f)
    return f"{d.day} {MESES[d.month - 1]} {d.year}"


def slug(t):
    t = t.lower()
    for a, b in zip("áéíóúüñ¿?¡!", "aeiouun    "):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def en_linea(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<i>\1</i>", t)
    def enl(m):
        txt, url = m.group(1), m.group(2)
        ext = url.startswith("http") and "optimizo.ai" not in url
        return f'<a href="{url}"{" rel=noopener" if ext else ""}>{txt}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", enl, t)


def leer(p):
    txt = p.read_text(encoding="utf-8")
    _, cab, cuerpo = txt.split("---", 2)
    meta = {}
    for ln in cab.strip().splitlines():
        k, v = ln.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["slug"] = p.stem
    meta["cuerpo"] = cuerpo.strip()
    meta["min"] = max(2, round(len(re.findall(r"\w+", cuerpo)) / 200))
    return meta


def md(cuerpo):
    """Devuelve (html del artículo, índice [(id, título)], preguntas [(q, r)])."""
    out, toc, faq = [], [], []
    bloques = re.split(r"\n\s*\n", cuerpo)
    en_faq, q_act = False, None
    for b in bloques:
        b = b.strip()
        if not b:
            continue
        if b.startswith("## "):
            t = b[3:].strip()
            en_faq = t.lower().startswith("preguntas frecuentes")
            if en_faq:
                continue
            i = slug(t)
            toc.append((i, t))
            out.append(f'<h2 id="{i}">{en_linea(t)}</h2>')
        elif b.startswith("### "):
            lineas = b.splitlines()
            t = lineas[0][4:].strip()
            resto = " ".join(x.strip() for x in lineas[1:]).strip()
            if en_faq:
                q_act = t
                if resto:
                    faq.append((t, resto)); q_act = None
                continue
            out.append(f"<h3>{en_linea(t)}</h3>")
            if resto:
                out.append(f"<p>{en_linea(resto)}</p>")
        elif en_faq and q_act:
            faq.append((q_act, " ".join(x.strip() for x in b.splitlines()))); q_act = None
        elif re.match(r"^- ", b):
            items = [x[2:].strip() for x in b.splitlines() if x.startswith("- ")]
            out.append("<ul>" + "".join(f"<li>{en_linea(x)}</li>" for x in items) + "</ul>")
        elif re.match(r"^\d+\. ", b):
            items = [re.sub(r"^\d+\.\s+", "", x).strip() for x in b.splitlines() if re.match(r"^\d+\. ", x)]
            out.append("<ol>" + "".join(f"<li>{en_linea(x)}</li>" for x in items) + "</ol>")
        elif b.startswith("> "):
            t = " ".join(x[2:].strip() for x in b.splitlines())
            out.append(f'<aside class="nota-art">{en_linea(t)}</aside>')
        else:
            out.append(f"<p>{en_linea(' '.join(x.strip() for x in b.splitlines()))}</p>")
    return "\n".join(out), toc, faq


def articulos():
    arts = [leer(p) for p in DIR.glob("*.md")]
    return sorted(arts, key=lambda a: (a["fecha"], a.get("orden", "0")), reverse=True)


def tarjeta(c, a, grande=False, i=0):
    return f'''<a class="post{" post--grande" if grande else ""} rv" style="--d:{(i % 3) * .06:.2f}s" href="/blog/{a["slug"]}/" data-cat="{c.e(a["categoria"])}">
  <div class="post-img"><img src="{a["portada"]}" alt="" loading="lazy" decoding="async" width="1024" height="576"></div>
  <div class="post-t"><small>{c.e(a["categoria"])} · {fecha_txt(a["fecha"])} · {a["min"]} min</small><h3>{c.e(a["titulo"])}</h3>{f'<p>{c.e(a["resumen"])}</p>' if grande else ''}<span class="enlace">Leer {c.FLECHA}</span></div>
</a>'''


def teaser(c, sol=None, n=3, nube=False):
    arts = articulos()
    if sol:
        arts = [a for a in arts if a["sol"] == sol] + [a for a in arts if a["sol"] != sol]
    arts = arts[:n]
    if not arts:
        return ""
    cards = "".join(tarjeta(c, a, i=i) for i, a in enumerate(arts))
    return f'''<section class="sec{" sec--nube" if nube else ""}" aria-labelledby="h-blog"><div class="wrap">
  {c.cabc("Blog", "Guías para llevar la IA a tu operación.", "", f'<a class="btn btn--borde" href="/recursos/">Ver todos los recursos</a>', id_="h-blog") if hasattr(c, "cabc") else ""}
  <div class="posts">{cards}</div>
</div></section>'''


def pagina_articulo(c, a, todos):
    cuerpo, toc, faq = md(a["cuerpo"])
    url = f"/blog/{a['slug']}/"
    t_ind = "".join(f'<li><a href="#{i}">{c.e(t)}</a></li>' for i, t in toc)
    sol = SOL[a["sol"]]
    interes = f"?interes={sol[4]}" if sol[4] else ""
    rel = [x for x in todos if x["slug"] != a["slug"] and x["sol"] == a["sol"]] + [x for x in todos if x["slug"] != a["slug"] and x["sol"] != a["sol"]]
    faq_html = ""
    if faq:
        dets = "".join(f'<details><summary><small>{i:02d}</small><span>{c.e(q)}</span><i aria-hidden="true"></i></summary><p>{c.e(r)}</p></details>' for i, (q, r) in enumerate(faq, 1))
        faq_html = f'<h2 id="preguntas-frecuentes">Preguntas frecuentes</h2><div class="faq-l art-faq">{dets}</div>'
        t_ind += '<li><a href="#preguntas-frecuentes">Preguntas frecuentes</a></li>'
    abs_url = c.DOMINIO + url
    comp = html.escape(f"{a['titulo']} {abs_url}")
    body = f'''
<section class="cabeza cabeza--art"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><a href="/recursos/">Recursos</a><span>/</span><span>{c.e(a["categoria"])}</span></nav>
  <div class="art-cab">
    <p class="art-meta rv"><span class="chip">{c.e(a["categoria"])}</span><span>{fecha_txt(a["fecha"])}</span><span>{a["min"]} min de lectura</span><span>Por el equipo de Optimizo</span></p>
    <h1 class="t1 art-h1 rv" style="--d:.05s"><span class="eti h1-eti">{c.e(a["busqueda"])}</span>{c.e(a["titulo"])}</h1>
    <p class="lead rv" style="--d:.1s">{c.e(a["descripcion"])}</p>
  </div>
  <div class="art-portada rv" style="--d:.12s"><img src="{a["portada"]}" alt="{c.e(a.get("portada_alt", ""))}" width="1024" height="576" fetchpriority="high"></div>
</div></section>
<section class="sec sec--sin art-sec"><div class="wrap art-g">
  <aside class="art-ind" aria-label="En este artículo"><span class="chico">En este artículo</span><ol>{t_ind}</ol>
    <div class="art-comp"><span class="chico">Compartir</span><a href="https://www.linkedin.com/sharing/share-offsite/?url={html.escape(abs_url)}" rel="noopener" target="_blank">LinkedIn</a><a href="https://wa.me/?text={comp}" rel="noopener" target="_blank">WhatsApp</a></div>
  </aside>
  <article class="art">
    <div class="art-res"><span class="chico">En resumen</span><p>{c.e(a["resumen"])}</p></div>
    {cuerpo}
    {faq_html}
    <a class="art-sol" href="{sol[3]}"><img src="{sol[1]}" alt="{sol[0]}" height="26"><div><b>Llévalo a tu empresa</b><p>{c.e(sol[2])}</p></div><span class="enlace">Conoce {sol[0]} {c.FLECHA}</span></a>
  </article>
</div></section>
<section class="sec sec--nube" aria-labelledby="h-sigue"><div class="wrap">
  {c.cab("Sigue leyendo", "Más guías del blog.", "", f'<a class="enlace" href="/recursos/" style="margin-top:4px">Ver todos {c.FLECHA}</a>', id_="h-sigue")}
  <div class="posts">{"".join(tarjeta(c, x, i=i) for i, x in enumerate(rel[:3]))}</div>
</div></section>
{c.cierre("¿Qué podríamos optimizar en tu empresa?", "No necesitas llegar con la solución definida. Cuéntanos qué necesitas mejorar y exploramos juntos cómo hacerlo posible.", interes=sol[4])}'''
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["titulo"], "description": a["descripcion"], "datePublished": a["fecha"], "dateModified": a.get("modificado", a["fecha"]),
           "inLanguage": "es-CL", "mainEntityOfPage": abs_url, "image": c.DOMINIO + a["portada"], "author": {"@type": "Organization", "name": "Optimizo", "url": c.DOMINIO},
           "publisher": {"@type": "Organization", "name": "Optimizo", "logo": {"@type": "ImageObject", "url": c.DOMINIO + "/img/marca/optimizo.svg"}}, "keywords": a.get("claves", a["busqueda"])},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Inicio", "item": c.DOMINIO + "/"},
              {"@type": "ListItem", "position": 2, "name": "Recursos", "item": c.DOMINIO + "/recursos/"},
              {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": abs_url}]}]
    if faq:
        ld.append(c.faq_ld(faq))
    return c.pagina(url, f'{a["titulo"]} · Optimizo', a["descripcion"], body, "recursos", ld=ld, og_img=a["portada"], og_tipo="article")


FICHAS = [  # descargables reales: fichas técnicas v2 de Optimizo
    ("Lumina", "Ficha técnica · PDF · 6 páginas", "Sistema de visión + IA: qué detecta, cómo avisa y cómo se implementa.", "/descargas/lumina-ficha-tecnica.pdf", "/img/recursos/lumina-ficha.jpg"),
    ("Medula", "Ficha técnica · PDF · 6 páginas", "El sistema nervioso de tu empresa: memoria, apps conectadas y seguridad.", "/descargas/medula-ficha-tecnica.pdf", "/img/recursos/medula-ficha.jpg"),
]


def pagina_indice(c, arts):
    """/recursos/ (22-nov, pedido de Max: el blog vive en «Recursos», como el Centro de Recursos de Neisstech 3.0)."""
    cats = []
    for a in arts:
        if a["categoria"] not in cats:
            cats.append(a["categoria"])
    chips = '<button class="chip activo" type="button" data-filtro="">Todos</button>' + "".join(f'<button class="chip" type="button" data-filtro="{c.e(k)}">{c.e(k)}</button>' for k in cats)
    dest, resto = arts[0], arts[1:]
    fichas = "".join(f'''<a class="ficha rv" style="--d:{i*.06:.2f}s" href="{u}" download><div class="ficha-img"><img src="{im}" alt="Portada de la ficha técnica de {n}" loading="lazy" width="636" height="900"></div><div class="ficha-t"><small>{k}</small><h3>{n}</h3><p>{d}</p><span class="enlace">Descargar gratis <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v9M4 8l4 4 4-4"/></svg></span></div></a>''' for i, (n, k, d, u, im) in enumerate(FICHAS))
    body = f'''
<section class="heroe heroe--rec" aria-labelledby="h1">
  <video class="heroe-media" autoplay muted loop playsinline preload="auto" poster="/video/lumina/ia-despacho.jpg" aria-hidden="true"><source src="/video/lumina/ia-despacho.mp4" type="video/mp4"></video>
  <div class="heroe-velo" aria-hidden="true"></div>
  <div class="wrap heroe-in">
    <nav class="migas migas--claro" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Recursos</span></nav>
    <h1 class="t1" id="h1"><span class="eti eti--claro h1-eti">Guías y recursos de inteligencia artificial para empresas</span>Conocimiento útil para llevar la IA a tu operación.</h1>
    <div class="heroe-pie"><p class="lead">Guías, fichas técnicas y casos para decidir con más claridad.</p><div class="btns"><a class="btn btn--blanco" href="#biblioteca">Explorar recursos{c.FLECHA}</a></div></div>
  </div>
</section>
<section class="sec" id="biblioteca" aria-labelledby="h-bib"><div class="wrap">
  {c.cabc("Biblioteca", "Encuentra la guía que necesitas.", "Agentes de IA, visión artificial, memoria para tu IA y estrategia, en simple.", id_="h-bib")}
  {tarjeta(c, dest, grande=True)}
  <div class="filtros rv" role="group" aria-label="Filtrar por tema">{chips}</div>
  <div class="posts" id="posts">{"".join(tarjeta(c, a, i=i) for i, a in enumerate(resto))}</div>
</div></section>
<section class="sec sec--nube" id="descargables" aria-labelledby="h-desc"><div class="wrap">
  {c.cabc("Descargables", "Fichas técnicas para decidir con más claridad.", "", id_="h-desc")}
  <div class="fichas">{fichas}</div>
</div></section>
{c.cierre("¿Qué podríamos optimizar en tu empresa?", "No necesitas llegar con la solución definida. Cuéntanos qué quieres mejorar.")}'''
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Recursos de Optimizo", "url": c.DOMINIO + "/recursos/", "inLanguage": "es-CL",
           "hasPart": [{"@type": "BlogPosting", "headline": a["titulo"], "url": f"{c.DOMINIO}/blog/{a['slug']}/", "datePublished": a["fecha"]} for a in arts]}]
    ruta = c.pagina("/recursos/", "Recursos de Optimizo · Guías de inteligencia artificial, agentes y automatización para empresas",
                    "Guías sobre agentes de IA, visión artificial, automatización y memoria para ChatGPT y Claude, y fichas técnicas de Lumina y Medula para descargar.", body, "recursos", claro=True, ld=ld)
    # /blog/ queda como atajo a /recursos/
    (c.WWW / "blog").mkdir(parents=True, exist_ok=True)
    (c.WWW / "blog/index.html").write_text('<!doctype html><html lang="es-CL"><head><meta charset="utf-8"><title>Recursos · Optimizo</title><link rel="canonical" href="https://optimizo.ai/recursos/"><meta http-equiv="refresh" content="0; url=/recursos/"><meta name="robots" content="noindex"></head><body><a href="/recursos/">Ir a Recursos</a></body></html>', encoding="utf-8")
    return ruta


def paginas(c):
    arts = articulos()
    rutas = [pagina_indice(c, arts)]
    rutas += [pagina_articulo(c, a, arts) for a in arts]
    return rutas
