"""Kaizen dentro de optimizo.ai (22-nov-2026).

Arma /soluciones/kaizen/ (el flujo completo: dos caminos, avisos, agentes, conversación atada al scroll,
cómo funciona, comparativa y preguntas) y una página por agente en /soluciones/kaizen/<agente>/.
Lo llama p_kaizen() de construir.py; usa sus piezas (pagina, cab, btn, cierre, faq) a través de C = el módulo construir.
CSS y JS propios en sitio/kaizen/ (se copian a www/css y www/js). Los textos son los de la narrativa de Kaizen.
"""
import html, json, shutil

AG = [
 dict(slug="maria", nombre="María", rol="SDR · Ejecutiva de desarrollo de ventas", foto="maria-avatar.jpg", col="#0f7a63",
  uno="Atiende a cada lead nuevo por WhatsApp, llamada y correo, y le agenda la reunión.",
  hero="Responde en segundos, entiende lo que necesita el cliente y le deja la reunión agendada en el calendario del equipo.",
  caps=[("Conversa, no manda menús","Escribe como una persona del equipo: entiende audios, textos y dudas sueltas, y avanza hacia la reunión."),
        ("Llama cuando conviene","Llama por teléfono dentro del horario, respeta feriados y no insiste dos veces el mismo día."),
        ("Agenda sola","Propone horarios libres, crea la reunión con su link y la deja en el calendario de tu equipo."),
        ("Sabe con quién habla","Antes de escribir revisa la ficha del lead: de qué anuncio llegó, qué pidió y qué ya se habló.")],
  chat=[("l","Hola, vi su anuncio de demarcación de pisos"),("a","Hola Camila, soy María. ¿Es para una bodega o una planta?"),("l","Una bodega de 2.000 m²"),("a","Perfecto. Puedo agendarte una reunión online con nuestro especialista. ¿Te sirve el jueves a las 10:00 o el viernes a las 15:00?"),("l","Jueves 10:00"),("a","Listo, quedó agendada. Te llega el link por correo y WhatsApp.")],
  con=["WhatsApp","Llamadas","Correo","Calendario y Meet","Anuncios de Meta","Zoho"], sig="claudio",
  faq=[("¿Sabe que es una IA?","Se presenta como asistente del equipo y, si le preguntan directo, responde con sinceridad que es una IA."),("¿Qué pasa si el cliente pide hablar con una persona?","Se detiene, deja el contexto en la ficha y avisa a quien corresponda del equipo."),("¿Escribe a cualquier hora?","Respeta los horarios que definas para llamadas y mensajes, y los feriados.")]),
 dict(slug="claudio", nombre="Claudio", rol="Sales Coordinator · Coordinador comercial", foto="claudio-avatar.jpg", col="#1d4ed8",
  uno="Acompaña al cliente desde que agenda hasta que entrega todo para cotizar.",
  hero="Confirma la reunión con su link, recuerda a tiempo, graba, arma la minuta y le pide el visado a tu ejecutivo.",
  caps=[("Confirma y recuerda","Manda el link por WhatsApp y correo, y recuerda el día antes, el día de la reunión y minutos antes."),
        ("Registra la reunión","Entra a la reunión online, la graba y deja resumen, compromisos y próximos pasos en la ficha."),
        ("Pide el visado","Propone el siguiente paso y espera la decisión de tu ejecutivo antes de cambiar nada."),
        ("Cierra pendientes","Pide al cliente lo que falta para cotizar y avisa cuando ya está todo.")],
  chat=[("a","Hola Andrés, soy Claudio y te acompaño en tu proyecto. Te confirmo la reunión online para el jueves a las 10:00. Entra con este enlace: meet.google.com/…"),("l","Gracias, ahí estaré"),("a","Buenos días, Andrés. Hoy a las 10:00 tenemos nuestra reunión online. Cualquier cosa me escribes por aquí."),("l","Listo")],
  con=["WhatsApp","Correo","Google Meet","Minutas y transcripción","Zoho","Calendario"], sig="emilia",
  faq=[("¿Cambia algo sin que lo apruebe una persona?","No. Sin visado de tu ejecutivo no cambia la fase del lead ni toca tu CRM."),("¿Qué pasa si el cliente no llega?","Espera unos minutos, avisa, propone reagendar y, si no responde, lo pasa a una persona."),("¿Dónde queda lo conversado?","En la ficha del lead: minuta, transcripción, compromisos y próximos pasos.")]),
 dict(slug="emilia", nombre="Emilia", rol="Account Manager · Ejecutiva de cuentas", foto="emilia-avatar.jpg", col="#b45309",
  uno="Lleva cada cotización hasta el negocio ganado y sigue con el cliente en la postventa.",
  hero="Da seguimiento a cada cotización, recibe la orden de compra y acompaña al cliente después de la venta.",
  caps=[("Seguimiento sin presión","Retoma cada cotización en el momento justo, con un tono cercano y sin insistir de más."),
        ("Resuelve dudas","Contesta lo básico y deriva a una persona lo que es comercial o técnico."),
        ("Acompaña la postventa","Recibe consultas de entrega, instalación y garantía, y detecta cuándo el cliente vuelve a comprar."),
        ("Recibe la orden de compra","Detecta cuándo el cliente envía su orden y avisa para pasarlo a ganado.")],
  chat=[("a","Hola Daniela, te escribo por la cotización de las 7 bodegas. ¿Pudiste revisarla?"),("l","Sí, falta que la apruebe gerencia"),("a","Perfecto. ¿Para cuándo creen tener la respuesta? Así lo dejo agendado y no te molesto antes.")],
  con=["WhatsApp","Correo","Zoho","Cotizador"], sig="sofia",
  faq=[("¿Negocia condiciones comerciales?","No. Eso lo ve tu ejecutivo; Emilia lo deriva con todo el contexto."),("¿Escribe a clientes que ya compraron?","Sí, para la postventa y las recompras, siempre con el contexto de su historial.")]),
 dict(slug="sofia", nombre="Sofía", rol="BDR · Ejecutiva de desarrollo de negocios", foto="sofia-avatar.jpg", col="#9333ea",
  uno="Retoma a los contactos que se enfriaron y a los clientes de antes, en el momento justo.",
  hero="Retoma conversaciones en pausa con mensajes oportunos y detecta quién vuelve a tener una necesidad.",
  caps=[("Retoma en el momento justo","Vuelve a escribir según la etapa y el tiempo, con un mensaje distinto cada vez, sin insistir de más."),
        ("Detecta oportunidades","Si el cliente menciona otro proyecto, lo deja anotado para que el equipo lo trabaje."),
        ("Reconecta clientes de antes","Vuelve a hablar con clientes que ya compraron y detecta nuevas necesidades."),
        ("Deja todo registrado","Cada respuesta queda en la ficha del lead para el resto del equipo.")],
  chat=[("a","Hola Marcela, hace un tiempo conversamos de tableros para tu planta. ¿Sigue siendo un tema para este año?"),("l","Sí, lo retomamos en enero"),("a","Genial, te escribo a inicios de enero y lo dejo anotado.")],
  con=["WhatsApp","Correo","Zoho","Ficha del lead"], sig="maria",
  faq=[("¿Puede molestar a un cliente?","Tiene límites de frecuencia, respeta a quien pidió no ser contactado y se detiene apenas el cliente responde."),("¿Qué hace con quien no responde?","Lo deja en standby con fecha para retomarlo, sin insistir.")]),

 dict(slug="steve", nombre="Steve", rol="Sales Operations Manager · Jefe de operaciones comerciales", foto="avatar_steve.jpg", col="#14212F",
  uno="Coordina a los agentes y le habla a tu equipo: agenda del día, visados y traspasos en un solo hilo.",
  hero="Es la voz interna del área comercial: reparte el trabajo, presenta lo importante a tu equipo y vigila que todo funcione.",
  caps=[("Un solo interlocutor","Le habla a tu equipo comercial por un solo canal, con pocos mensajes y siempre con la misma forma."),
        ("Agenda y visados","Arma la agenda del día, presenta cada minuta con el siguiente paso propuesto y ejecuta cuando tu equipo responde."),
        ("Reparte el trabajo","Asigna leads según zona, producto y carga, y le da instrucciones a los agentes."),
        ("Cuida la calidad","Revisa a los agentes, detecta errores antes que un cliente y prepara el feedback de las reuniones.")],
  chat=[("a","Buenos días, Félix. Hoy tienes 2 reuniones: 10:00 Empresa Alfa y 15:00 Empresa Beta. Te dejo la ficha de cada una."),("l","Gracias"),("a","Terminó la reunión con Empresa Alfa. Claudio propone una visita técnica. 1 aprobar · 2 otro camino · 3 llámame"),("l","1"),("a","Listo, quedó agendada para el martes.")],
  con=["WhatsApp","Calendario","CRM","Minutas","Meta Ads"], sig="maria",
  faq=[("¿Habla con los clientes?","No. Solo con tu equipo; los clientes hablan con María, Claudio, Emilia y Sofía."),("¿Decide solo?","Lo importante pasa siempre por una persona de tu equipo: él propone y tu equipo aprueba."),("¿Entra a las reuniones?","No. A las reuniones entra Claudio, y Steve recibe la minuta.")]),
]



BY = {a["slug"]: a for a in AG}
ORDEN = ["maria", "claudio", "emilia", "sofia", "steve"]
AVATAR = {"maria": "maria-avatar.jpg", "claudio": "claudio-avatar.jpg", "emilia": "emilia-avatar.jpg", "sofia": "sofia-avatar.jpg", "steve": "avatar_steve.jpg"}
TINTES = {"maria": ("#EAF4F1", "#0f7a63"), "claudio": ("#EBF0FB", "#1d4ed8"), "emilia": ("#FBF1E6", "#b45309"), "sofia": ("#F4ECFB", "#9333ea")}
RUTAS_AGENTES = [f"/soluciones/kaizen/{s}/" for s in ORDEN]
OK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
FL = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
FLI = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M13 8H3M7 4L3 8l4 4"/></svg>'
corto = lambda a: a["rol"].split(" · ")[0]
largo = lambda a: a["rol"].split(" · ")[-1]
img_ag = lambda s: f"/img/kaizen/{s}.png"
av = lambda s: f"/img/kaizen/av/{AVATAR[s]}"
lg = lambda k: f"/img/kaizen/logos/{k}.svg"

# recursos propios de Kaizen (viven en recursos/kaizen del repo)
def copiar(C):
    R = C.REPO / "recursos/kaizen"
    pares = [(R / "avatares" / f, f"img/kaizen/av/{f}") for f in AVATAR.values()]
    pares += [(p, f"img/kaizen/logos/{p.name}") for p in (R / "logos").glob("*.svg")]
    for src, dst in pares:
        d = C.WWW / dst
        d.parent.mkdir(parents=True, exist_ok=True)
        if not d.exists() or d.stat().st_size != src.stat().st_size:
            shutil.copy2(src, d)
    for f in ("kaizen.css", "kaizen.js"):
        src = C.RAIZ / "kaizen" / f
        d = C.WWW / ("css" if f.endswith(".css") else "js") / f
        shutil.copy2(src, d)


def recursos(C, datos=True):
    js = json.dumps([dict(slug=a["slug"], nombre=a["nombre"], foto=AVATAR[a["slug"]], chat=a["chat"]) for a in AG], ensure_ascii=False)
    d = f'<script type="application/json" id="kz-agentes">{html.escape(js, quote=False)}</script>' if datos else ""
    return f'<link rel="stylesheet" href="/css/kaizen.css?v={C.V}">{d}<script src="/js/kaizen.js?v={C.V}" defer></script>'


# ───────── WhatsApp de iPhone, fiel al real (la vista del cliente) ─────────
W = {
 "atras": '<svg viewBox="0 0 12 20" aria-hidden="true"><path d="M10 2L2 10l8 8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 "video": '<svg viewBox="0 0 26 18" aria-hidden="true"><rect x="1" y="2" width="16" height="14" rx="3.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M17.5 7.2l6-3.6v10.8l-6-3.6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 "fono": '<svg viewBox="0 0 22 22" aria-hidden="true"><path d="M20 15.6v2.8a1.9 1.9 0 0 1-2 1.9A18.4 18.4 0 0 1 1.7 4 1.9 1.9 0 0 1 3.6 2h2.8a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.6a1.9 1.9 0 0 1-.4 2L7.4 9.4a15 15 0 0 0 5.2 5.2l1.2-1.2a1.9 1.9 0 0 1 2-.4c.8.3 1.7.6 2.6.7a1.9 1.9 0 0 1 1.6 1.9z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 "mas": '<svg viewBox="0 0 22 22" aria-hidden="true"><path d="M11 3v16M3 11h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 "camara": '<svg viewBox="0 0 26 22" aria-hidden="true"><path d="M3 7a2 2 0 0 1 2-2h3l2-2.5h6L18 5h3a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="13" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
 "mic": '<svg viewBox="0 0 18 24" aria-hidden="true"><rect x="5" y="1.5" width="8" height="14" rx="4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M2 11.5a7 7 0 0 0 14 0M9 18.5v4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
 "sticker": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M18 10.5V6a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v8a4 4 0 0 0 4 4h4.5zM18 10.5h-4a3.5 3.5 0 0 0-3.5 3.5v4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
 "senal": '<svg viewBox="0 0 18 12" aria-hidden="true"><rect x="0" y="8" width="3" height="4" rx=".8"/><rect x="5" y="5.5" width="3" height="6.5" rx=".8"/><rect x="10" y="3" width="3" height="9" rx=".8"/><rect x="15" y="0" width="3" height="12" rx=".8"/></svg>',
 "wifi": '<svg viewBox="0 0 16 12" aria-hidden="true"><path d="M8 11.5l2.4-3a3.8 3.8 0 0 0-4.8 0zM2.6 5.6a8.4 8.4 0 0 1 10.8 0l1.5-1.8a10.8 10.8 0 0 0-13.8 0zm2.2 2.6a5 5 0 0 1 6.4 0l1.5-1.8a7.4 7.4 0 0 0-9.4 0z"/></svg>',
 "bat": '<svg viewBox="0 0 27 12" aria-hidden="true"><rect x=".5" y=".5" width="23" height="11" rx="3.2" fill="none" stroke="currentColor" opacity=".4"/><rect x="2" y="2" width="20" height="8" rx="2"/><path d="M25 4v4a2 2 0 0 0 0-4z" opacity=".45"/></svg>',
}
def telefono(a):
    return f'''<div class="kz-ip" data-chat="{a["slug"]}"><div class="kz-ip-pant">
<div class="kz-ip-st"><b>9:41</b><i class="kz-ip-isla"></i><span class="kz-ip-ic">{W["senal"]}{W["wifi"]}{W["bat"]}</span></div>
<div class="kz-wa-hd"><span class="kz-wa-atras">{W["atras"]}<em>12</em></span><img src="{av(a["slug"])}" alt="" width="36" height="36"><div class="kz-wa-who"><b>{a["nombre"]}</b><small>en línea</small></div><span class="kz-wa-acc">{W["video"]}{W["fono"]}</span></div>
<div class="kz-wa-chat" aria-live="polite"></div>
<div class="kz-wa-in">{W["mas"]}<span class="kz-wa-campo"><span>Mensaje</span>{W["sticker"]}</span>{W["camara"]}{W["mic"]}</div><i class="kz-ip-home"></i></div></div>'''


# ───────── preguntas: barra para preguntar + sugeridas + lista visible (como las soluciones de Neisstech) ─────────
CLAVES = {  # palabras para responder sin IA
 "¿Los agentes dicen que son una IA?": ["ia","inteligencia artificial","bot","robot","humano","sinceridad"],
 "¿Necesito cambiar mis herramientas?": ["cambiar","herramientas","crm","zoho","hubspot","integrar","integracion","conectar"],
 "¿Llaman por teléfono?": ["llaman","llamar","llamada","telefono","fono","horario"],
 "¿Puedo supervisar lo que hacen?": ["supervisar","controlar","aprobar","aprobacion","revisar","visado"],
 "¿Qué pasa si un cliente quiere hablar con una persona?": ["hablar con una persona","persona","ejecutivo","derivar","vendedor"],
 "¿Cambian algo en mi CRM sin que lo apruebe una persona?": ["fase","etapa","pipeline","sin permiso","mover"],
 "¿Negocian precios o condiciones?": ["negociar","descuento","precio","condiciones","rebaja"],
 "¿Cómo empiezo?": ["empiezo","empezar","partir","costo","cuanto","demo","discovery","contratar","piloto"],
}
EXTRA = [("¿Escriben a cualquier hora?", "Respetan los horarios que definas para llamadas y mensajes, y los feriados.", ["hora","noche","fin de semana","feriado","domingo"]),
         ("¿Pueden molestar a un cliente?", "Tienen límites de frecuencia, respetan a quien pidió no ser contactado y se detienen apenas el cliente responde.", ["molestar","spam","insistir","frecuencia","bloquear"]),
         ("¿Dónde queda lo que se conversa?", "En la ficha del cliente: conversaciones, llamadas, correos, minuta de cada reunión, compromisos y próximos pasos.", ["ficha","historial","registro","minuta","guardar","transcripcion"])]

def preguntas(C, faq_base):
    todas = [(q, r, CLAVES.get(q, [])) for q, r in faq_base] + EXTRA
    sugs = "".join(f'<button type="button" data-a="{C.e(r)}">{C.e(q)}</button>' for q, r, k in todas[:4])
    lista = "".join(f'<details class="kz-fl-i"><summary>{C.e(q)}</summary><p>{C.e(r)}</p></details>' for q, r, k in todas)
    datos = json.dumps({"noSe": "Esa la vemos mejor con tu caso a la vista. Agenda tu Discovery y la revisamos juntos.", "disc": C.DISC + "?interes=Kaizen",
                        "respuestas": [{"k": k, "a": r} for q, r, k in todas]}, ensure_ascii=False)
    return f'''<section class="sec" id="preguntas" aria-labelledby="h-faq"><div class="wrap"><div class="kz-faq">
  <div class="kz-faq-cab"><span class="eti rv">Preguntas</span><h2 class="t2 rv" style="--d:.05s" id="h-faq">Pregúntale <span class="gris">a Kaizen.</span></h2></div>
  <div class="kz-faq-ia rv" data-kz-faq style="--d:.1s"><div class="kz-faq-log" aria-live="polite"></div>
    <form class="kz-faq-form"><img src="/img/marca/kaizen-iso.svg" alt="" aria-hidden="true"><input name="q" placeholder="Pregunta lo que quieras sobre los agentes de Kaizen" aria-label="Escribe tu pregunta sobre Kaizen" autocomplete="off"><button type="submit" aria-label="Enviar"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 13V3M4 7l4-4 4 4"/></svg></button></form>
    <div class="kz-faq-sugs" aria-label="Preguntas sugeridas">{sugs}</div><script type="application/json" data-kz-faq-datos>{datos}</script></div>
  <div class="kz-faq-lista rv"><h3 class="kz-fl-t">Preguntas frecuentes sobre los agentes de IA de Kaizen</h3>{lista}</div>
</div></div></section>''', [(q, r) for q, r, k in todas]


# ───────── la página de Kaizen dentro de optimizo.ai ─────────
def pagina_kaizen(C, faq_base):
    copiar(C)
    integ = "".join(f'<span title="{n}"><img src="{C.logo(n)}" alt="{n}" width="26" height="26" loading="lazy"></span>' for n in ["WhatsApp", "Gmail", "Google Calendar", "Outlook", "Meta", "Zoho", "HubSpot", "Salesforce", "Teams"])
    CAM = [("whatsapp", "El WhatsApp queda sin leer hasta el otro día", "María le responde en minutos y pregunta lo justo"),
           ("fono", "Nadie lo llama: el vendedor está en terreno", "Si no contesta, María lo llama dentro del horario"),
           ("googlecalendar", "Cuando le escriben, ya cotizó con otro", "La reunión queda en el calendario de tu equipo, con su link"),
           ("googlemeet", "Nadie se entera de que se perdió", "Claudio confirma, recuerda y deja la minuta")]
    FONO = '<svg viewBox="0 0 22 22" aria-hidden="true"><path d="M20 15.6v2.8a1.9 1.9 0 0 1-2 1.9A18.4 18.4 0 0 1 1.7 4 1.9 1.9 0 0 1 3.6 2h2.8a1.9 1.9 0 0 1 1.9 1.6c.1.9.4 1.8.7 2.6a1.9 1.9 0 0 1-.4 2L7.4 9.4a15 15 0 0 0 5.2 5.2l1.2-1.2a1.9 1.9 0 0 1 2-.4c.8.3 1.7.6 2.6.7a1.9 1.9 0 0 1 1.6 1.9z" fill="#1fa855"/></svg>'
    ic = lambda k: FONO if k == "fono" else f'<img src="{lg(k)}" alt="" width="22" height="22">'
    cam = "".join(f'<li class="kz-dc-paso"><span class="kz-dc-ic">{ic(k)}</span><p class="kz-dc-sin">{s}</p><p class="kz-dc-con">{c}</p></li>' for k, s, c in CAM)
    EJ = [("maria", "María agenda en minutos", "Llega un lead desde un anuncio, María le escribe, lo llama si no responde y le deja la reunión en el calendario."),
          ("claudio", "Claudio no deja que nadie falte", "Confirma con el link, recuerda el día antes y minutos antes, graba la reunión y deja la minuta lista."),
          ("emilia", "Emilia sigue cada cotización", "Retoma las cotizaciones en el momento justo y avisa cuando el cliente envía su orden de compra."),
          ("sofia", "Sofía reactiva lo que se enfrió", "Vuelve a hablar con contactos en pausa, con un mensaje distinto cada vez, y detecta nuevas oportunidades.")]
    ejs = "".join(f'<article class="kz-ej rv" style="--tinte:{TINTES[s][0]};--acento:{TINTES[s][1]};--d:{i*.07:.2f}s"><div class="kz-ej-vis"><img class="kz-ej-pj" src="{img_ag(s)}" alt="" loading="lazy"><div class="kz-ej-ui" data-ui="{s}" aria-hidden="true"></div></div><div class="kz-ej-tx"><small>{corto(BY[s])}</small><h3>{t}</h3><p>{d}</p></div></article>' for i, (s, t, d) in enumerate(EJ))
    cartas = "".join(f'<a class="kz-cd" href="/soluciones/kaizen/{a["slug"]}/"><div class="kz-cd-in"><div class="kz-cdi"><img src="{img_ag(a["slug"])}" alt="{a["nombre"]}" loading="lazy"></div><div class="kz-cd-info"><small>{a["rol"]}</small><h3>{a["nombre"]}</h3><p>{a["uno"]}</p><ul>{"".join(f"<li>{OK}{t}</li>" for t, d in a["caps"])}</ul><span class="enlace">Conoce a {a["nombre"]} {FL}</span></div></div><div class="kz-cd-pie"><b>{a["nombre"]}</b><small>{corto(a)}</small></div></a>' for a in (BY[s] for s in ORDEN))
    pest = "".join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-ag="{s}"><img src="{av(s)}" alt="">{BY[s]["nombre"]}</button>' for i, s in enumerate(ORDEN))
    fichas = "".join(f'<template id="kz-ficha-{a["slug"]}"><small>{a["rol"]}</small><h3>Conoce a {a["nombre"]}.</h3><p>{a["hero"]}</p><ul class="kz-ficha-caps">{"".join(f"<li><b>{t}</b><span>{d}</span></li>" for t, d in a["caps"])}</ul><a class="enlace" href="/soluciones/kaizen/{a["slug"]}/">Todo lo que hace {a["nombre"]} {FL}</a></template>' for a in AG)
    # cómo funciona: la pieza real de cada paso
    MIC = '<svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'
    CAMV = '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="13" height="12" rx="2.5"/><path d="M16 10l5-3v10l-5-3"/></svg>'
    MANO = '<svg viewBox="0 0 24 24"><path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V11m0-6.5a1.5 1.5 0 0 1 3 0V11m0-5a1.5 1.5 0 0 1 3 0v7.5a7 7 0 0 1-7 7h-.5A6.5 6.5 0 0 1 5 15l-1.5-3a1.5 1.5 0 0 1 2.6-1.5L8 13"/></svg>'
    COLG = '<svg viewBox="0 0 24 24"><path d="M3 14.5c5-5 13-5 18 0l-2.2 2.2-3.3-1.6v-2.6a12 12 0 0 0-7 0v2.6l-3.3 1.6z"/></svg>'
    CON = [("whatsapp", "WhatsApp Business"), ("gmail", "Gmail"), ("googlecalendar", "Google Calendar"), ("zoho", "Zoho CRM")]
    vis = {
     "meet": f'<div class="kz-v-meet"><div class="kz-v-meet-g"><div class="kz-v-tile"><img src="{av("claudio")}" alt=""><span>Optimizo</span></div><div class="kz-v-tile kz-v-tile--hab"><b>TE</b><span>Tu equipo</span><i class="kz-v-hab"></i></div><div class="kz-v-tile"><b>GC</b><span>Gerencia comercial</span></div></div><div class="kz-v-meet-bar"><i>{MIC}</i><i>{CAMV}</i><i>{MANO}</i><i class="rojo">{COLG}</i></div></div>',
     "conecta": '<div class="kz-v-con">' + "".join(f'<div class="kz-v-con-f" style="--i:{i}"><img src="{lg(k)}" alt="" class="{"ancho" if k == "zoho" else ""}"><b>{n}</b><span class="kz-v-sw"><i></i></span></div>' for i, (k, n) in enumerate(CON)) + '</div>',
     "prueba": '<div class="kz-v-prueba"><div class="kz-v-prueba-cab"><b>Conversación de prueba</b><span>Simulada</span></div><div class="kz-v-m l">Hola, ¿hacen proyectos en regiones?</div><div class="kz-v-m a">Sí, trabajamos en todo Chile. ¿En qué ciudad está tu planta?</div><ul class="kz-v-ok"><li>Usa el tono de tu marca</li><li>No inventa precios</li><li>Ofrece la reunión a tiempo</li></ul></div>',
     "activa": f'<div class="kz-v-act"><div class="kz-v-act-cab"><img src="{av("steve")}" alt=""><div><b>Steve</b><small>a tu equipo comercial</small></div></div><div class="kz-v-act-m">Buenos días, Félix. Hoy tienes 2 reuniones: 10:00 Empresa Alfa y 15:00 Empresa Beta. Te dejo la ficha de cada una.</div><div class="kz-v-act-m">Terminó la reunión con Empresa Alfa. Claudio propone una visita técnica.</div><div class="kz-v-act-b"><span class="on">1 · Aprobar</span><span>2 · Otro camino</span><span>3 · Llámame</span></div></div>',
    }
    PASOS = [("Conversamos", "Entendemos tu proceso comercial, tus productos y tu forma de hablar.", "meet"), ("Conectamos", "WhatsApp, correo, calendario y tu CRM, sin cambiar tus herramientas.", "conecta"),
             ("Probamos", "Los agentes practican con conversaciones simuladas antes de hablar con clientes.", "prueba"), ("Activamos", "Empiezan a trabajar con tu equipo supervisando cada decisión importante.", "activa")]
    pvis = "".join(f'<div class="kz-pv{" on" if n == 0 else ""}">{vis[k]}</div>' for n, (t, d, k) in enumerate(PASOS))
    pasos = "".join(f'<div class="kz-paso{" on" if n == 0 else ""}" data-kz-paso="{n}"><div class="kz-paso-vm">{vis[k]}</div><span class="kz-paso-n">0{n+1}</span><h3>{t}</h3><p>{d}</p></div>' for n, (t, d, k) in enumerate(PASOS))
    CMP = [("Responde y conversa solo", "Sí", "No", "Con menús", "No"), ("Llama por teléfono", "Sí", "Sí, una persona", "No", "No"), ("Agenda y recuerda reuniones", "Sí", "A veces", "Parcial", "No"),
           ("Registra minutas y visados", "Sí", "Rara vez", "No", "Manual"), ("Todo en una ficha por cliente", "Sí", "No", "No", "Si se carga a mano"), ("Tu equipo aprueba lo importante", "Siempre", "Sí", "No", "No")]
    selc = "".join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}">{t}</button>' for i, t in enumerate(["A mano", "Con un bot de flujos", "Solo con un CRM"]))
    filas = "".join(f'<div class="kz-cmp-f"><b>{r[0]}</b><span class="kz-cmp-sin{" mal" if r[2] != "Sí" else ""}" data-v=\'{json.dumps([r[2], r[3], r[4]], ensure_ascii=False)}\'>{r[2]}</span><span class="kz-cmp-fl" aria-hidden="true">{FL}</span><span class="kz-cmp-k">{OK}{r[1]}</span></div>' for r in CMP)
    faq_html, faq_todas = preguntas(C, faq_base)
    n_chat = max(len(a["chat"]) for a in AG)
    cuerpo = f'''{recursos(C)}
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><a href="/soluciones/">Soluciones</a><span>/</span><span>Kaizen</span></nav>
  <div class="cabeza-g">
    <div>
      <div class="marca-sol rv"><img src="/img/marca/kaizen.svg" alt="Kaizen" width="140" height="34"><span class="de">de Optimizo</span></div>
      <h1 class="t1 rv" style="--d:.05s"><span class="eti h1-eti">Agentes de IA para ventas y WhatsApp Business</span>Superpoderes para tu <span class="kz-tl">equipo comercial.</span></h1>
      <p class="lead rv" style="--d:.1s">Ninguna oportunidad se queda sin seguimiento. Los agentes de IA se encargan de lo repetitivo, todos a la vez y sin pausa; tu equipo se dedica a lo que solo una persona puede hacer: cerrar.</p>
      <div class="btns rv" style="--d:.15s;margin-top:32px">{C.btn("Agenda tu Discovery", C.DISC + "?interes=Kaizen")}<a class="btn btn--borde" href="#agentes">Conoce a los agentes</a></div>
    </div>
    <div class="kz-equipo rv" style="--d:.1s" aria-label="Los agentes de Kaizen">{"".join(f'<a href="/soluciones/kaizen/{s}/" style="--i:{i}"><img src="{img_ag(s)}" alt="{BY[s]["nombre"]}, {largo(BY[s])}"><span><b>{BY[s]["nombre"]}</b><small>{corto(BY[s])}</small></span></a>' for i, s in enumerate(ORDEN))}</div>
  </div>
</div></section>
<section class="herr" aria-label="Integraciones de Kaizen"><div class="wrap herr-in"><p class="rv">Se conecta con lo que ya usas, sin cambiar tus herramientas.</p><div class="herr-logos rv" style="--d:.08s">{integ}</div></div></section>
{C.clientes(compacto=True) if hasattr(C, "clientes") else ""}

<section class="sec" aria-labelledby="h-dc"><div class="wrap">
  {C.cab("Seguimiento de leads", 'El mismo lead, <span class="gris">dos caminos.</span>', "Lo repetitivo se automatiza. Tu equipo se enfoca en lo que cierra negocios.", id_="h-dc")}
  <div class="kz-dc" id="kz-dc"><div class="kz-dc-ini"><span><img src="{lg("meta")}" alt="" width="24" height="24">Llega un lead desde un anuncio</span></div>
    <div class="kz-dc-cab"><span class="kz-dc-cab-sin">Sin Kaizen</span><span class="kz-dc-cab-con"><img src="/img/marca/kaizen-iso.svg" alt="" width="20" height="20">Con Kaizen</span></div>
    <ol class="kz-dc-pasos">{cam}</ol>
    <div class="kz-dc-fin"><span class="kz-dc-fin-sin">Lead perdido</span><span class="kz-dc-fin-con">{OK}Reunión agendada</span></div></div>
  <p class="chico" style="margin-top:18px;text-align:center">Ejemplo ilustrativo.</p>
</div></section>

<section class="sec sec--nube" aria-labelledby="h-auto"><div class="wrap">
  <div class="kz-auto"><div>{C.cab("En la práctica", 'Automatización que trabaja <span class="gris">mientras duermes.</span>', id_="h-auto")}<p class="lead rv" style="--d:.1s;margin-top:-12px">Flujos que ya cambian el trabajo comercial de nuestros clientes: más conversaciones y menos horas de trabajo manual.</p></div>
  <div class="kz-escena rv" id="kz-escena" aria-hidden="true"></div></div>
  <div class="kz-ejs">{ejs}</div>
</div></section>

<section class="sec" id="agentes" aria-labelledby="h-ag"><div class="wrap">
  {C.cab("Los agentes", 'Encuentra al agente <span class="gris">para cada etapa.</span>', "Cada agente está diseñado para hacerse cargo de una función concreta de tu área comercial, para que dejes de hacer malabares y armes un equipo que escala contigo.", id_="h-ag")}
</div>
  <div class="kz-carw"><button class="kz-carb prev" type="button" aria-label="Agente anterior">{FLI}</button><div class="kz-car" id="kz-car"><div class="kz-track" id="kz-track">{cartas * 5}</div></div><button class="kz-carb next" type="button" aria-label="Agente siguiente">{FL}</button></div>
</section>

<section class="kz-conv" id="conversacion" aria-labelledby="h-conv" style="--n:{n_chat}"><div class="kz-conv-fijo"><div class="wrap"><div class="kz-demo">
  <div class="kz-demo-g">{telefono(AG[0])}<div class="kz-demo-lado"><span class="eti">Conversación de ejemplo</span><h2 class="t2" id="h-conv">Así se ve <span class="gris">en una conversación.</span></h2>
    <div class="kz-pest" role="tablist" aria-label="Elige un agente">{pest}</div><div class="kz-ficha" id="kz-ficha" aria-live="polite"></div><p class="chico">Ejemplo ilustrativo. Cada agente adopta el tono y la información de tu empresa.</p></div></div>
  <div class="kz-conv-barra" aria-hidden="true"><i id="kz-conv-barra"></i></div>{fichas}
</div></div></div></section>

<section class="sec" id="como-funciona" aria-labelledby="h-kp"><div class="wrap">
  {C.cab("Cómo funciona", 'Del arranque <span class="gris">a los resultados.</span>', "Nos encargamos de conectar todo para que tú no tengas que hacerlo.", id_="h-kp")}
  <div class="kz-pasos"><div class="kz-pasos-vis" aria-hidden="true">{pvis}<span class="kz-pasos-n" id="kz-pasos-n">01 / 04</span></div><div>{pasos}</div></div>
</div></section>

<section class="sec sec--nube" id="comparativa" aria-labelledby="h-cmp"><div class="wrap">
  {C.cab("Comparativa", '¿Cómo lo haces <span class="gris">hoy?</span>', "Elige cómo atiende hoy tu equipo y mira qué cambia con Kaizen.", id_="h-cmp")}
  <div class="kz-cmp rv" id="kz-cmp"><div class="kz-cmp-sel" role="tablist" aria-label="Cómo atiendes hoy">{selc}<i aria-hidden="true"></i></div>
    <div class="kz-cmp-cab"><span></span><span class="kz-cmp-cab-sin">Sin Kaizen</span><span></span><span class="kz-cmp-cab-k"><img src="/img/marca/kaizen-iso.svg" alt="" width="20" height="20">Con Kaizen</span></div><div>{filas}</div></div>
</div></section>
{C.blog_teaser("kaizen") if hasattr(C, "blog_teaser") else ""}
{faq_html}
{C.cierre("Superpoderes para tu equipo comercial.", "Agenda tu Discovery y lo vemos con un caso parecido al tuyo.", interes="Kaizen")}'''
    ld = [C.faq_ld(faq_todas), {"@context": "https://schema.org", "@type": "Service", "name": "Kaizen · Agentes de IA para ventas", "serviceType": "Agentes de IA para WhatsApp Business y ventas",
           "provider": {"@type": "Organization", "name": "Optimizo"}, "areaServed": "CL", "url": C.DOMINIO + "/soluciones/kaizen/"}]
    ruta = C.pagina("/soluciones/kaizen/", "Agentes de IA para ventas y WhatsApp Business · Kaizen de Optimizo",
                    "Kaizen: agentes de IA que atienden leads por WhatsApp, llamada y correo, agendan reuniones, siguen cotizaciones y reactivan clientes. Se conecta a tu CRM.",
                    cuerpo, "soluciones", ld=ld)
    for a in AG:
        pagina_agente(C, a)
    return ruta


CONN = {"WhatsApp": "whatsapp", "Calendario y Meet": "googlemeet", "Google Meet": "googlemeet", "Calendario": "googlecalendar", "Anuncios de Meta": "meta", "Meta Ads": "meta", "Zoho": "zoho"}

def pagina_agente(C, a):
    s = a["slug"]
    sig = BY[a["sig"]]; ant = next((x for x in AG if x["sig"] == s and x["slug"] != "steve"), None)
    def vec(x, et): return f'<a class="kz-vec rv" href="/soluciones/kaizen/{x["slug"]}/"><img src="{av(x["slug"])}" alt=""><span><small>{et}</small><b>{x["nombre"]}</b><em>{x["rol"]}</em></span></a>'
    vecs = "".join(vec(x, "Coordina a") for x in AG if x["slug"] != "steve") if s == "steve" else (vec(ant, "Recibe de") if ant else "") + vec(sig, "Le entrega a")
    caps = "".join(f'<article class="card rv" style="--d:{i*.06:.2f}s;--c:var(--kaizen)"><h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(a["caps"]))
    con = "".join(f'<span class="kz-chip">{f"<img src={chr(34)}{lg(CONN[c])}{chr(34)} alt={chr(34)}{chr(34)}>" if c in CONN else ""}{c}</span>' for c in a["con"])
    lst = "".join(f'<li>{OK}{t}</li>' for t in ["Lee la ficha antes de escribir", "Recuerda cada conversación anterior", "Deja todo registrado al terminar", "Pasa el caso con contexto"])
    equipo_txt = "Steve coordina al equipo de agentes y es el único que le habla a tu equipo comercial." if s == "steve" else a["nombre"] + " no actúa solo: recibe el caso con contexto y se lo pasa al siguiente agente."
    cuerpo = f'''{recursos(C)}
<section class="cabeza"><div class="wrap">
  <nav class="migas" aria-label="Ruta"><a href="/">Inicio</a><span>/</span><a href="/soluciones/">Soluciones</a><span>/</span><a href="/soluciones/kaizen/">Kaizen</a><span>/</span><span>{a["nombre"]}</span></nav>
  <div class="cabeza-g">
    <div>
      <div class="marca-sol rv"><img src="/img/marca/kaizen.svg" alt="Kaizen" width="120" height="29"><span class="de">de Optimizo</span></div>
      <h1 class="t1 rv" style="--d:.05s"><span class="eti h1-eti">{a["rol"]}</span>Conoce <span class="kz-tl">a {a["nombre"]}.</span></h1>
      <p class="lead rv" style="--d:.1s">{a["hero"]}</p>
      <div class="btns rv" style="--d:.15s;margin-top:32px">{C.btn("Agenda tu Discovery", C.DISC + "?interes=Kaizen")}<a class="btn btn--borde" href="/soluciones/kaizen/#agentes">Ver a todo el equipo</a></div>
    </div>
    <div class="kz-ag-pj rv" style="--d:.1s"><img src="{img_ag(s)}" alt="{a["nombre"]}, {largo(a)}"></div>
  </div>
</div></section>
<section class="sec" aria-labelledby="h-c1"><div class="wrap kz-dos">
  <div>{C.cab("Conversación de ejemplo", 'Así se ve <span class="gris">en una conversación.</span>', id_="h-c1")}<p class="lead rv" style="margin-top:-12px">Ejemplo ilustrativo. Cada agente adopta el tono y la información de tu empresa.</p></div>
  {telefono(a)}
</div></section>
<section class="sec sec--nube" aria-labelledby="h-c2"><div class="wrap kz-dos">
  <div>{C.cab("Memoria compartida", 'No necesitas explicarle <span class="gris">todo otra vez.</span>', id_="h-c2")}<p class="lead rv" style="margin-top:-12px">{a["nombre"]} lee la ficha del cliente antes de hablar: lo que ya se conversó, lo que pidió y lo que falta. Y lo que aprende queda disponible para el resto del equipo.</p></div>
  <ul class="kz-lst rv">{lst}</ul>
</div></section>
<section class="sec" aria-labelledby="h-c3"><div class="wrap">
  {C.cab("Qué hace", f'Lo que hace <span class="gris">{a["nombre"]}.</span>', id_="h-c3")}
  <div class="grid g2">{caps}</div>
</div></section>
<section class="sec" aria-labelledby="h-c4"><div class="wrap">
  {C.cab("Trabaja en equipo", 'Un equipo <span class="gris">que se pasa el caso.</span>', equipo_txt, id_="h-c4")}
  <div class="kz-vecs">{vecs}</div>
  <div class="kz-chips rv" style="margin-top:40px"><span class="eti">Se conecta con</span>{con}</div>
</div></section>
{C.faq("Preguntas", f'Preguntas sobre <span class="gris">{a["nombre"]}.</span>', a["faq"])}
{C.cierre("Superpoderes para tu equipo comercial.", "Agenda tu Discovery y lo vemos con un caso parecido al tuyo.", interes="Kaizen")}'''
    ld = [C.faq_ld(a["faq"]), {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Soluciones", "item": C.DOMINIO + "/soluciones/"},
        {"@type": "ListItem", "position": 2, "name": "Kaizen", "item": C.DOMINIO + "/soluciones/kaizen/"},
        {"@type": "ListItem", "position": 3, "name": a["nombre"], "item": C.DOMINIO + f"/soluciones/kaizen/{s}/"}]}]
    return C.pagina(f"/soluciones/kaizen/{s}/", f'{a["nombre"]} · {a["rol"]} · Kaizen de Optimizo', a["hero"], cuerpo, "soluciones", ld=ld)
