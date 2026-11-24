#!/usr/bin/env python3
"""Optimizo · sitio completo (20-nov-2026).

Arma todas las páginas en sitio/www/ con la misma cabecera, menú, pie y SEO.
Uso:  python3 sitio/construir.py      (después: python3 sitio/servir.py → http://127.0.0.1:4430/)

Regla: todo texto sale de la narrativa aprobada de Optimizo (v6 publicada en optimizo.ai) o de los sitios
de cada solución (Kaizen, lumina.optimizo.ai, getmedula.ai). Nada inventado.
"""
import html, json, pathlib, shutil, sys

RAIZ = pathlib.Path(__file__).resolve().parent
WWW = RAIZ / "www"
REPO = RAIZ.parent
PROY = REPO.parent
DOMINIO = "https://optimizo.ai"
WA = "56957080410"  # WhatsApp de Optimizo (el mismo del sitio de Lumina)
V = "24nov1"        # versión de CSS/JS para que Firefox no muestre copias viejas

URL_LUMINA = "https://lumina.optimizo.ai/"
URL_MEDULA = "https://getmedula.ai/"

# ───────────────────────── recursos ─────────────────────────
ASSETS = {
    "fuentes/inter-opsz.woff2": REPO / "recursos/fuentes/inter-opsz.woff2",
    "img/marca/optimizo.svg": REPO / "recursos/optimizo-logo.svg",
    "img/marca/optimizo-claro.svg": REPO / "recursos/optimizo-logo-sobre-oscuro.svg",
    "img/marca/optimizo-iso.svg": REPO / "recursos/optimizo-isotipo.svg",
    "img/marca/kaizen.svg": PROY / "kaizen-web/img/marca/kaizen.svg",
    "img/marca/kaizen-blanco.svg": PROY / "kaizen-web/img/marca/kaizen-blanco.svg",
    "img/marca/kaizen-iso.svg": PROY / "kaizen-web/img/marca/kaizen-iso.svg",
    "img/marca/lumina.svg": PROY / "lumina-onepage/recursos/marcas/lumina-logo.svg",
    "img/marca/lumina-blanco.svg": PROY / "lumina-onepage/recursos/marcas/lumina-logo-blanco.svg",
    "img/marca/lumina-iso.svg": PROY / "lumina-onepage/recursos/marcas/lumina-isotipo.svg",
    "img/marca/medula.svg": REPO / "recursos/feria/medula-completo.svg",
    "img/marca/medula-iso.svg": PROY / "web-medula/recursos/marca/medula-simbolo.svg",
    "video/heroe.mp4": REPO / "recursos/video/fabrica/bucle.mp4",
    "video/heroe.jpg": REPO / "recursos/video/fabrica/bucle.jpg",
    "video/heroe-vertical.mp4": REPO / "recursos/video/fabrica/bucle-vertical.mp4",
    # Lumina real con detección IA (plataforma, cámara de la puerta de despacho; el video de la presentación de la feria)
    "video/lumina/ia-despacho.mp4": REPO / "recursos/video/lumina-ia/despacho.mp4",
    "video/lumina/ia-despacho.jpg": REPO / "recursos/video/lumina-ia/despacho.jpg",
    "descargas/lumina-ficha-tecnica.pdf": REPO / "recursos/fichas/Optimizo-Lumina-ficha-tecnica.pdf",
    "descargas/medula-ficha-tecnica.pdf": REPO / "recursos/fichas/Optimizo-Medula-ficha-tecnica.pdf",
    "img/recursos/lumina-ficha.jpg": REPO / "recursos/fichas/lumina-portada.jpg",
    "img/recursos/medula-ficha.jpg": REPO / "recursos/fichas/medula-portada.jpg",
}
for a in ["maria", "claudio", "emilia", "sofia", "steve"]:
    ASSETS[f"img/kaizen/{a}.png"] = PROY / f"kaizen-web/img/agentes/limpio_{a}.png"
for v in ["trafico", "epp", "zona", "casco", "despacho", "chaleco", "inventario"]:
    for ext in ("mp4", "jpg"):
        ASSETS[f"video/lumina/{v}.{ext}"] = PROY / f"lumina-onepage/recursos/video/{v}.{ext}"
for a in ["operaciones", "logistica", "ventas", "finanzas", "riesgos", "gerencia"]:
    for ext in ("mp4", "jpg"):
        ASSETS[f"video/areas/{a}.{ext}"] = REPO / f"recursos/video/areas/{a}.{ext}"
LOGOS = {  # nombre visible → archivo (marcas reales, sin dibujar a mano)
    "WhatsApp": "marcas/whatsapp.svg", "Gmail": "marcas/gmail.svg", "Google Sheets": "marcas/googlesheets.svg",
    "Google Calendar": "marcas/googlecalendar.svg", "Google Drive": "marcas/googledrive.svg", "Slack": "marcas/slack.svg",
    "Notion": "marcas/notion.svg", "HubSpot": "marcas/hubspot.svg", "Shopify": "marcas/shopify.svg",
    "Zoho": "marcas/zoho.svg", "Salesforce": "marcas/salesforce.svg", "SAP": "marcas/sap.svg", "Odoo": "marcas/odoo.svg",
    "ChatGPT": "marcas/openai.svg", "Claude": "marcas/claude.svg", "Meta": "marcas/meta.svg", "Mercado Pago": "marcas/mercadopago.svg",
    "Excel": "logos/microsoftexcel.svg", "Outlook": "logos/microsoftoutlook.svg", "Teams": "logos/microsoftteams.svg",
    "Mercado Libre": "logos/mercadolibre.svg", "Defontana": "logos/defontana.svg", "Bsale": "logos/bsale.png", "Softland": "logos/softland.png",
}
for n, f in LOGOS.items():
    ASSETS[f"img/logos/{pathlib.Path(f).name}"] = REPO / "recursos" / f
logo = lambda n: "/img/logos/" + pathlib.Path(LOGOS[n]).name

# Clientes: los mismos del sitio de nuestros socios (Max, 22-nov: «ponerlos como clientes con los que hemos trabajado»)
CLIENTES = [("Mercado Libre", "Logo_07", 671), ("Falabella", "Logo_04", 512), ("Nestlé", "Logo_10", 325), ("Maersk", "Logo_13", 754),
            ("Coca-Cola", "Logo_14", 534), ("Abastible", "Logo03", 780), ("Carozzi", "Logo_08", 863), ("Tresmontes Lucchetti", "Logo_09", 667),
            ("Agrosuper", "Logo_06", 295), ("Garcés Fruit", "Logo02", 384), ("CCU", "Logo_12", 478), ("Grupo Bimbo", "Logo_b", 399),
            ("Puma", "Logo_11", 370), ("Soprole", "logo_A", 944), ("Adidas", "Logo_05", 289)]
for _n, _f, _w in CLIENTES:
    ASSETS[f"img/clientes/g/{_f}.webp"] = PROY / f"neisstech-web/sitio/img/clientes/gris2/{_f}.webp"
    ASSETS[f"img/clientes/c/{_f}.webp"] = PROY / f"neisstech-web/sitio/img/clientes/color2/{_f}.webp"


FUTURO = REPO / "recursos/video/futuro"


def vfut(n, mp4, jpg):
    """Video futurista (renders con IA, 22-nov) si ya está en recursos/video/futuro/; si no, el actual."""
    src = FUTURO / f"{n}.mp4"
    if not src.exists():
        return (mp4, jpg)
    for ext in ("mp4", "jpg"):
        d = WWW / f"video/futuro/{n}.{ext}"; d.parent.mkdir(parents=True, exist_ok=True)
        o = FUTURO / f"{n}.{ext}"
        if o.exists() and (not d.exists() or d.stat().st_size != o.stat().st_size):
            shutil.copy2(o, d)
    return (f"/video/futuro/{n}.mp4", f"/video/futuro/{n}.jpg")


def copiar_assets():
    for dst, src in ASSETS.items():
        d = WWW / dst
        d.parent.mkdir(parents=True, exist_ok=True)
        if not d.exists() or d.stat().st_size != src.stat().st_size:
            shutil.copy2(src, d)


# ───────────────────────── piezas ─────────────────────────
e = html.escape
FLECHA = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
DIAG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 11.5l7-7M5.5 4.5h6v6"/></svg>'
DISC = "/contacto/"


def btn(txt, href=DISC, clase="btn--tinta", flecha=True):
    return f'<a class="btn {clase}" href="{href}">{txt}{FLECHA if flecha else ""}</a>'


SOLUCIONES = [
    # clave, nombre, logo, iso, frase corta (mega), url interna
    ("kaizen", "Kaizen", "/img/marca/kaizen.svg", "/img/marca/kaizen-iso.svg", "Agentes de IA para tu equipo comercial", "/soluciones/kaizen/"),
    ("lumina", "Lumina", "/img/marca/lumina.svg", "/img/marca/lumina-iso.svg", "Visión artificial: cámaras que entienden y avisan", "/soluciones/lumina/"),
    ("medula", "Medula", "/img/marca/medula.svg", "/img/marca/medula-iso.svg", "La memoria de tu IA, conectada a tus apps", "/soluciones/medula/"),
]
SERVICIOS = [
    ("inteligencia-artificial", "Inteligencia artificial aplicada"),
    ("software", "Desarrollo de software inteligente"),
    ("automatizacion", "Automatización de procesos"),
]
# Lo que hacemos es armar sistemas (Max, 22-nov). Medula es el único producto que se activa solo;
# el resto parte con ingeniería nuestra (Discovery → diseño → implementación → medición).
TIPO = {"kaizen": "Sistema", "lumina": "Sistema", "medula": "Producto", "agentes": "Sistema"}
AGENTES_IA = ("agentes", "Agentes de IA", "/img/marca/optimizo-iso.svg", "Flujos de agentes para cada área de tu empresa", "/soluciones/agentes-de-ia/")


def cabecera(actual):
    mp = lambda n, iso, f, u: f'<a class="mega-p" href="{u}"><span class="ico"><img src="{iso}" alt="" width="26" height="26"></span><span><b>{n}</b><span>{f}</span></span></a>'
    sis = [s for s in SOLUCIONES if s[0] != "medula"]
    med = [s for s in SOLUCIONES if s[0] == "medula"]
    prods = (f'<div class="mega-g"><span class="chico">Sistemas que diseñamos contigo</span>' + "".join(mp(n, iso, f, u) for k, n, lg, iso, f, u in sis)
             + mp(AGENTES_IA[1], AGENTES_IA[2], AGENTES_IA[3], AGENTES_IA[4]) + '</div>'
             + f'<div class="mega-g"><span class="chico">Producto · lo activas tú</span>' + "".join(mp(n, iso, f, u) for k, n, lg, iso, f, u in med)
             + f'<p class="mega-nota">Creas tu cuenta y lo configuras tú, en minutos. Si tu empresa necesita algo más complejo, sumamos ingeniería.</p><a class="mega-gratis" href="{URL_MEDULA}" rel="noopener">Empieza gratis en getmedula.ai {DIAG}</a></div>')
    servs = "".join(f'<a href="/servicios/#{k}">{n}</a>' for k, n in SERVICIOS)
    cur = lambda p: ' aria-current="page"' if actual == p else ""
    mprods = "".join(f'<a href="{u}"><img src="{iso}" alt="" width="22" height="22">{n}</a>' for k, n, lg, iso, f, u in SOLUCIONES) + f'<a href="{AGENTES_IA[4]}"><img src="{AGENTES_IA[2]}" alt="" width="22" height="22">Agentes de IA</a>'
    return f'''<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="hdr" id="hdr">
  <div class="wrap hdr-in">
    <a class="hdr-logo" href="/" aria-label="Optimizo, inicio"><img class="l-oscuro" src="/img/marca/optimizo.svg" alt="Optimizo" width="96" height="30"><img class="l-claro" src="/img/marca/optimizo-claro.svg" alt="" width="97" height="30"></a>
    <nav class="hdr-nav" aria-label="Principal">
      <div class="hdr-dd"><a href="/soluciones/" aria-haspopup="true"{cur("soluciones")}>Soluciones<svg class="dd-ar" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></a>
        <div class="mega"><div class="mega-in">{prods}
          <div class="mega-otros"><span class="chico">A la medida</span>{servs}<a class="enlace" href="/soluciones/">Ver todas las soluciones {FLECHA}</a></div></div></div>
      </div>
      <a href="/servicios/"{cur("servicios")}>Servicios</a>
      <a href="/como-trabajamos/"{cur("como")}>Cómo trabajamos</a>
      <a href="/nosotros/"{cur("nosotros")}>Nosotros</a>
      <a href="/recursos/"{cur("recursos")}>Recursos</a>
      <a href="/contacto/"{cur("contacto")}>Contacto</a>
    </nav>
    <a class="btn btn--tinta btn--chico hdr-cta" href="{DISC}">Agenda tu Discovery</a>
    <button class="hdr-burger" id="menu-abrir" type="button" aria-label="Abrir menú" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
  </div>
</header>
<div class="menu" id="menu" hidden>
  <div class="menu-top"><img src="/img/marca/optimizo.svg" alt="Optimizo" width="90" height="28"><button class="menu-x" id="menu-cerrar" type="button" aria-label="Cerrar menú"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
  <nav aria-label="Menú"><a href="/soluciones/">Soluciones</a><div class="menu-sol">{mprods}</div><a href="/servicios/">Servicios</a><a href="/como-trabajamos/">Cómo trabajamos</a><a href="/nosotros/">Nosotros</a><a href="/recursos/">Recursos</a><a href="/contacto/">Contacto</a></nav>
  <a class="btn btn--tinta" href="{DISC}">Agenda tu Discovery</a>
</div>'''


def pie():
    sols = "".join(f'<li><a href="{u}">{n}</a></li>' for k, n, lg, iso, f, u in SOLUCIONES) + f'<li><a href="{AGENTES_IA[4]}">Agentes de IA</a></li>'
    servs = "".join(f'<li><a href="/servicios/#{k}">{n}</a></li>' for k, n in SERVICIOS)
    return f'''<footer class="pie">
  <div class="wrap">
    <div class="pie-top">
      <div class="pie-marca"><img src="/img/marca/optimizo-claro.svg" alt="Optimizo" width="103" height="32"><p>Diseñamos superpoderes para tu empresa.</p><a class="btn btn--blanco btn--chico" href="{DISC}">Agenda tu Discovery{FLECHA}</a></div>
      <div><h4>Soluciones</h4><ul>{sols}<li><a href="/soluciones/">Todas las soluciones</a></li></ul></div>
      <div><h4>Servicios</h4><ul>{servs}</ul></div>
      <div><h4>Optimizo</h4><ul><li><a href="/nosotros/">Nosotros</a></li><li><a href="/como-trabajamos/">Cómo trabajamos</a></li><li><a href="/recursos/">Recursos</a></li><li><a href="/como-trabajamos/#preguntas">Preguntas</a></li></ul></div>
      <div><h4>Contacto</h4><ul><li><a href="/contacto/">Agenda tu Discovery</a></li><li><a href="https://wa.me/{WA}" rel="noopener">WhatsApp +56 9 5708 0410</a></li><li><a href="{URL_LUMINA}" rel="noopener">lumina.optimizo.ai</a></li><li><a href="{URL_MEDULA}" rel="noopener">getmedula.ai</a></li></ul></div>
    </div>
    <div class="pie-bajo"><span>© <span id="anio">2026</span> Optimizo. Hecho en Santiago de Chile.</span><span>Inteligencia artificial, software y automatización para empresas.</span></div>
  </div>
</footer>'''


def pagina(ruta, titulo, desc, cuerpo, actual="", claro=False, ld=None, og_img="/video/heroe.jpg", og_tipo="website"):
    url = DOMINIO + ruta
    lds = [{"@context": "https://schema.org", "@type": "Organization", "name": "Optimizo", "url": DOMINIO, "logo": DOMINIO + "/img/marca/optimizo.svg",
            "description": "Inteligencia artificial, software y automatización que optimizan los procesos de las empresas.", "areaServed": "CL",
            "contactPoint": {"@type": "ContactPoint", "telephone": "+56957080410", "contactType": "sales", "availableLanguage": "es"}}]
    lds += ld or []
    ldh = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    doc = f'''<!doctype html>
<html lang="es-CL">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_tipo}"><meta property="og:site_name" content="Optimizo"><meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMINIO}{og_img}"><meta name="twitter:card" content="summary_large_image"><meta property="og:locale" content="es_CL">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="/img/marca/optimizo-iso.svg" type="image/svg+xml">
<link rel="preload" href="/fuentes/inter-opsz.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/o.css?v={V}">
{ldh}
</head>
<body{' class="hdr-claro"' if claro else ''}>
{cabecera(actual)}
<main id="contenido">
{cuerpo}
</main>
{pie()}
<script src="/js/o.js?v={V}" defer></script>
</body>
</html>
'''
    dst = WWW / ruta.strip("/") / "index.html" if ruta != "/" else WWW / "index.html"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(doc, encoding="utf-8")
    return ruta


def cab(eti, titulo, lead="", extra="", centro=True, id_=""):
    if centro:  # 22-nov: todas las cabezas de sección centradas y con una sola línea, como Neisstech 3.0
        return cabc(eti, titulo, lead, extra, id_)
    clase = "cab" if lead or extra else "cab cab--solo"
    der = f'<div class="rv" style="--d:.1s">{f"<p class=lead>{lead}</p>" if lead else ""}{extra}</div>' if (lead or extra) else ""
    return f'<header class="{clase}"><span class="eti rv">{eti}</span><h2 class="t2 rv" style="--d:.05s"{f" id={id_}" if id_ else ""}>{titulo}</h2>{der}</header>'


def faq(eti, titulo, items, lead="", extra=""):
    dets = "".join(f'<details><summary><small>{i:02d}</small><span>{e(q)}</span><i aria-hidden="true"></i></summary><p>{e(r)}</p></details>' for i, (q, r) in enumerate(items, 1))
    return f'''<section class="sec" id="preguntas" aria-labelledby="h-faq"><div class="wrap faq">
  <div class="faq-cab"><span class="eti rv">{eti}</span><h2 class="t2 rv" style="--d:.05s;margin-top:18px" id="h-faq">{titulo}</h2>{f"<p class='lead rv' style='--d:.1s'>{lead}</p>" if lead else ""}{extra}</div>
  <div class="faq-l rv" style="--d:.1s">{dets}</div>
</div></section>'''


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in items]}


def cierre(titulo, lead, chico="", interes="", media="defecto", extra=""):
    """Cierre en panel con video (22-nov, como el «Conversemos» de Neisstech 3.0)."""
    if media == "defecto":
        media = vfut("06-amanecer-drones", "/video/heroe.mp4", "/video/heroe.jpg")
    href = DISC + (f"?interes={interes}" if interes else "")
    return f'''<section class="sec cierre2" aria-labelledby="h-cierre"><div class="wrap">
  <div class="cierre2-in{"" if media else " cierre2-in--medula"}">
    {f'<div class="cierre2-media" aria-hidden="true">{video(media[0], media[1])}</div>' if media else ""}
    <div class="cierre2-txt"><span class="eti eti--claro rv">Conversemos</span><h2 class="t2 rv" style="--d:.05s" id="h-cierre">{titulo}</h2><p class="lead rv" style="--d:.1s">{lead}</p><div class="btns rv" style="--d:.15s">{extra}{btn("Agenda tu Discovery", href, "btn--blanco" if not extra else "btn--borde-claro")}</div>{f'<p class="chico rv" style="--d:.2s;color:rgba(255,255,255,.6)">{chico}</p>' if chico else ""}</div>
  </div>
</div></section>'''


def vs(filas, sin, con, color=""):
    a = "".join(f'<div class="vs-f"><small>{k}</small><span>{s}</span></div>' for k, s, c in filas)
    b = "".join(f'<div class="vs-f"><small>{k}</small><span>{c}</span></div>' for k, s, c in filas)
    st = f' style="--c:{color}"' if color else ""
    return f'<div class="vs rv"{st}><div class="vs-col"><div class="vs-h">{sin}</div>{a}</div><div class="vs-col vs-col--con"><div class="vs-h">{con}</div>{b}</div></div>'


def video(src, poster, clase="", alt=""):
    return f'<video{f" class={clase}" if clase else ""} data-auto muted loop playsinline preload="none" poster="{poster}"{" aria-hidden=true" if not alt else f" aria-label=\"{e(alt)}\""}><source src="{src}" type="video/mp4"></video>'


# ───────────────────────── contenido compartido ─────────────────────────
CAPACIDADES = [
    ("inteligencia-artificial", "Inteligencia artificial aplicada", "Analizamos información, reconocemos patrones y desarrollamos herramientas que asisten a las personas en sus actividades diarias.", "La IA deja de ser una herramienta aislada y comienza a formar parte del trabajo diario."),
    ("software", "Desarrollo de software inteligente", "Aplicaciones, plataformas y herramientas digitales adaptadas a las necesidades de cada organización.", "Software diseñado alrededor de tus procesos, no procesos obligados a adaptarse al software."),
    ("automatizacion", "Automatización de procesos", "Conectamos aplicaciones, coordinamos información y desarrollamos agentes que apoyan o ejecutan actividades según las reglas de cada empresa.", "Automatizamos lo repetitivo para potenciar lo importante."),
]
DOLORES = [
    ("Información fragmentada", "Los datos existen, pero están dispersos entre aplicaciones, documentos, planillas y personas."),
    ("Tiempo dedicado a tareas repetitivas", "Profesionales capacitados destinan parte importante de su jornada a buscar información, actualizar registros y ejecutar tareas que podrían automatizarse."),
    ("Falta de visibilidad y control", "Lo que sucede en la operación no siempre se transforma en información útil para anticipar problemas y tomar decisiones."),
    ("Procesos desconectados", "Las personas y los sistemas trabajan, pero muchas veces lo hacen de manera aislada, duplicando esfuerzos y dificultando la coordinación."),
    ("Gestión reactiva", "Los problemas suelen detectarse cuando ya ocurrieron, en lugar de contar con herramientas que permitan identificar condiciones de riesgo y actuar oportunamente."),
]
AREAS = [  # área, video, texto, soluciones
    ("Operaciones", "operaciones", "Procesos que se coordinan solos y alertas cuando algo se desvía.", ["medula", "auto"]),
    ("Logística", "logistica", "Tráfico de montacargas, zonas de riesgo, conteos y tiempos de espera.", ["lumina"]),
    ("Ventas", "ventas", "Cotizaciones, seguimiento de clientes y CRM al día sin trabajo manual.", ["kaizen", "medula"]),
    ("Administración y finanzas", "finanzas", "Facturas, conciliaciones y reportes que se arman solos.", ["auto", "medula"]),
    ("Prevención de riesgos", "riesgos", "EPP, zonas restringidas y registro de eventos con evidencia.", ["lumina"]),
    ("Gerencia", "gerencia", "La información de toda la empresa, lista para decidir.", ["medula", "lumina"]),
]
PODERES = [  # colores aprobados por Max (29-oct)
    ("Eficiencia", "#3FA99D", "Aprovecha mejor cada recurso.", "Simplificamos tareas, automatizamos procesos y reducimos actividades que consumen tiempo sin generar valor. Buscamos que las personas y los equipos puedan concentrarse en lo que realmente importa.", ""),
    ("Seguridad", "#E08A1E", "Anticipa riesgos y protege tu operación.", "Desarrollamos herramientas inteligentes para identificar condiciones de riesgo, generar alertas oportunas y fortalecer la prevención, complementando los controles y protocolos de seguridad existentes.", "Con Lumina"),
    ("Inteligencia", "#34529D", "Convierte información en decisiones ágiles.", "Conectamos información, identificamos patrones y desarrollamos herramientas que permiten comprender mejor lo que ocurre, anticipar situaciones y tomar decisiones con mayor respaldo.", "Con Medula"),
    ("Calidad", "#6E56CF", "Mejora la precisión y consistencia.", "Incorporamos herramientas que ayudan a estandarizar procesos, detectar desviaciones, fortalecer la trazabilidad y reducir errores que afectan la calidad del trabajo.", "Con Lumina"),
    ("Rentabilidad", "#1F9D5A", "Haz que tus recursos generen más valor.", "Identificamos oportunidades para reducir costos, disminuir desperdicios, recuperar tiempo y mejorar el aprovechamiento de los recursos disponibles.", ""),
    ("Continuidad", "#F2557A", "Mantén tus procesos bajo control.", "Desarrollamos capacidades de monitoreo, alertas y análisis que ayudan a identificar desviaciones oportunamente y reducir el impacto de interrupciones evitables.", ""),
]
PASOS = [
    ("Descubrir", "Descubrimos oportunidades", "Escuchamos a las personas, conocemos sus procesos y analizamos cómo funciona la operación."),
    ("Priorizar", "Evaluamos y priorizamos", "Consideramos beneficios, costos, complejidad y recursos. Incluimos mejoras rápidas cuando son viables."),
    ("Implementar", "Diseñamos e implementamos", "Por etapas que permiten validar avances, incorporar aprendizajes e integrar lo que ya usas."),
    ("Medir", "Medimos y evolucionamos", "Comparamos la condición anterior con los resultados y acompañamos la evolución."),
]
FAQ_OPT = [
    ("¿Qué hace Optimizo?", "Armamos sistemas. Unimos inteligencia artificial, software y automatización en sistemas que trabajan dentro de tu operación: flujos de agentes como Kaizen, visión artificial como Lumina, software a la medida y Medula, la memoria de tu IA."),
    ("¿Necesito un proyecto con ustedes para usar Medula?", "No. Medula es nuestro producto: creas tu cuenta en getmedula.ai, conectas tu ChatGPT o Claude y tus aplicaciones, y empiezas gratis. Si tu empresa necesita algo más complejo, sumamos ingeniería y lo instalamos contigo."),
    ("¿Tengo que llegar con la solución definida?", "No. No necesitas llegar con la solución definida. Cuéntanos qué necesitas mejorar y te ayudamos a explorar cómo hacerlo posible, desde una mejora puntual hasta un proyecto de transformación de mayor alcance."),
    ("¿Tengo que cambiar los sistemas que ya uso?", "No. Nuestro punto de partida es tu operación, no un software determinado: conectamos e integramos lo que ya usas y diseñamos el software alrededor de tus procesos."),
    ("¿Qué es Kaizen?", "Un equipo de agentes de IA para tu área comercial: atienden leads por WhatsApp, llamada y correo, agendan reuniones, siguen cotizaciones y reactivan clientes, con tu equipo aprobando lo importante."),
    ("¿Qué es Lumina?", "Visión artificial con IA. Convierte cámaras en decisiones: detecta riesgos y oportunidades en tu operación, avisa en el momento y deja la evidencia lista."),
    ("¿Qué es Medula?", "La memoria de tu IA. Le da a tu ChatGPT o Claude una memoria que guarda lo que le pides y acceso a tus aplicaciones, para ti o para todo tu equipo."),
    ("¿Cómo empieza un proyecto con Optimizo?", "Con un Discovery: escuchamos a las personas, conocemos sus procesos y analizamos cómo funciona la operación. Después evaluamos, priorizamos e implementamos por etapas, y medimos los resultados."),
    ("¿Prometen un porcentaje de mejora?", "No prometemos un porcentaje universal de mejora. Establecemos qué queremos mejorar, cómo lo vamos a medir y qué valor genera la solución."),
]


def sec_capacidades(enlaces=True):
    caps = "".join(f'''<article class="cap rv" style="--d:{i*.08:.2f}s" id="{k}"><span class="cap-n">0{i+1}</span><h3 class="t4">{t}</h3><p class="p">{d}</p><p class="remate">{r}</p>{f'<a class="enlace" href="/servicios/#{k}">Ver servicio {FLECHA}</a>' if enlaces else ''}</article>''' for i, (k, t, d, r) in enumerate(CAPACIDADES))
    return f'<div class="caps">{caps}</div>'


def sec_desafio():
    dol = "".join(f'<article class="dolor rv" style="--d:{i*.06:.2f}s"><span class="dolor-n">0{i+1}</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(DOLORES))
    return f'''<section class="sec sec--nube" aria-labelledby="h-des"><div class="wrap">
  {cab("El desafío", 'La tecnología avanza. <span class="gris">¿Tus procesos avanzan con ella?</span>', "Hoy las empresas cuentan con más herramientas tecnológicas que nunca. Sin embargo, muchas siguen enfrentando problemas que llevan años intentando resolver.", id_="h-des")}
  <div class="dolores">{dol}</div>
  <p class="remate-g rv">El problema no siempre es la falta de tecnología. <span>Muchas veces es que la tecnología disponible todavía no está trabajando a favor de la empresa.</span></p>
</div></section>'''


def tarjetas_soluciones():
    k = f'''<a class="sol sol--kaizen rv" href="/soluciones/kaizen/" aria-label="Kaizen: agentes de IA para tu equipo comercial">
  <div class="sol-top"><img class="sol-marca" src="/img/marca/kaizen.svg" alt="Kaizen" width="110" height="26"><span class="sol-der"><span class="sol-tipo">Sistema con ingeniería</span><span class="sol-ir">{DIAG}</span></span></div>
  <div class="equipo-k" aria-hidden="true">{"".join(f'<img src="/img/kaizen/{a}.png" alt="" loading="lazy">' for a in ["sofia", "claudio", "maria", "emilia", "steve"])}</div>
  <div class="sol-txt"><span class="eti eti--sin">Agentes de IA · Ventas</span><h3>Superpoderes para tu equipo comercial.</h3><p>Ninguna oportunidad se queda sin seguimiento: agentes que atienden, agendan, siguen y reactivan por WhatsApp, llamada y correo.</p></div>
</a>'''
    l = f'''<a class="sol rv" style="--d:.08s" href="/soluciones/lumina/" aria-label="Lumina: visión artificial con IA">
  <div class="sol-media">{video("/video/lumina/ia-despacho.mp4", "/video/lumina/ia-despacho.jpg")}</div>
  <div class="sol-top"><img class="sol-marca sol-marca--lumina" src="/img/marca/lumina-blanco.svg" alt="Lumina" width="68" height="26"><span class="sol-der"><span class="sol-tipo">Sistema con ingeniería</span><span class="sol-ir">{DIAG}</span></span></div>
  <div class="sol-txt"><span class="eti eti--sin">Visión artificial con IA</span><h3>Convertimos cámaras en decisiones.</h3><p>Detecta riesgos, avisa a tiempo y activa respuestas en tu operación.</p></div>
</a>'''
    m = f'''<a class="sol sol--medula rv" style="--d:.16s" href="/soluciones/medula/" aria-label="Medula: la memoria de tu IA">
  <div class="sol-top"><img class="sol-marca" src="/img/marca/medula.svg" alt="Medula" width="92" height="26"><span class="sol-der"><span class="sol-tipo">Producto · empieza gratis</span><span class="sol-ir">{DIAG}</span></span></div>
  <div class="chat-m" aria-hidden="true"><div class="b yo">¿Qué quedé de hacer esta semana?</div><div class="b ia"><small>Claude · con Medula</small>Tres cosas: responder <b>2 correos</b>, entregar <b>el informe</b> el viernes y renovar <b>el dominio</b>.</div><div class="b pide"><small>Medula quiere</small>Agendar el informe en tu calendario<div><i>Aprobar</i><i>Ahora no</i></div></div></div>
  <div class="sol-txt"><span class="eti eti--sin">Memoria para tu IA</span><h3>Tu IA, con memoria y con tus apps.</h3><p>Le da a tu ChatGPT o Claude una memoria y acceso a tus aplicaciones, con los permisos que tú defines.</p></div>
</a>'''
    return f'<div class="sols">{k}{l}{m}</div>'


def chips_sol(claves):
    nom = {"kaizen": ("Kaizen", "/img/marca/kaizen-iso.svg", "/soluciones/kaizen/"), "lumina": ("Lumina", "/img/marca/lumina-iso.svg", "/soluciones/lumina/"),
           "medula": ("Medula", "/img/marca/medula-iso.svg", "/soluciones/medula/"), "auto": ("Automatización", "/img/marca/optimizo-iso.svg", "/servicios/#automatizacion")}
    return "".join(f'<a class="chip" href="{nom[c][2]}"><img src="{nom[c][1]}" alt="" width="14" height="14">{nom[c][0]}</a>' for c in claves)


def sec_areas(titulo='Un superpoder para <span class="gris">cada área de tu empresa.</span>'):
    filas = "".join(f'''<article class="area rv" style="--d:{i*.05:.2f}s"><div class="area-vid">{video(f"/video/areas/{v}.mp4", f"/video/areas/{v}.jpg")}</div><h3>{a}</h3><p>{t}</p><div class="area-sols">{chips_sol(s)}</div></article>''' for i, (a, v, t, s) in enumerate(AREAS))
    return f'''<section class="sec" id="areas" aria-labelledby="h-areas"><div class="wrap">
  {cab("Dónde se aplica", titulo, "Nuestro punto de partida no es un software, una herramienta o una tecnología determinada. Nuestro punto de partida es tu operación.", id_="h-areas")}
  <div class="areas">{filas}</div>
</div></section>'''


def sec_poderes_corto():
    cards = "".join(f'<article class="poder poder--corto rv" style="--c:{c};--d:{(i%3)*.07:.2f}s"><div class="poder-n"><span>0{i+1}</span><span class="poder-g"><i></i></span></div><h3>{n}</h3><p class="frase">{f}</p></article>' for i, (n, c, f, t, con) in enumerate(PODERES))
    return f'''<section class="sec sec--nube" id="superpoderes" aria-labelledby="h-pod"><div class="wrap">
  {cabc("Superpoderes", "La tecnología es la herramienta. El superpoder es lo que logras con ella.", "", id_="h-pod")}
  <div class="poderes">{cards}</div>
</div></section>'''


def sec_poderes():
    cards = "".join(f'''<article class="poder rv" style="--c:{c};--d:{(i%3)*.07:.2f}s"><div class="poder-n"><span>0{i+1} / 06</span><span class="poder-g"><i></i></span></div><h3>{n}</h3><p class="frase">{f}</p><p class="p">{t}</p>{f'<span class="con">{con}</span>' if con else ''}</article>''' for i, (n, c, f, t, con) in enumerate(PODERES))
    return f'''<section class="sec sec--nube" id="superpoderes" aria-labelledby="h-pod"><div class="wrap">
  {cab("Superpoderes", 'La tecnología es la herramienta. <span class="gris">El superpoder es lo que logras con ella.</span>', "No como una promesa de resultados imposibles, sino como las mejoras concretas que podemos desarrollar con inteligencia artificial y tecnología.", id_="h-pod")}
  <div class="poderes">{cards}</div>
  <p class="remate-g rv">No se trata de sumar tecnología. <span>Se trata de multiplicar lo que tu empresa es capaz de hacer.</span></p>
</div></section>'''


def sec_metodo(enlace=True):
    p = "".join(f'<article class="paso" style="--d:{i*.15:.2f}s"><span class="paso-n">0{i+1}</span><span class="chico">{k}</span><h3>{t}</h3><p>{d}</p></article>' for i, (k, t, d) in enumerate(PASOS))
    extra = (f'<div class="btns" style="margin-top:28px">{btn("Agenda tu Discovery")}<a class="btn btn--borde" href="/como-trabajamos/">Cómo trabajamos</a></div>' if enlace else f'<div class="btns" style="margin-top:28px">{btn("Agenda tu Discovery")}</div>')
    return f'''<section class="sec" id="metodo" aria-labelledby="h-met"><div class="wrap">
  {cab("Cómo trabajamos", 'Primero entendemos. Después diseñamos. <span class="gris">Finalmente, medimos.</span>', "No prometemos un porcentaje universal de mejora. Establecemos qué queremos mejorar, cómo lo vamos a medir y qué valor genera la solución.", extra, id_="h-met")}
  <div class="pasos">{p}</div>
</div></section>'''


# Herramientas que conectamos: franjas que corren con muchas marcas a color (Max, 22-nov: «nos vemos como una aplicación más grande»)
HERR = [  # nombre, archivo en recursos/, color de marca (solo para los íconos de un color)
    ("WhatsApp", "marcas/whatsapp.svg", "#25D366"), ("Gmail", "logos/gmail.svg", ""), ("Excel", "logos/microsoftexcel.svg", ""),
    ("Google Sheets", "logos/googlesheets.svg", ""), ("HubSpot", "marcas/hubspot.svg", "#FF7A59"), ("Salesforce", "marcas/salesforce.svg", "#00A1E0"),
    ("Zoho", "logos/zoho.svg", ""), ("SAP", "marcas/sap.svg", "#0FAAFF"), ("Odoo", "marcas/odoo.svg", "#714B67"), ("Defontana", "logos/defontana.svg", ""),
    ("Bsale", "logos/bsale.png", ""), ("Softland", "logos/softland.png", ""), ("Shopify", "logos/shopify.svg", ""), ("Mercado Libre", "logos/mercadolibre.svg", ""),
    ("Mercado Pago", "marcas/mercadopago.svg", "#00B1EA"), ("WooCommerce", "marcas/woocommerce.svg", "#96588A"), ("Stripe", "marcas/stripe.svg", "#635BFF"),
    ("QuickBooks", "marcas/quickbooks.svg", "#2CA01C"), ("Xero", "marcas/xero.svg", "#13B5EA"), ("Meta", "marcas/meta.svg", "#0467DF"), ("Instagram", "marcas/instagram.svg", "#E4405F"),
    ("Google Calendar", "logos/googlecalendar.svg", ""), ("Google Drive", "marcas/googledrive.svg", "#4285F4"), ("Google Meet", "marcas/googlemeet.svg", "#00897B"),
    ("Outlook", "logos/microsoftoutlook.svg", ""), ("Teams", "logos/microsoftteams.svg", ""), ("Zoom", "marcas/zoom.svg", "#0B5CFF"), ("Slack", "logos/slack.svg", ""),
    ("Telegram", "marcas/telegram.svg", "#26A5E4"), ("Notion", "logos/notion.svg", ""), ("Airtable", "marcas/airtable.svg", "#18BFFF"), ("Asana", "marcas/asana.svg", "#F06A6A"),
    ("Trello", "marcas/trello.svg", "#0052CC"), ("ClickUp", "marcas/clickup.svg", "#7B68EE"), ("Jira", "marcas/jira.svg", "#0052CC"), ("Dropbox", "marcas/dropbox.svg", "#0061FF"),
    ("Canva", "marcas/canva.svg", "#00C4CC"), ("WordPress", "marcas/wordpress.svg", "#21759B"), ("ChatGPT", "marcas/openai.svg", "#000000"), ("Claude", "logos/claude.svg", ""),
    ("Zapier", "marcas/zapier.svg", "#FF4F00"), ("Make", "marcas/make.svg", "#6D00CC"), ("n8n", "marcas/n8n.svg", "#EA4B71"),
]
_herr_listo = []


def herr_src(n, f, c):
    nombre = n.lower().replace(" ", "-") + pathlib.Path(f).suffix
    if not _herr_listo:
        (WWW / "img/herr").mkdir(parents=True, exist_ok=True)
        for n2, f2, c2 in HERR:
            dst = WWW / "img/herr" / (n2.lower().replace(" ", "-") + pathlib.Path(f2).suffix)
            src = REPO / "recursos" / f2
            if c2:
                dst.write_text(src.read_text(encoding="utf-8").replace("<svg ", f'<svg fill="{c2}" ', 1), encoding="utf-8")
            else:
                shutil.copy2(src, dst)
        _herr_listo.append(1)
    return "/img/herr/" + nombre


def herramientas(titulo="Conectamos y automatizamos las herramientas que tu empresa ya usa.", lead="WhatsApp, tu CRM, tu ERP, tus planillas, tu tienda y tu correo. Y más de 170 aplicaciones a través de Medula."):
    mitad = (len(HERR) + 1) // 2
    def fila(items, inv):
        una = lambda oc: "".join(f'<span class="hchip"><img src="{herr_src(n, f, c)}" alt="" width="22" height="22" loading="lazy">{n}</span>' for n, f, c in items)
        return f'<div class="marq{" marq--inv" if inv else ""}"><div class="marq-pista"><div class="marq-g">{una(False)}</div><div class="marq-g" aria-hidden="true">{una(True)}</div><div class="marq-g" aria-hidden="true">{una(True)}</div></div></div>'
    return f'''<section class="herr2" aria-labelledby="h-herr">
  <div class="wrap herr2-cab"><span class="eti rv">Integraciones</span><h2 class="t3 rv" style="--d:.05s" id="h-herr">{titulo}</h2><p class="rv" style="--d:.1s">{lead}</p></div>
  <div class="marqs marqs--herr rv" style="--d:.12s">{fila(HERR[:mitad], False)}{fila(HERR[mitad:], True)}</div>
</section>'''


def blog_teaser(sol=None, n=3, nube=False):
    import blog
    return blog.teaser(sys.modules[__name__], sol, n, nube)


def clientes(titulo='Empresas con las que <span class="gris">hemos trabajado.</span>', nube=False, cuantos=15, compacto=False):
    """Franjas de logos que corren por la pantalla (Max, 22-nov: «barras horizontales que corran», se ven más marcas)."""
    cl = CLIENTES[:cuantos]
    mitad = (len(cl) + 1) // 2
    def logo_c(n, f, w, oculto):
        alt = "" if oculto else n
        return f'<span class="cli"><img class="cli-g" src="/img/clientes/g/{f}.webp" alt="{alt}" width="{w}" height="212" loading="lazy" decoding="async"><img class="cli-c" src="/img/clientes/c/{f}.webp" alt="" aria-hidden="true" width="{w}" height="212" loading="lazy" decoding="async"></span>'
    def fila(items, inv):
        una = lambda oc: "".join(logo_c(n, f, w, oc) for n, f, w in items)
        return f'<div class="marq{" marq--inv" if inv else ""}"><div class="marq-pista"><div class="marq-g">{una(False)}</div><div class="marq-g" aria-hidden="true">{una(True)}</div><div class="marq-g" aria-hidden="true">{una(True)}</div></div></div>'
    franjas = f'<div class="marqs rv">{fila(cl[:mitad], False)}{fila(cl[mitad:], True)}</div>'
    if compacto:
        return f'''<section class="clientes clientes--compacto" aria-labelledby="h-cli">
  <h2 class="clientes-t rv" id="h-cli">Empresas con las que hemos trabajado</h2>
  {franjas}
</section>'''
    return f'''<section class="sec{" sec--nube" if nube else ""} clientes" id="clientes" aria-labelledby="h-cli"><div class="wrap">
  {cab("Clientes", titulo, "Industria, retail, logística y consumo masivo: operaciones exigentes donde cada proceso cuenta.", id_="h-cli")}
</div>{franjas}</section>'''


def sec_dos_caminos(con_tiles=True):
    """Lo que hacemos: armar sistemas. Medula es producto; lo demás parte con ingeniería (Max, 22-nov)."""
    etapas = [("Discovery", "Entendemos tu operación"), ("Diseño", "Diseñamos el sistema contigo"),
              ("Implementación", "Por etapas, con lo que ya usas"), ("Medición", "Medimos lo que mejora")]
    et = "".join(f'<li><span class="ar-n">0{i+1}</span><b>{t}</b><span>{d}</span></li>' for i, (t, d) in enumerate(etapas))
    tiles = ""
    if con_tiles:
        tiles = f'''<a class="ar-tile ar-tile--kaizen rv" href="/soluciones/kaizen/"><div class="ar-eq" aria-hidden="true">{"".join(f'<img src="/img/kaizen/{a}.png" alt="" loading="lazy">' for a in ["claudio", "maria", "emilia"])}</div><div class="ar-tt"><img src="/img/marca/kaizen.svg" alt="Kaizen" height="20"><p>Flujos de agentes para tu área comercial</p></div><span class="ar-ir">{DIAG}</span></a>
      <a class="ar-tile ar-tile--media rv" style="--d:.06s" href="/soluciones/lumina/"><div class="ar-media">{video("/video/lumina/ia-despacho.mp4", "/video/lumina/ia-despacho.jpg")}</div><div class="ar-tt"><img src="/img/marca/lumina-blanco.svg" alt="Lumina" height="24"><p>Visión artificial para tu operación</p></div><span class="ar-ir">{DIAG}</span></a>
      <a class="ar-tile ar-tile--media rv" style="--d:.12s" href="/soluciones/agentes-de-ia/"><div class="ar-media">{video("/video/areas/operaciones.mp4", "/video/areas/operaciones.jpg")}</div><div class="ar-tt"><b>Agentes de IA</b><p>Un flujo de agentes para cada área</p></div><span class="ar-ir">{DIAG}</span></a>'''
    else:
        tiles = "".join(f'<a class="ar-mini rv" href="{u}"><img src="{i}" alt="" width="22" height="22"><span><b>{n}</b><span>{d}</span></span>{FLECHA}</a>' for n, i, d, u in [
            ("Kaizen", "/img/marca/kaizen-iso.svg", "Flujos de agentes para tu área comercial", "/soluciones/kaizen/"),
            ("Lumina", "/img/marca/lumina-iso.svg", "Visión artificial para tu operación", "/soluciones/lumina/"),
            ("Agentes de IA", "/img/marca/optimizo-iso.svg", "Un flujo de agentes para cada área", "/soluciones/agentes-de-ia/")])
    pasos_m = "".join(f'<li><span>{i+1}</span>{t}</li>' for i, t in enumerate(["Crea tu cuenta", "Conecta tu ChatGPT o Claude", "Suma tus apps"]))
    return f'''<section class="sec" id="sistemas" aria-labelledby="h-sis"><div class="wrap">
  {cabc("Dos formas de empezar", "Diseñados contigo o listos para activar.", "", id_="h-sis")}
  <div class="arma">
    <div class="ar-sis">
      <article class="ar-intro rv">
        <div class="ar-cab"><span class="ar-tag"><i></i>Sistemas con ingeniería</span></div>
        <h3>Diseñamos e implementamos el sistema contigo.</h3>
        <ol class="ar-etapas">{et}</ol>
        <div class="ar-pie">{btn("Agenda tu Discovery")}<a class="enlace" href="/servicios/">Software y automatización a la medida {FLECHA}</a></div>
      </article>
      <div class="ar-tiles{" ar-tiles--lista" if not con_tiles else ""}">{tiles}</div>
    </div>
    <article class="ar-prod rv" style="--d:.1s">
      <div class="ar-cab"><span class="ar-tag ar-tag--m"><i></i>Producto · lo activas tú</span></div>
      <img class="ar-marca" src="/img/marca/medula.svg" alt="Medula" width="128" height="34">
      <h3>Tu IA, con memoria y con tus apps.</h3>
      <div class="chat-m ar-chat" aria-hidden="true"><div class="b yo">¿Qué quedé de hacer esta semana?</div><div class="b ia"><small>Claude · con Medula</small>Tres cosas: responder <b>2 correos</b>, entregar <b>el informe</b> el viernes y renovar <b>el dominio</b>.</div></div>
      <ol class="ar-pasos">{pasos_m}</ol>
      <p class="ar-precio"><b>Gratis</b>, sin tarjeta.</p>
      <div class="btns"><a class="btn btn--blanco" href="{URL_MEDULA}" rel="noopener">Empieza gratis{DIAG}</a><a class="btn btn--borde-claro" href="/soluciones/medula/">Conoce Medula</a></div>
      <p class="ar-nota"><b>¿Algo más complejo?</b> Con Business lo implementamos contigo.</p>
    </article>
  </div>
  <p class="ar-duda rv">¿No sabes qué camino te conviene? <a class="enlace" href="{DISC}">En el Discovery te lo recomendamos {FLECHA}</a></p>
</div></section>'''


# ───────────────────────── páginas ─────────────────────────
def cabc(eti, titulo, lead="", extra="", id_=""):
    """Cabeza centrada, como en Neisstech 3.0: etiqueta, título y una sola línea."""
    return f'<header class="cabc"><span class="eti rv">{eti}</span><h2 class="t2 rv" style="--d:.05s"{f" id={id_}" if id_ else ""}>{titulo}</h2>{f"<p class=\"lead rv\" style=\"--d:.1s\">{lead}</p>" if lead else ""}{f"<div class=\"rv\" style=\"--d:.15s\">{extra}</div>" if extra else ""}</header>'


def paneles():
    """Soluciones en paneles que se abren al pasar (patrón de Neisstech 3.0, con el lenguaje cuadrado de Optimizo)."""
    ps = [
        ("kaizen", "Sistema", "Kaizen", "Agentes de IA que atienden, agendan y siguen a cada cliente por WhatsApp, llamada y correo.", "/soluciones/kaizen/", video(*vfut("02-robot-atiende", "/video/areas/ventas.mp4", "/video/areas/ventas.jpg")), "/img/marca/kaizen-blanco.svg"),
        ("lumina", "Sistema", "Lumina", "Cámaras con IA que detectan riesgos en tu operación y avisan en el momento.", "/soluciones/lumina/", video("/video/lumina/ia-despacho.mp4", "/video/lumina/ia-despacho.jpg"), "/img/marca/lumina-blanco.svg"),
        ("medula", "Producto", "Medula", "Tu ChatGPT o Claude con memoria y con tus apps. Lo activas tú, gratis.", "/soluciones/medula/", '<div class="pn-medula" aria-hidden="true"><div class="chat-m"><div class="b yo">¿Qué quedé de hacer esta semana?</div><div class="b ia"><small>Claude · con Medula</small>Responder <b>2 correos</b>, entregar <b>el informe</b> el viernes y renovar <b>el dominio</b>.</div></div></div>', "/img/marca/medula.svg"),
        ("agentes", "Sistema", "Agentes de IA", "Un flujo de agentes para cada área: operaciones, logística, finanzas y más.", "/soluciones/agentes-de-ia/", video(*vfut("03-fabrica-autonoma", "/video/areas/operaciones.mp4", "/video/areas/operaciones.jpg")), ""),
    ]
    li = "".join(f'''<li class="pn pn--{k}{" abierto" if i == 0 else ""}"><a href="{u}"><div class="pn-media">{m}</div><span class="pn-n">0{i+1}</span><span class="pn-tipo">{"Producto · lo activas tú" if t == "Producto" else "Sistema a la medida"}</span><span class="pn-ir">{DIAG}</span><div class="pn-txt">{f'<img class="pn-logo" src="{lg}" alt="{n}" height="26">' if lg else f'<b class="pn-t">{n}</b>'}<p>{d}</p></div></a></li>''' for i, (k, t, n, d, u, m, lg) in enumerate(ps))
    return f'<ul class="pns rv" data-paneles>{li}</ul>'


PASOS2 = [("Descubrir", "Escuchamos a tu equipo y entendemos la operación."), ("Priorizar", "Elegimos lo que más valor genera primero."),
          ("Implementar", "Por etapas, conectado a lo que ya usas."), ("Medir", "Comparamos antes y después, con datos.")]


def pasos2():
    return '<ol class="pasos2" data-ruta>' + "".join(f'<li class="paso2 rv" style="--d:{i*.08:.2f}s"><span class="paso2-n">0{i+1}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(PASOS2)) + '</ol>'


# ───────────── v4 (24-nov): el mismo lenguaje visual que Max aprobó en redes ─────────────
# Campos de color de marca a sangre + objeto héroe de clay recortado + marcador detrás de palabras clave +
# rótulos mono + interfaz real. Base de trabajo: vault Trabajo → 40-aprendizajes/web/web-hub.md
def mk(t):
    """Marcador de Optimizo: el bloque de color que se pinta detrás de las palabras clave (firma del sitio)."""
    return f'<mark class="mk">{t}</mark>'


def h4_chip(clase, logo, rotulo, texto, estilo=""):
    return f'<div class="h4-chip h4-chip--{clase}" style="{estilo}"><img src="{logo}" alt="" width="22" height="22"><div><small>{rotulo}</small><p>{texto}</p></div></div>'


def h4_heroe():
    chips = (h4_chip("kaizen", "/img/herr/whatsapp.svg", "Kaizen · WhatsApp", "Te agendé el jueves a las 10:30 ✓", "--x:-6%;--y:16%;--r:-3deg;--k:.9")
             + h4_chip("lumina", "/img/marca/lumina-iso.svg", "Lumina · Cam 04", "Persona en zona de grúa. Aviso enviado.", "--x:62%;--y:58%;--r:2deg;--k:1.15")
             + h4_chip("medula", "/img/herr/claude.svg", "Claude · con Medula", "Te quedan 2 correos y el informe del viernes.", "--x:-2%;--y:76%;--r:-1deg;--k:.75"))
    return f'''
<section class="h4" aria-labelledby="h1">
  <div class="wrap h4-in">
    <div class="h4-txt">
      <span class="eti rv">Inteligencia artificial para empresas · Chile</span>
      <h1 class="h4-t rv" id="h1" style="--d:.05s">Diseñamos {mk("superpoderes")} para tu operación.</h1>
      <p class="lead rv" style="--d:.12s">Optimizo arma sistemas con inteligencia artificial para empresas: agentes que venden y atienden, cámaras que detectan riesgos y memoria para tu IA.</p>
      <div class="btns rv" style="--d:.18s">{btn("Agenda tu Discovery")}<a class="btn btn--borde" href="/soluciones/">Ver soluciones{FLECHA}</a></div>
    </div>
    <div class="h4-arte" aria-hidden="true" data-p>
      <span class="h4-gigante">IA</span>
      <img class="h4-mano" src="/img/v4/hero-mano.avif" alt="" width="714" height="865" fetchpriority="high">
      {chips}
    </div>
  </div>
</section>'''


def sec_dolor():
    return f'''
<section class="sec dolor" aria-labelledby="h-dolor"><div class="wrap dolor-in">
  <div class="dolor-txt">
    <span class="eti rv">El desafío</span>
    <h2 class="t2 rv" id="h-dolor" style="--d:.05s">Tu equipo pasa el día {mk("copiando datos")} de un sistema a otro.</h2>
    <p class="lead rv" style="--d:.1s">Planillas, WhatsApp, correos y el ERP no se hablan. Nosotros los conectamos y ponemos a la IA a hacer lo repetitivo.</p>
    <p class="dolor-mono rv" style="--d:.15s" aria-hidden="true">Copiar · pegar · repetir</p>
  </div>
  <div class="dolor-arte" aria-hidden="true" data-p><img src="/img/v4/teclas.avif" alt="" width="873" height="521" loading="lazy"></div>
</div></section>'''


CAPITULOS = [  # clave, rótulo, logo, titular, bajada, enlace, texto del enlace, arte
    ("kaizen", "Sistema a la medida", "/img/marca/kaizen-blanco.svg", f'Ningún cliente {mk("sin respuesta.")}',
     "Agentes de IA que atienden, agendan y siguen a cada cliente por WhatsApp, llamada y correo, conectados a tu CRM.",
     "/soluciones/kaizen/", "Conoce Kaizen",
     '<span class="cap-gigante">24/7</span><img class="cap-img cap-img--kaizen" src="/img/v4/kaizen-celular.avif" alt="" width="707" height="931" loading="lazy">'),
    ("lumina", "Sistema a la medida", "/img/marca/lumina-sobre-naranjo.svg", f'Tus cámaras lo graban todo. {mk("Pero nadie lo está mirando.")}',
     "Lumina detecta personas, vehículos y zonas de riesgo en tus cámaras y avisa en el momento.",
     "/soluciones/lumina/", "Conoce Lumina",
     f'<div class="cap-visor"><span class="cap-rec">● REC · CAM 04 · DESPACHO</span>{video("/video/lumina/ia-despacho.mp4", "/video/lumina/ia-despacho.jpg")}<i class="v1"></i><i class="v2"></i><i class="v3"></i><i class="v4"></i></div><img class="cap-img cap-img--lumina" src="/img/v4/lumina-camara.avif" alt="" width="900" height="855" loading="lazy">'),
    ("medula", "Producto · lo activas tú", "/img/marca/medula-blanco.svg", f'Tu IA, con {mk("la memoria de tu empresa.")}',
     "Medula conecta ChatGPT o Claude a tus correos, documentos y apps. Lo activas tú, gratis.",
     "/soluciones/medula/", "Conoce Medula",
     '<span class="cap-gigante">+170</span><img class="cap-img cap-img--medula" src="/img/v4/medula-mano.avif" alt="" width="889" height="881" loading="lazy">'),
    ("agentes", "Sistema a la medida", "", f'Un agente para {mk("cada área")} de tu empresa.',
     "Operaciones, logística, finanzas y personas: flujos de agentes conectados a los sistemas que ya usas.",
     "/soluciones/agentes-de-ia/", "Conoce Agentes de IA",
     '<div class="cap-pase"><img class="cap-img cap-img--agentes" src="/img/v4/agentes-manos.avif" alt="" width="1000" height="369" loading="lazy"><img class="cap-ficha" src="/img/herr/excel.svg" alt="" width="64" height="64"></div>'),
]


def capitulos():
    n = len(CAPITULOS)
    arts = "".join(f'''<article class="ch ch--{k}" aria-labelledby="h-cap-{k}"><div class="wrap cap-in">
    <div class="cap-txt">
      <p class="cap-rot"><span>0{i+1} / 0{n}</span><span>{rot}</span></p>
      {f'<img class="cap-logo" src="{lg}" alt="{k.capitalize()}" height="34">' if lg else '<p class="cap-logo-t">Agentes de IA</p>'}
      <h2 class="cap-t rv" id="h-cap-{k}">{t}</h2>
      <p class="cap-lead">{d}</p>
      <a class="btn btn--cap" href="{u}">{ut}{FLECHA}</a>
    </div>
    <div class="cap-arte" aria-hidden="true" data-p>{arte}</div>
  </div></article>''' for i, (k, rot, lg, t, d, u, ut, arte) in enumerate(CAPITULOS))
    return f'<section class="chs" id="soluciones" aria-label="Soluciones">{arts}</section>'


def cierre4(titulo, lead, interes=""):
    """Cierre v4: campo menta a sangre y la mano que presiona el botón (el «sí» del Discovery)."""
    href = DISC + (f"?interes={interes}" if interes else "")
    return f'''<section class="c4" aria-labelledby="h-cierre">
  <div class="wrap c4-in"><div class="c4-txt">
    <span class="eti rv">Conversemos</span>
    <h2 class="c4-t rv" id="h-cierre" style="--d:.05s">{titulo}</h2>
    <p class="lead rv" style="--d:.1s">{lead}</p>
    <div class="btns rv" style="--d:.15s">{btn("Agenda tu Discovery", href)}</div>
  </div></div>
  <img class="c4-img" src="/img/v4/cierre-boton.avif" alt="" width="900" height="755" loading="lazy" aria-hidden="true" data-p>
</section>'''


def p_inicio():
    c = f'''
{h4_heroe()}
{clientes(compacto=True)}
{sec_dolor()}
{capitulos()}
{herramientas("Se conecta con lo que tu empresa ya usa.", "WhatsApp, tu CRM, tu ERP, tus planillas y más de 170 aplicaciones.")}
<section class="sec" id="metodo" aria-labelledby="h-met"><div class="wrap">
  {cabc("Cómo trabajamos", f"Primero entendemos. Después diseñamos. Finalmente, {mk('medimos.')}", "", id_="h-met")}
  {pasos2()}
</div></section>
{cierre4("¿Qué podríamos " + mk("optimizar") + " en tu empresa?", "No necesitas llegar con la solución definida. Cuéntanos qué quieres mejorar.")}'''
    return pagina("/", "Inteligencia artificial para empresas en Chile · Optimizo",
                  "Armamos sistemas con inteligencia artificial para empresas: agentes de IA (Kaizen), visión artificial (Lumina) y memoria para tu IA (Medula). Agenda tu Discovery.",
                  c, "inicio")


def p_soluciones():
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Soluciones</span></nav>
  <div class="cabeza-g">
    <h1 class="t1 rv"><span class="eti h1-eti">Soluciones de inteligencia artificial para empresas</span>Un sistema para cada desafío.</h1>
    <div class="rv" style="--d:.1s"><p class="lead">Los diseñamos contigo o los activas tú. Tú eliges por dónde empezar.</p></div>
  </div>
</div></section>
<section class="sec sec--sin" style="padding-top:0"><div class="wrap">{paneles()}</div></section>
{sec_dos_caminos(con_tiles=False)}
{clientes(nube=True)}
{cierre("¿Qué podríamos optimizar en tu empresa?", "Cuéntanos qué quieres mejorar y te ayudamos a elegir el camino.")}'''
    return pagina("/soluciones/", "Soluciones de inteligencia artificial para empresas · Optimizo",
                  "Kaizen (agentes de IA para ventas por WhatsApp), Lumina (visión artificial con IA), Medula (la memoria de tu IA) y flujos de agentes a la medida.",
                  c, "soluciones")


# ── Kaizen ──
AGENTES = [
    ("maria", "María", "SDR · Ejecutiva de desarrollo de ventas", "Atiende a cada lead nuevo por WhatsApp, llamada y correo, y le agenda la reunión.", ["Conversa, no manda menús", "Llama cuando conviene", "Agenda sola", "Sabe con quién habla"]),
    ("claudio", "Claudio", "Sales Coordinator · Coordinador comercial", "Acompaña al cliente desde que agenda hasta que entrega todo para cotizar.", ["Confirma y recuerda", "Registra la reunión", "Pide el visado", "Cierra pendientes"]),
    ("emilia", "Emilia", "Account Manager · Ejecutiva de cuentas", "Lleva cada cotización hasta el negocio ganado y sigue con el cliente en la postventa.", ["Seguimiento sin presión", "Resuelve dudas", "Acompaña la postventa", "Recibe la orden de compra"]),
    ("sofia", "Sofía", "BDR · Ejecutiva de desarrollo de negocios", "Retoma a los contactos que se enfriaron y a los clientes de antes, en el momento justo.", ["Retoma en el momento justo", "Detecta oportunidades", "Reconecta clientes de antes", "Deja todo registrado"]),
    ("steve", "Steve", "Sales Operations Manager · Jefe de operaciones comerciales", "Coordina a los agentes y le habla a tu equipo: agenda del día, visados y traspasos en un solo hilo.", ["Un solo interlocutor", "Agenda y visados", "Reparte el trabajo", "Cuida la calidad"]),
]
FAQ_KAIZEN = [
    ("¿Los agentes dicen que son una IA?", "Se presentan como asistentes del equipo y, si el cliente pregunta directo, responden con sinceridad que son una IA."),
    ("¿Necesito cambiar mis herramientas?", "No. Kaizen se conecta a tu WhatsApp, correo, calendario y CRM actuales."),
    ("¿Llaman por teléfono?", "Sí, dentro del horario que definas, y la conversación queda registrada en la ficha del cliente."),
    ("¿Puedo supervisar lo que hacen?", "Siempre. Ves cada conversación y las decisiones importantes pasan por la aprobación de tu equipo."),
    ("¿Qué pasa si un cliente quiere hablar con una persona?", "El agente se detiene, deja el contexto en la ficha y avisa a quien corresponda de tu equipo."),
    ("¿Cambian algo en mi CRM sin que lo apruebe una persona?", "No. Sin el visado de tu ejecutivo no cambian la fase del lead ni tocan tu CRM."),
    ("¿Negocian precios o condiciones?", "No. Eso lo ve tu ejecutivo; el agente lo deriva con todo el contexto."),
    ("¿Cómo empiezo?", "Agenda tu Discovery y lo vemos con un caso parecido al tuyo."),
]


def p_kaizen():
    import kaizen  # sitio/kaizen.py: el flujo completo de Kaizen y una página por agente (sesión de Kaizen)
    return kaizen.pagina_kaizen(sys.modules[__name__], FAQ_KAIZEN)


# ── Lumina ──
FAQ_LUMINA = [
    ("¿Qué puede detectar Lumina?", "Personas, vehículos, objetos y condiciones definidas para cada escena: uso de EPP, acercamientos entre personas y equipos móviles, ingresos a zonas restringidas y eventos observables como humo, amagos de incendio, caídas u obstáculos."),
    ("¿Funciona con las cámaras que ya tengo?", "La solución recibe video y señales desde terreno. Qué cámaras sirven, y si hace falta sumar alguna, se valida según cobertura, red y equipamiento disponible."),
    ("¿Dónde se procesa el video?", "Tú eliges. Con Edge AI, en tu operación, en un PC industrial o servidor con GPU conectado a la red local. Con Cloud AI, en la nube, sin infraestructura local de cómputo, con una conexión estable y segura."),
    ("¿De qué depende el costo?", "De la cantidad de cámaras, del procesamiento y de los modelos o entrenamientos que requiere cada punto. En Edge AI también considera la infraestructura local."),
    ("¿Cómo parte un proyecto?", "Con un Discovery: comprendemos tu problemática, priorizamos los puntos críticos y definimos qué observar. Desde ahí entrenamos la IA, integramos cámaras y periféricos, y acompañamos la operación con datos."),
]


def p_lumina():
    apps = [("epp", "Seguridad de personas", "Uso de EPP", "Casco, chaleco u otros elementos definidos para cada zona."),
            ("trafico", "Interacción crítica", "Persona–vehículo", "Acercamientos entre personas y equipos móviles."),
            ("zona", "Control de acceso", "Zonas restringidas", "Ingresos, permanencias o cruces de línea."),
            ("despacho", "Tráfico interno", "Equipos móviles", "Rutas, cruces y puntos ciegos de la operación."),
            ("inventario", "Condiciones críticas", "Eventos críticos", "Humo, amagos de incendio, caídas, obstáculos o condiciones ergonómicas.")]
    ap = "".join(f'<article class="vcard rv" style="--d:{i*.06:.2f}s;--c:var(--lumina-t)"><div class="vcard-m">{video(f"/video/lumina/{v}.mp4", f"/video/lumina/{v}.jpg")}<span class="rec">CAM 0{i+1}</span></div><small>{k}</small><h3>{t}</h3><p>{d}</p></article>' for i, (v, k, t, d) in enumerate(apps))
    desafio = [("Alguien trabaja sin casco", "Nadie lo ve hasta que pasa algo. Lumina lo detecta y avisa al instante."),
               ("Una grúa pasa junto a un peatón", "Se descubre días después, en la grabación. La baliza se enciende en el momento."),
               ("Entran a una zona restringida", "En el piso no suena nada. Queda registrado con video, hora y lugar.")]
    de = "".join(f'<article class="card rv" style="--d:{i*.06:.2f}s"><span class="card-n">0{i+1}</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(desafio))
    met = [("Comprender", "Identificamos la problemática, los puntos críticos y las condiciones que deben observarse dentro de la operación."),
           ("Entrenar", "Entrenamos la inteligencia artificial según las escenas, parámetros y comportamientos que se necesitan controlar."),
           ("Integrar", "Integramos cámaras, procesamiento, periféricos y alertas para construir un ecosistema conectado y validado en terreno."),
           ("Acompañar", "Entregamos datos en tiempo real, reportería y observaciones que retroalimentan al equipo e impulsan la mejora continua.")]
    ms = "".join(f'<article class="paso" style="--d:{i*.15:.2f}s"><span class="paso-n">0{i+1}</span><h3 style="margin-top:22px">{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(met))
    c = f'''
<section class="heroe heroe--rec" aria-labelledby="h1">
  <video class="heroe-media" autoplay muted loop playsinline preload="auto" poster="/video/lumina/ia-despacho.jpg" aria-hidden="true"><source src="/video/lumina/ia-despacho.mp4" type="video/mp4"></video>
  <div class="heroe-velo" aria-hidden="true"></div>
  <div class="wrap heroe-in">
    <div class="marca-sol"><img src="/img/marca/lumina-blanco.svg" alt="Lumina" width="90" height="34"><span class="de">de Optimizo</span></div>
    <h1 class="t1" id="h1"><span class="eti eti--claro h1-eti">Visión artificial con IA para la industria</span>Convertimos cámaras en decisiones.</h1>
    <div class="heroe-pie">
      <p class="lead">Nuestra IA detecta riesgos y oportunidades y entrega acciones concretas para mejorar procesos y apoyar a tu equipo.</p>
      <div class="btns">{btn("Agenda tu Discovery", DISC + "?interes=Lumina", "btn--blanco")}<a class="btn btn--borde-claro" href="#aplicaciones">Ver aplicaciones{FLECHA}</a></div>
    </div>
  </div>
</section>
<section class="sec" aria-labelledby="h-de"><div class="wrap">
  {cab("El desafío", 'Tus cámaras lo graban todo. <span class="gris">Pero nadie lo está mirando.</span>', "Lo que pasa en la planta queda grabado y se revisa cuando ya es tarde.", id_="h-de")}
  <div class="grid g3">{de}</div>
  <p class="remate-g rv">Hacemos visible <span>lo que hoy pasa inadvertido.</span></p>
</div></section>
<section class="sec" aria-labelledby="h-vs"><div class="wrap">
  {cab("Beneficios", 'Las mismas cámaras. <span class="gris">Ahora entienden y actúan.</span>', "Una cámara normal solo graba. Lumina entiende lo que ve, avisa en el momento y deja la evidencia lista.", id_="h-vs")}
  {vs([("Respuesta", "Te enteras cuando ya pasó.", "Aviso en el momento a quien está en terreno."), ("Evidencia", "Horas de video por revisar.", "Cada evento con su clip, hora y lugar."), ("Prevención", "Se decide por intuición.", "Datos para corregir antes del accidente."), ("Tu equipo", "Alguien mirando pantallas.", "Nadie mira pantallas: Lumina avisa.")], "Solo cámaras", "Con Lumina", "var(--lumina-t)")}
</div></section>
<section class="sec sec--nube" id="aplicaciones" aria-labelledby="h-ap"><div class="wrap">
  {cab("Aplicaciones", 'Una misma tecnología. <span class="gris">Diferentes desafíos en terreno.</span>', "Cada aplicación se define según el entorno, los riesgos y los objetivos de la operación.", id_="h-ap")}
  <div class="grid g5">{ap}</div>
</div></section>
<section class="sec" aria-labelledby="h-me"><div class="wrap">
  {cab("Metodología", 'De la problemática a un sistema <span class="gris">que aprende con la operación.</span>', "Cada aplicación se define según el entorno, los riesgos y los objetivos de tu operación.", id_="h-me")}
  <div class="pasos">{ms}</div>
</div></section>
<section class="sec" aria-labelledby="h-pr"><div class="wrap">
  {cab("Privacidad", 'Cámaras para cuidar. <span class="gris">No para vigilar.</span>', "En Chile, las cámaras en el trabajo se justifican por seguridad, no para controlar el rendimiento de las personas.", id_="h-pr")}
  {vs([("Propósito", "Controlar la productividad de las personas.", "Prevenir riesgos y proteger a las personas."), ("Foco", "La persona.", "El riesgo: los rostros se pixelan."), ("Datos", "Imágenes para otros fines.", "Datos protegidos según la ley.")], "Para vigilar: no", "Con Lumina: sí", "var(--lumina-t)")}
</div></section>
{faq("Preguntas", 'Lo que todos nos preguntan <span class="gris">sobre Lumina.</span>', FAQ_LUMINA)}
{cierre("Convertimos cámaras en decisiones.", "Revisemos tu proyecto y evaluemos la mejor solución para anticipar riesgos y evitar accidentes.", interes="Lumina", media=("/video/lumina/ia-despacho.mp4", "/video/lumina/ia-despacho.jpg"))}'''
    ld = [faq_ld(FAQ_LUMINA), {"@context": "https://schema.org", "@type": "Service", "name": "Lumina · Visión artificial con IA", "serviceType": "Cámaras con inteligencia artificial para seguridad industrial", "provider": {"@type": "Organization", "name": "Optimizo"}, "areaServed": "CL", "url": DOMINIO + "/soluciones/lumina/"}]
    return pagina("/soluciones/lumina/", "Visión artificial y cámaras con IA para la industria · Lumina de Optimizo",
                  "Lumina convierte cámaras en decisiones: detecta uso de EPP, cercanía persona–vehículo y zonas restringidas, avisa en el momento y deja la evidencia lista.",
                  c, "soluciones", claro=True, ld=ld)


# ── Medula ──
FAQ_MEDULA = [
    ("¿Qué es Medula?", "La memoria de tu IA. Le da a tu ChatGPT o Claude un cuaderno donde guarda lo que tú le pides y acceso a tus aplicaciones (correo, documentos, CRM, ERP) para que responda con tu información."),
    ("¿Es solo para empresas?", "No. Puedes usarla solo para ti, gratis, o con tu equipo. Las empresas tienen además su propio cerebro, separado del personal de cada persona."),
    ("¿Medula tiene su propia IA?", "No. Usas la IA que ya tienes: ChatGPT, Claude, Codex o tus propios agentes por API. Medula les entrega tu memoria y tus apps."),
    ("¿Qué ve la IA?", "Solo lo que pides en cada conversación, con los permisos de cada persona. Todo parte en solo lectura: escribir en tus sistemas lo habilitas tú y se confirma antes."),
    ("¿Tengo que cambiar los sistemas que ya uso?", "No. Medula se conecta con lo que ya usas, más de 170 aplicaciones, y para empresas se pueden sumar sistemas a medida."),
    ("¿Cuánto cuesta?", "Empiezas gratis, sin tarjeta. Pro cuesta $9.990 al mes y Team $8.990 por persona. Para empresas, Business se cotiza y lo instalamos contigo."),
]


def p_medula():
    como = [("Conecta", "Suma tus apps a Medula: Gmail, Drive, tu CRM, tu ERP y más de 170."), ("Recuerda", "Pídele a tu IA que guarde algo y queda en tu cuaderno de Medula, ordenado y con su grafo."),
            ("Pregunta", "Tu IA lee tus apps y tus notas para responder, y cita de dónde sale cada dato."), ("Decides tú", "Todo parte en solo lectura. Escribir en tus sistemas lo habilitas tú, y se confirma antes.")]
    cm = "".join(f'<article class="paso" style="--d:{i*.15:.2f}s"><span class="paso-n">0{i+1}</span><h3 style="margin-top:22px">{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(como))
    seg = [("Cifrado de punta a punta", "Lo que conectas viaja y se guarda cifrado."), ("Cada cerebro, separado", "Tu espacio personal y el de tu empresa nunca se mezclan, ni con los de nadie más."),
           ("Confirma antes de escribir", "Nada se envía ni se modifica en tus sistemas sin tu aprobación."), ("Todo queda registrado", "Cada acción de la IA queda en un registro que puedes revisar.")]
    sg = "".join(f'<article class="card rv" style="--d:{i*.06:.2f}s"><span class="card-n">0{i+1} / 04</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(seg))
    planes = [("Gratis", "Tu cerebro, sin tarjeta", "Crea tu cuenta, conecta tu ChatGPT o Claude y una app. Tu IA empieza a recordar lo que le pides.", "$0"),
              ("Pro", "Para independientes", "Todas tus apps conectadas, tu memoria al día y tu IA trabajando con tu correo, tus documentos y tus ventas.", "$9.990 al mes"),
              ("Team", "Para equipos de 3 a 5", "Una memoria compartida y las apps del equipo, con los permisos de cada persona. Se instala solo, en minutos.", "$8.990 por persona"),
              ("Business", "Para empresas", "Áreas, CRM y mucha documentación: te lo cotizamos y lo instalamos contigo, conectando también tus sistemas a medida.", "Se cotiza")]
    pl = "".join(f'<article class="plan"><small>0{i+1}</small><h3>{n}</h3><p class="para">{a}</p><p>{d}</p><p class="precio">{p}</p></article>' for i, (n, a, d, p) in enumerate(planes))
    apps = "".join(f'<span title="{n}"><img src="{logo(n)}" alt="{n}" width="22" height="22"></span>' for n in ["Gmail", "Google Drive", "Excel", "Zoho", "Bsale", "Notion", "Slack", "Shopify"])
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><a href="/soluciones/">Soluciones</a><span>/</span><span>Medula</span></nav>
  <div class="cabeza-g" style="align-items:center">
    <div>
      <div class="marca-sol rv"><img src="/img/marca/medula.svg" alt="Medula" width="120" height="34"><span class="de">de Optimizo</span></div>
      <h1 class="t1 rv" style="--d:.05s"><span class="eti h1-eti" style="color:var(--medula)">Memoria para ChatGPT y Claude conectada a tus apps</span>Tu IA, con memoria y con tus apps.</h1>
      <p class="lead rv" style="--d:.1s">Medula le da a tu ChatGPT o Claude una memoria que guarda lo que tú le pides y acceso a tus aplicaciones: Gmail, Drive, tu CRM, tu ERP y más de 170. Para ti o para todo tu equipo, y tú decides qué puede leer y qué puede escribir.</p>
      <div class="btns rv" style="--d:.15s;margin-top:32px"><a class="btn btn--medula" href="{URL_MEDULA}" rel="noopener">Empieza gratis{DIAG}</a>{btn("Medula para empresas", DISC + "?interes=Medula", "btn--borde")}</div>
    </div>
    <div class="m-escena rv" style="--d:.1s" aria-hidden="true"><div class="chat-m"><div class="b yo">¿Qué quedé de hacer esta semana?</div><div class="b ia"><small>Claude · con Medula</small>Tres cosas: responder <b>2 correos</b>, entregar <b>el informe</b> el viernes y renovar <b>el dominio</b>.</div><div class="b pide"><small>Medula quiere</small>Agendar el informe en tu calendario<div><i>Aprobar</i><i>Ahora no</i></div></div></div><div class="logos-m">{apps}</div></div>
  </div>
</div></section>
<section class="sec sec--nube" aria-labelledby="h-de"><div class="wrap">
  {cab("El desafío", '¿Dónde quedó lo que <span class="gris">le dijiste a tu IA?</span>', "Imagina que tu IA recordara lo que le pides y pudiera leer tus aplicaciones.", id_="h-de")}
  <div class="ventanas rv">{"".join(f'<div class="ventana"><img src="{logo(n)}" alt="" width="26" height="26"><b>{n}</b><span>{d}</span></div>' for n, d in [("WhatsApp", "Mensajes guardados"), ("Excel", "Presupuesto_FINAL (3).xlsx"), ("Gmail", "Recibidos"), ("Notion", "Ideas sueltas"), ("Google Calendar", "Hoy")])}</div>
  <p class="pregunta-m rv">¿Qué quedé de hacer esta semana?</p>
</div></section>
<section class="sec" aria-labelledby="h-vs"><div class="wrap">
  {cab("Con Medula", 'La misma IA. <span class="gris">Ahora te conoce.</span>', "Medula no reemplaza tu ChatGPT ni tu Claude: les da memoria y acceso a tus datos, con los permisos que tú defines.", id_="h-vs")}
  {vs([("Información", "Repartida en apps y planillas.", "Al alcance de tu IA, en un solo lugar."), ("IA", "Responde sin conocerte.", "ChatGPT y Claude con tu contexto."), ("Memoria", "Cada chat parte de cero.", "Guarda lo que le pides."), ("Equipo", "Cada uno con su propia información.", "Todos con la misma memoria.")], "Sin Medula", "Con Medula", "var(--medula)")}
</div></section>
<section class="sec" aria-labelledby="h-cm"><div class="wrap">
  {cab("Cómo funciona", 'Tu memoria y tus apps, <span class="gris">dentro de tu IA.</span>', "Úsalo desde Claude o ChatGPT, el que tu equipo ya tiene.", id_="h-cm")}
  <div class="pasos">{cm}</div>
</div></section>
<section class="sec" aria-labelledby="h-pi"><div class="wrap">
  <div class="caminos caminos--medula">
    <article class="camino camino--prod rv"><span class="camino-t">Producto · lo activas tú</span><h3>Lo configuras tú, en minutos.</h3><p>Medula no necesita un proyecto previo. Creas tu cuenta, conectas tu ChatGPT o Claude y tus aplicaciones, y tu IA empieza a recordar lo que le pides. Para ti, gratis, o para tu equipo.</p><div class="btns"><a class="btn btn--medula" href="{URL_MEDULA}" rel="noopener">Empieza gratis{DIAG}</a></div></article>
    <article class="camino rv" style="--d:.08s"><span class="camino-t">Con ingeniería de Optimizo</span><h3>Y cuando tu empresa necesita más, lo implementamos contigo.</h3><p>Áreas, CRM, mucha documentación o sistemas propios: con Business diseñamos la implementación, conectamos tus sistemas a medida y la instalamos junto a tu equipo.</p><div class="btns">{btn("Agenda tu Discovery", DISC + "?interes=Medula")}</div></article>
  </div>
</div></section>
<section class="sec sec--nube" aria-labelledby="h-sg"><div class="wrap">
  {cab("Seguridad", 'Conectada, <span class="gris">no expuesta.</span>', "Tu información es tuya. Medula solo la entrega a tu IA cuando la pides, con los permisos de cada persona.", id_="h-sg")}
  <div class="grid g4">{sg}</div>
</div></section>
<section class="sec" aria-labelledby="h-pl"><div class="wrap">
  {cab("Planes", 'Para ti. Para tu equipo. <span class="gris">Para toda tu empresa.</span>', "", f'<div class="btns" style="margin-top:4px"><a class="btn btn--borde" href="{URL_MEDULA}" rel="noopener">Ver planes en getmedula.ai{DIAG}</a></div>', id_="h-pl")}
  <div class="planes rv">{pl}</div>
</div></section>
{faq("Preguntas", 'Lo que todos nos preguntan <span class="gris">sobre Medula.</span>', FAQ_MEDULA)}
{cierre("¿Qué le vas a enseñar a tu IA?", "Crea tu cuenta gratis y conecta tu ChatGPT o Claude en minutos. ¿Es para tu empresa? Te lo instalamos.", interes="Medula", media=None, extra=f'<a class="btn btn--blanco" href="{URL_MEDULA}" rel="noopener">Empieza gratis{DIAG}</a>')}'''
    ld = [faq_ld(FAQ_MEDULA), {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Medula", "applicationCategory": "BusinessApplication", "operatingSystem": "macOS, Windows, Linux, Web", "url": URL_MEDULA, "publisher": {"@type": "Organization", "name": "Optimizo"}, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CLP"}}]
    return pagina("/soluciones/medula/", "Memoria para ChatGPT y Claude conectada a tus apps · Medula de Optimizo",
                  "Medula le da a tu ChatGPT o Claude una memoria que guarda lo que le pides y acceso a Gmail, Drive, tu CRM, tu ERP y más de 170 apps. Para ti o para tu equipo.",
                  c, "soluciones", ld=ld)


# ── Agentes de IA (flujos de agentes) ──
FAQ_AGENTES = [
    ("¿Qué es un flujo de agentes?", "Un equipo de agentes de inteligencia artificial donde cada uno se hace cargo de una función concreta y se pasan el trabajo entre ellos y con tu equipo, siguiendo las reglas de tu empresa."),
    ("¿En qué se diferencia de un chatbot?", "Un chatbot responde preguntas. Un agente ejecuta: escribe, llama, agenda, actualiza registros y avisa a la persona correcta, dentro de los permisos que definas."),
    ("¿Los agentes toman decisiones solos?", "Lo repetitivo lo ejecutan solos. Las decisiones importantes pasan por la aprobación de tu equipo, y cada acción queda registrada."),
    ("¿Tengo que cambiar mis herramientas?", "No. Los agentes se conectan a lo que ya usas: WhatsApp, correo, calendario, planillas, tu CRM o tu ERP."),
    ("¿Qué es Kaizen?", "Nuestro flujo de agentes para el área comercial: María, Claudio, Emilia, Sofía y Steve atienden, agendan, siguen cotizaciones y reactivan clientes."),
    ("¿Cómo empieza un proyecto de agentes?", "Con un Discovery: entendemos tu proceso, elegimos qué funciones asumen los agentes, los conectamos y los probamos con conversaciones simuladas antes de activarlos."),
]


def p_agentes():
    que = [("Cada agente, una función", "Como en un buen equipo, cada agente se hace cargo de una tarea concreta: atender, coordinar, hacer seguimiento, conciliar o reportar."),
           ("Conectados a lo que ya usas", "WhatsApp, correo, calendario, planillas, tu CRM y tu ERP. Los agentes trabajan donde ya está tu información."),
           ("Tu equipo decide lo importante", "Lo repetitivo se ejecuta solo; lo importante pasa por la aprobación de una persona. Cada acción queda registrada.")]
    q = "".join(f'<article class="card rv" style="--d:{i*.06:.2f}s"><span class="card-n">0{i+1}</span><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(que))
    areas = [("Ventas", "ventas", "Agentes que atienden cada lead, agendan reuniones, siguen cotizaciones y reactivan clientes.", "/soluciones/kaizen/", "Kaizen"),
             ("Operaciones", "operaciones", "Procesos que se coordinan solos y alertas cuando algo se desvía.", "", ""),
             ("Logística", "logistica", "Seguimiento de despachos, avisos a clientes y coordinación entre bodega y transporte.", "", ""),
             ("Administración y finanzas", "finanzas", "Facturas, conciliaciones y reportes que se arman solos.", "", ""),
             ("Prevención de riesgos", "riesgos", "Cada evento detectado por Lumina llega a la persona correcta, con su evidencia y su seguimiento.", "/soluciones/lumina/", "Lumina"),
             ("Gerencia", "gerencia", "La información de toda la empresa, lista para decidir, con Medula como memoria.", "/soluciones/medula/", "Medula")]
    ar = "".join(f'''<article class="area rv" style="--d:{i*.05:.2f}s"><div class="area-vid">{video(f"/video/areas/{v}.mp4", f"/video/areas/{v}.jpg")}</div><h3>{a}</h3><p>{t}</p><div class="area-sols">{f'<a class="chip" href="{u}">Con {n}</a>' if u else '<span class="chip">A la medida</span>'}</div></article>''' for i, (a, v, t, u, n) in enumerate(areas))
    pasos = [("Conversamos", "Entendemos tu proceso, tus reglas y tu forma de hablar con clientes y proveedores."), ("Diseñamos", "Definimos qué funciones asume cada agente y qué decisiones quedan en manos de tu equipo."),
             ("Conectamos y probamos", "Integramos tus herramientas y los agentes practican con casos simulados antes de trabajar en serio."), ("Activamos y medimos", "Empiezan a trabajar con tu equipo supervisando, y medimos lo que mejora.")]
    ps = "".join(f'<article class="paso" style="--d:{i*.15:.2f}s"><span class="paso-n">0{i+1}</span><h3 style="margin-top:22px">{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(pasos))
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><a href="/soluciones/">Soluciones</a><span>/</span><span>Agentes de IA</span></nav>
  <div class="cabeza-g">
    <h1 class="t1 rv"><span class="eti h1-eti">Agentes de IA y automatización de procesos para empresas</span>Agentes de IA que trabajan dentro de tu operación.</h1>
    <div class="rv" style="--d:.1s"><p class="lead">Diseñamos flujos de agentes: equipos de inteligencia artificial que apoyan o ejecutan actividades según las reglas de tu empresa, conectados a lo que ya usas y con tu equipo aprobando lo importante.</p><div class="btns" style="margin-top:28px">{btn("Agenda tu Discovery", DISC + "?interes=Automatización")}<a class="btn btn--borde" href="/soluciones/kaizen/">Ver Kaizen</a></div></div>
  </div>
</div></section>
<section class="sec sec--nube" aria-labelledby="h-qe"><div class="wrap">
  {cab("Qué es un flujo de agentes", 'No es un chatbot. <span class="gris">Es un equipo que ejecuta.</span>', "Un chatbot responde preguntas. Un flujo de agentes hace el trabajo: escribe, llama, agenda, actualiza registros y avisa a la persona correcta.", id_="h-qe")}
  <div class="grid g3">{q}</div>
</div></section>
<section class="sec" aria-labelledby="h-kz"><div class="wrap">
  <a class="kz-banda rv" href="/soluciones/kaizen/">
    <div><img src="/img/marca/kaizen.svg" alt="Kaizen" width="130" height="32"><h2 class="t3" id="h-kz">Kaizen: nuestro flujo de agentes para el área comercial.</h2><p>María atiende, Claudio coordina, Emilia sigue cada cotización, Sofía reactiva lo que se enfrió y Steve coordina a todos con tu equipo.</p><span class="enlace">Conoce Kaizen {FLECHA}</span></div>
    <div class="kz-eq" aria-hidden="true">{"".join(f'<img src="/img/kaizen/{a}.png" alt="" loading="lazy">' for a in ["sofia", "claudio", "maria", "emilia", "steve"])}</div>
  </a>
</div></section>
<section class="sec" aria-labelledby="h-ar"><div class="wrap">
  {cab("Por área", 'Un flujo de agentes <span class="gris">para cada área de tu empresa.</span>', "Partimos por donde más se repite el trabajo y más se pierde el seguimiento.", id_="h-ar")}
  <div class="areas">{ar}</div>
</div></section>
{herramientas()}
<section class="sec" aria-labelledby="h-cp"><div class="wrap">
  {cab("Cómo los construimos", 'De tu proceso <span class="gris">a tu equipo trabajando con agentes.</span>', "", f'<div class="btns" style="margin-top:4px">{btn("Agenda tu Discovery", DISC + "?interes=Automatización")}</div>', id_="h-cp")}
  <div class="pasos">{ps}</div>
</div></section>
{blog_teaser("agentes")}
{faq("Preguntas", 'Lo que todos nos preguntan <span class="gris">sobre agentes de IA.</span>', FAQ_AGENTES)}
{cierre("¿Qué trabajo repetitivo le pasarías a un agente?", "Cuéntanos tu proceso y diseñamos contigo el flujo de agentes que lo resuelve.", interes="Automatización", media=("/video/areas/operaciones.mp4", "/video/areas/operaciones.jpg"))}'''
    ld = [faq_ld(FAQ_AGENTES), {"@context": "https://schema.org", "@type": "Service", "name": "Agentes de IA y flujos de agentes", "serviceType": "Agentes de inteligencia artificial para empresas", "provider": {"@type": "Organization", "name": "Optimizo"}, "areaServed": "CL", "url": DOMINIO + "/soluciones/agentes-de-ia/"}]
    return pagina("/soluciones/agentes-de-ia/", "Agentes de IA para empresas: flujos de agentes a la medida · Optimizo",
                  "Diseñamos flujos de agentes de IA para ventas, operaciones, logística y finanzas: agentes que ejecutan tareas, conectados a tus herramientas y con tu equipo aprobando lo importante.",
                  c, "soluciones", ld=ld)


def p_servicios():
    media = {"inteligencia-artificial": vfut("05-sala-de-control", "/video/areas/gerencia.mp4", "/video/areas/gerencia.jpg"), "software": vfut("04-memoria-red", "/video/areas/operaciones.mp4", "/video/areas/operaciones.jpg"),
             "automatizacion": vfut("03-fabrica-autonoma", "/video/areas/finanzas.mp4", "/video/areas/finanzas.jpg")}
    rel = {"inteligencia-artificial": ["lumina", "medula"], "software": ["medula"], "automatizacion": ["kaizen", "auto"]}
    filas = "".join(f'''<article class="srv{" srv--inv" if i % 2 else ""}" id="{k}"><div class="srv-media rv">{video(*media[k])}</div>
  <div class="srv-txt rv" style="--d:.08s"><span class="paso2-n">0{i+1}</span><h2 class="t2">{t}</h2><p class="lead">{d}</p><p class="srv-remate">{r}</p><div class="area-sols">{chips_sol(rel[k])}</div></div></article>''' for i, (k, t, d, r) in enumerate(CAPACIDADES))
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Servicios</span></nav>
  <div class="cabeza-g">
    <h1 class="t1 rv"><span class="eti h1-eti">Inteligencia artificial, software a medida y automatización de procesos</span>Tres capacidades. Un mismo propósito.</h1>
    <div class="rv" style="--d:.1s"><p class="lead">Diseñamos tecnología alrededor de tu operación, no al revés.</p><div class="btns" style="margin-top:28px">{btn("Agenda tu Discovery")}</div></div>
  </div>
</div></section>
<section class="sec sec--sin" style="padding-top:0"><div class="wrap srvs">{filas}</div></section>
{herramientas("Se conecta con lo que tu empresa ya usa.", "WhatsApp, tu CRM, tu ERP, tus planillas y más de 170 aplicaciones.")}
{cierre("¿Qué podríamos optimizar en tu empresa?", "No necesitas llegar con la solución definida. Cuéntanos qué quieres mejorar.")}'''
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": t, "description": d, "provider": {"@type": "Organization", "name": "Optimizo"}, "areaServed": "CL", "url": f"{DOMINIO}/servicios/#{k}"} for k, t, d, r in CAPACIDADES]
    return pagina("/servicios/", "Inteligencia artificial, software a medida y automatización de procesos · Optimizo",
                  "Servicios de Optimizo: inteligencia artificial aplicada, desarrollo de software a medida y automatización de procesos con agentes, alrededor de tu operación.",
                  c, "servicios", ld=ld)


def p_como():
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Cómo trabajamos</span></nav>
  <div class="cabeza-g">
    <h1 class="t1 rv"><span class="eti h1-eti">Consultoría de transformación digital con IA</span>Primero entendemos. Después diseñamos.</h1>
    <div class="rv" style="--d:.1s"><p class="lead">Nuestro punto de partida no es una tecnología. Es tu operación.</p><div class="btns" style="margin-top:28px">{btn("Agenda tu Discovery")}</div></div>
  </div>
</div></section>
<section class="sec sec--sin" style="padding-top:0"><div class="wrap">{pasos2()}</div></section>
<section class="sec sec--nube por" aria-labelledby="h-di"><div class="wrap por-in">
  <div class="por-t"><span class="eti rv">El primer paso</span><h2 class="t-por" id="h-di" data-encender>Todo parte con un Discovery. No necesitas llegar con la solución definida.</h2></div>
  <div class="por-d rv" style="--d:.1s"><p class="lead">Cuéntanos qué quieres mejorar. Desde una mejora puntual hasta un proyecto de mayor alcance.</p>{btn("Agenda tu Discovery")}</div>
</div></section>
{faq("Preguntas", "¿Tienes dudas? Pregúntanos.", FAQ_OPT)}
{cierre("¿Qué podríamos optimizar en tu empresa?", "Establecemos qué queremos mejorar, cómo lo vamos a medir y qué valor genera la solución.")}'''
    return pagina("/como-trabajamos/", "Cómo trabajamos: descubrir, priorizar, implementar y medir · Optimizo",
                  "Primero entendemos, después diseñamos y finalmente medimos. Así implementamos inteligencia artificial y automatización en tu empresa, por etapas.",
                  c, "como", ld=[faq_ld(FAQ_OPT)])


def p_nosotros():
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Nosotros</span></nav>
  <div class="cabeza-g">
    <h1 class="t1 rv"><span class="eti h1-eti">Empresa chilena de inteligencia artificial</span>Inteligencia artificial aplicada a problemas reales.</h1>
    <div class="rv" style="--d:.1s"><p class="lead">Impulsamos la transformación digital de las empresas con sistemas que optimizan procesos, potencian equipos y agilizan decisiones.</p></div>
  </div>
</div></section>
<section class="sec sec--sin" style="padding-top:0"><div class="wrap"><div class="banda-v rv">{video(*vfut("05-sala-de-control", "/video/heroe.mp4", "/video/heroe.jpg"))}</div></div></section>
<section class="sec por" aria-labelledby="h-por"><div class="wrap por-in">
  <div class="por-t"><span class="eti rv">Lo que nos mueve</span><h2 class="t-por" id="h-por" data-encender>No desarrollamos tecnología por desarrollar. Diseñamos capacidades que ayudan a las empresas a trabajar mejor.</h2></div>
  <div class="por-d rv" style="--d:.1s"><p class="lead">Somos un equipo de Santiago de Chile que une inteligencia artificial, software y automatización en sistemas para la operación.</p>{btn("Ver soluciones", "/soluciones/", "btn--borde")}</div>
</div></section>
{sec_poderes_corto()}
{clientes()}
{cierre("¿Qué podríamos optimizar en tu empresa?", "No necesitas llegar con la solución definida. Cuéntanos qué quieres mejorar.")}'''
    return pagina("/nosotros/", "Nosotros · Optimizo, inteligencia artificial aplicada a problemas reales",
                  "Optimizo impulsa la transformación digital de las empresas con inteligencia artificial, software y automatización. Hecho en Santiago de Chile.",
                  c, "nosotros")


def p_contacto():
    ints = "".join(f'<label><input type="checkbox" name="interes" value="{n}">{n}</label>' for n in ["Kaizen", "Lumina", "Medula", "Inteligencia artificial", "Software a medida", "Automatización", "Aún no lo sé"])
    c = f'''
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><span>Contacto</span></nav>
  <div class="contacto">
    <div>
      <h1 class="t1 rv"><span class="eti h1-eti">Agenda tu Discovery</span>¿Qué podríamos optimizar en tu empresa?</h1>
      <p class="lead rv" style="--d:.1s">No necesitas llegar con la solución definida. Cuéntanos qué necesitas mejorar. Nosotros te ayudamos a explorar cómo hacerlo posible.</p>
      <div class="datos rv" style="--d:.15s">
        <a href="https://wa.me/{WA}" rel="noopener"><small>WhatsApp</small><b>+56 9 5708 0410</b></a>
        <div><small>Dónde</small><b>Santiago de Chile</b></div>
        <a href="{URL_LUMINA}" rel="noopener"><small>Lumina</small><b>lumina.optimizo.ai</b></a>
        <a href="{URL_MEDULA}" rel="noopener"><small>Medula</small><b>getmedula.ai</b></a>
      </div>
    </div>
    <form class="form rv" id="f-discovery" data-wa="{WA}" style="--d:.1s" novalidate>
      <div class="fila"><label><b>Nombre</b><input name="nombre" autocomplete="name" required></label><label><b>Empresa</b><input name="empresa" autocomplete="organization" required></label></div>
      <div class="fila"><label><b>Correo</b><input name="correo" type="email" autocomplete="email" required></label><label><b>Teléfono <span>(opcional)</span></b><input name="telefono" type="tel" autocomplete="tel" placeholder="+56 9"></label></div>
      <div class="fila"><label><b>Cargo</b><input name="cargo" autocomplete="organization-title" required></label><label><b>Equipo comercial <span>(opcional)</span></b><select name="equipo"><option value="">¿Cuántas personas?</option><option>Solo yo</option><option>2 a 5</option><option>6 a 15</option><option>16 a 50</option><option>Más de 50</option><option>No tenemos equipo comercial</option></select></label></div>
      <fieldset style="border:0;display:grid;gap:10px"><legend style="font-size:13.5px;font-weight:600;margin-bottom:10px">¿Qué te interesa?</legend><div class="intereses">{ints}</div></fieldset>
      <label><b>¿Qué te gustaría mejorar? <span>(opcional)</span></b><textarea name="mensaje" placeholder="Cuéntanos tu desafío con tus palabras."></textarea></label>
      <button class="btn btn--tinta" type="submit">Agenda tu Discovery{FLECHA}</button>
      <p class="nota">Al enviar se abre WhatsApp con tu mensaje listo para mandarlo a Optimizo.</p>
      <p class="nota" id="f-ok" tabindex="-1" hidden style="color:var(--tealp);font-weight:600">Listo. Envía el mensaje en WhatsApp y te contactamos para agendar.</p>
    </form>
  </div>
</div></section>
{faq("Preguntas", 'Antes de <span class="gris">conversar.</span>', FAQ_OPT[2:4] + FAQ_OPT[7:] + FAQ_OPT[1:2])}'''
    return pagina("/contacto/", "Contacto · Agenda tu Discovery con Optimizo",
                  "Agenda tu Discovery con Optimizo: cuéntanos qué necesitas mejorar y exploramos juntos cómo hacerlo posible con inteligencia artificial, software y automatización.",
                  c, "contacto", ld=[faq_ld(FAQ_OPT[2:4] + FAQ_OPT[7:] + FAQ_OPT[1:2])])


def p_404():
    c = f'''<section class="cierre" style="padding-top:calc(var(--hdr) + 140px)"><div class="wrap"><img class="cierre-iso" src="/img/marca/optimizo-iso.svg" alt="" width="56" height="56"><h1 class="t2">Esta página no existe.</h1><p class="lead">Puede que el enlace haya cambiado. Te dejamos los caminos principales.</p><div class="btns">{btn("Ir al inicio", "/")}<a class="btn btn--borde" href="/soluciones/">Ver soluciones</a></div></div></section>'''
    pagina("/404/", "Página no encontrada · Optimizo", "La página que buscas no existe.", c)
    (WWW / "404.html").write_text((WWW / "404/index.html").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.rmtree(WWW / "404")


def sitemap(rutas):
    xs = "".join(f"<url><loc>{DOMINIO}{r}</loc></url>" for r in rutas)
    (WWW / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{xs}</urlset>\n', encoding="utf-8")
    (WWW / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")


if __name__ == "__main__":
    copiar_assets()
    rutas = [p_inicio(), p_soluciones(), p_kaizen(), p_lumina(), p_medula(), p_servicios(), p_como(), p_nosotros(), p_contacto()]
    import blog
    rutas += [p_agentes()] + blog.paginas(sys.modules[__name__])
    rutas += __import__("kaizen").RUTAS_AGENTES  # páginas de cada agente de Kaizen
    p_404()
    sitemap(rutas)
    print(f"{len(rutas)} páginas + 404 en {WWW}")
