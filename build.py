#!/usr/bin/env python3
"""Genera el sitio estático en la carpeta docs/.

Uso:  python3 build.py
Edita config.json y los archivos de contenido/ y vuelve a ejecutarlo.
"""
import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CFG = json.loads((RAIZ / "config.json").read_text(encoding="utf-8"))
SALIDA = RAIZ / "docs"
DOMINIO = CFG["dominio"].rstrip("/")
IMAGENES = RAIZ / "contenido" / "imagenes"
PUB = CFG.get("adsense_publisher_id", "").strip().replace("ca-pub-", "").replace("pub-", "")

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

CATEGORIAS = {
    "seguridad": ("Seguridad digital", "Protege tus cuentas, tus datos y tu dinero de las amenazas más comunes en internet."),
    "celulares": ("Celulares", "Consejos para que tu teléfono funcione mejor, dure más y guarde bien tu información."),
    "computadoras": ("Computadoras", "Mantenimiento, compra y uso diario de tu computadora, explicado paso a paso."),
    "internet": ("Internet y redes", "Mejora tu conexión en casa y navega con tranquilidad fuera de ella."),
    "productividad": ("Productividad", "Trucos y hábitos digitales para trabajar y estudiar con menos esfuerzo."),
}

PAGINAS_PIE = [
    ("sobre-nosotros", "Sobre nosotros"),
    ("contacto", "Contacto"),
    ("politica-de-privacidad", "Política de privacidad"),
    ("politica-de-cookies", "Política de cookies"),
    ("terminos-y-condiciones", "Términos y condiciones"),
    ("aviso-legal", "Aviso legal"),
    ("mapa-del-sitio", "Mapa del sitio"),
]


def fecha_larga(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def reemplazar_vars(texto):
    for clave, valor in CFG.items():
        texto = texto.replace("{{" + clave + "}}", str(valor))
    return texto


def leer_contenido(ruta):
    crudo = ruta.read_text(encoding="utf-8")
    cabecera, cuerpo = crudo.split("\n---\n", 1)
    meta = {}
    for linea in cabecera.strip().splitlines():
        k, v = linea.split(":", 1)
        meta[k.strip()] = reemplazar_vars(v.strip())
    meta["slug"] = re.sub(r"^\d+-", "", ruta.stem)
    meta["cuerpo"] = reemplazar_vars(cuerpo.strip())
    buscar_imagen(meta)
    return meta


def buscar_imagen(meta):
    """Imagen de portada: la indicada en 'imagen:' o contenido/imagenes/<slug>.(svg|webp|jpg|png).
    'imagen_social' es la versión JPG/PNG que usan Google y las redes sociales."""
    nombre = meta.get("imagen", "")
    if not nombre:
        for ext in ("svg", "webp", "jpg", "jpeg", "png"):
            if (IMAGENES / f"{meta['slug']}.{ext}").exists():
                nombre = f"{meta['slug']}.{ext}"
                break
    social = ""
    if nombre:
        if not (IMAGENES / nombre).exists():
            sys.exit(f"No existe la imagen contenido/imagenes/{nombre} ({meta['slug']})")
        base, ext = Path(nombre).stem, Path(nombre).suffix.lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp"):
            social = nombre
        else:
            for ext2 in ("png", "jpg", "jpeg", "webp"):
                if (IMAGENES / f"{base}.{ext2}").exists():
                    social = f"{base}.{ext2}"
                    break
    meta["imagen"] = nombre
    meta["imagen_social"] = social
    meta.setdefault("imagen_alt", "Ilustración: " + meta.get("titulo", ""))


def slugify(texto):
    t = texto.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        t = t.replace(a, b)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def anclas_e_indice(cuerpo):
    """Añade id a cada <h2> y devuelve (cuerpo, lista de (id, texto))."""
    indice = []

    def poner_id(m):
        texto = m.group(1)
        ident = slugify(texto)
        indice.append((ident, re.sub(r"<[^>]+>", "", texto)))
        return f'<h2 id="{ident}">{texto}</h2>'

    return re.sub(r"<h2>(.*?)</h2>", poner_id, cuerpo), indice


def e(t):
    return html.escape(t, quote=True)


# ---------------------------------------------------------------- plantilla

LOGO = ('<svg class="marca" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#0d7680"/>'
        '<path d="M9 11h14M16 11v12" stroke="#ffe3dc" stroke-width="3.2" stroke-linecap="round"/>'
        '<circle cx="23" cy="22" r="2.4" fill="#ff8a65"/></svg>')


def cabeza(titulo, descripcion, ruta, pre, tipo="website", extra="", imagen=""):
    canon = f"{DOMINIO}/{ruta}".replace("/index.html", "/")
    titulo_completo = titulo if titulo == CFG["nombre"] else f"{titulo} | {CFG['nombre']}"
    adsense = ""
    if PUB:
        adsense = (f'<meta name="google-adsense-account" content="ca-pub-{PUB}">\n'
                   f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-{PUB}" crossorigin="anonymous"></script>\n')
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo_completo)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="{e(CFG['nombre'])}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="es_LA">
{f'<meta property="og:image" content="{DOMINIO}/img/{imagen}">{chr(10)}<meta name="twitter:card" content="summary_large_image">{chr(10)}' if imagen else ''}<meta name="theme-color" content="#0d7680">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&display=swap">
<link rel="stylesheet" href="{pre}estilos.css">
{adsense}{extra}</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="sitio">
  <div class="ancho barra">
    <a class="logo" href="{pre}index.html">{LOGO}<span>{e(CFG['nombre'])}</span></a>
    <nav aria-label="Principal" class="nav">
      <a href="{pre}index.html">Inicio</a>
      {''.join(f'<a href="{pre}categoria/{k}.html">{v[0]}</a>' for k, v in CATEGORIAS.items())}
      <a href="{pre}sobre-nosotros.html">Sobre nosotros</a>
      <a href="{pre}contacto.html">Contacto</a>
    </nav>
  </div>
</header>
<main id="contenido">
"""


def pie(pre):
    anio = datetime.date.today().year
    return f"""</main>
<footer class="pie">
  <div class="ancho columnas">
    <div>
      <a class="logo" href="{pre}index.html">{LOGO}<span>{e(CFG['nombre'])}</span></a>
      <p>{e(CFG['descripcion'])}</p>
      <p>Escríbenos: <a href="mailto:{CFG['email']}">{CFG['email']}</a></p>
    </div>
    <div>
      <h2>Temas</h2>
      <ul>{''.join(f'<li><a href="{pre}categoria/{k}.html">{v[0]}</a></li>' for k, v in CATEGORIAS.items())}</ul>
    </div>
    <div>
      <h2>Información</h2>
      <ul>{''.join(f'<li><a href="{pre}{s}.html">{t}</a></li>' for s, t in PAGINAS_PIE)}</ul>
    </div>
  </div>
  <p class="ancho legal">© {anio} {e(CFG['nombre'])}. Todos los derechos reservados. El contenido de este sitio es original y no puede reproducirse sin permiso.</p>
</footer>
</body>
</html>
"""


def tarjeta(a, pre):
    cat = CATEGORIAS[a["categoria"]][0]
    mini = ""
    if a.get("imagen"):
        mini = (f'<a class="mini" href="{pre}articulos/{a["slug"]}.html" tabindex="-1" aria-hidden="true">'
                f'<img src="{pre}img/{a["imagen"]}" alt="" width="1200" height="630" loading="lazy" decoding="async"></a>\n  ')
    return f"""<article class="tarjeta">
  {mini}<a class="cat" href="{pre}categoria/{a['categoria']}.html">{cat}</a>
  <h3><a href="{pre}articulos/{a['slug']}.html">{e(a['titulo'])}</a></h3>
  <p>{e(a['descripcion'])}</p>
  <p class="datos"><time datetime="{a['fecha']}">{fecha_larga(a['fecha'])}</time> · {a['lectura']} min de lectura</p>
</article>"""


HERO_SVG = """<svg class="ilustracion" viewBox="0 0 480 360" role="img" aria-label="Ilustración de una laptop, un celular, un candado y una señal wifi">
  <rect x="20" y="300" width="440" height="14" rx="7" fill="#e9b9ad"/>
  <rect x="70" y="92" width="270" height="180" rx="14" fill="#1a1817"/>
  <rect x="84" y="106" width="242" height="152" rx="6" fill="#0d7680"/>
  <rect x="104" y="128" width="120" height="12" rx="6" fill="#ffe3dc"/>
  <rect x="104" y="150" width="190" height="8" rx="4" fill="#7fc3c8"/>
  <rect x="104" y="166" width="170" height="8" rx="4" fill="#7fc3c8"/>
  <rect x="104" y="182" width="180" height="8" rx="4" fill="#7fc3c8"/>
  <rect x="104" y="206" width="86" height="28" rx="14" fill="#ff8a65"/>
  <path d="M40 272h330l-18 28H58z" fill="#3a3330"/>
  <rect x="352" y="150" width="96" height="164" rx="16" fill="#990f3d"/>
  <rect x="362" y="166" width="76" height="126" rx="6" fill="#fff6f2"/>
  <circle cx="400" cy="303" r="5" fill="#ffe3dc"/>
  <rect x="374" y="182" width="52" height="8" rx="4" fill="#990f3d"/>
  <rect x="374" y="200" width="40" height="6" rx="3" fill="#e9b9ad"/>
  <rect x="374" y="214" width="46" height="6" rx="3" fill="#e9b9ad"/>
  <rect x="374" y="236" width="52" height="40" rx="6" fill="#0d7680"/>
  <path d="M360 52a60 60 0 0 1 84 0M374 68a38 38 0 0 1 56 0M388 84a16 16 0 0 1 28 0" fill="none" stroke="#0d7680" stroke-width="9" stroke-linecap="round"/>
  <circle cx="402" cy="100" r="7" fill="#0d7680"/>
  <path d="M188 40a26 26 0 0 1 52 0v20h-12V40a14 14 0 0 0-28 0v20h-12z" fill="#1a1817"/>
  <rect x="176" y="58" width="76" height="58" rx="10" fill="#ff8a65"/>
  <circle cx="214" cy="82" r="8" fill="#1a1817"/>
  <rect x="211" y="84" width="6" height="18" rx="3" fill="#1a1817"/>
</svg>"""


# ---------------------------------------------------------------- páginas

def escribir(ruta, contenido):
    destino = SALIDA / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding="utf-8")


def pagina_inicio(articulos):
    pre = ""
    destacado = articulos[0]
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "WebSite",
        "name": CFG["nombre"], "url": DOMINIO + "/", "inLanguage": "es",
        "description": CFG["descripcion"],
    }, ensure_ascii=False)
    cats = "".join(
        f'<a class="tema" href="categoria/{k}.html"><strong>{v[0]}</strong><span>{v[1]}</span>'
        f'<em>{sum(1 for a in articulos if a["categoria"] == k)} guías</em></a>'
        for k, v in CATEGORIAS.items())
    cuerpo = f"""<section class="portada">
  <div class="ancho portada-grid">
    <div>
      <h1>{e(CFG['lema'])}</h1>
      <p class="intro">{e(CFG['descripcion'])} Sin tecnicismos innecesarios y con pasos que puedes seguir hoy mismo.</p>
      <a class="boton" href="articulos/{destacado['slug']}.html">Leer la guía más reciente</a>
      <a class="boton secundario" href="sobre-nosotros.html">Conoce el proyecto</a>
    </div>
    {HERO_SVG}
  </div>
</section>
<section class="ancho seccion">
  <h2 class="titulo-seccion">Guías recientes</h2>
  <div class="rejilla">{''.join(tarjeta(a, pre) for a in articulos[:12])}</div>
  {f'<p class="ver-todas"><a class="boton secundario" href="mapa-del-sitio.html">Ver las {len(articulos)} guías</a></p>' if len(articulos) > 12 else ''}
</section>
<section class="banda">
  <div class="ancho seccion">
    <h2 class="titulo-seccion">Explora por tema</h2>
    <div class="temas">{cats}</div>
  </div>
</section>
<section class="ancho seccion compromiso">
  <h2 class="titulo-seccion">Cómo hacemos cada guía</h2>
  <ol class="pasos">
    <li><strong>Probamos antes de escribir.</strong> Cada consejo se comprueba en equipos reales: celulares Android y iPhone, y computadoras con Windows y macOS.</li>
    <li><strong>Explicamos el porqué.</strong> No solo decimos qué botón tocar: contamos para qué sirve, así puedes aplicarlo aunque tu equipo sea distinto.</li>
    <li><strong>Actualizamos.</strong> La tecnología cambia. Revisamos las guías periódicamente y mostramos la fecha de la última revisión.</li>
  </ol>
  <p><a href="sobre-nosotros.html#politica-editorial">Lee nuestra política editorial completa</a>.</p>
</section>
"""
    escribir("index.html", cabeza(CFG["nombre"], CFG["descripcion"], "index.html", pre,
                                  extra=f'<script type="application/ld+json">{jsonld}</script>\n')
             + cuerpo + pie(pre))


def pagina_articulo(a, articulos):
    pre = "../"
    cat_nombre = CATEGORIAS[a["categoria"]][0]
    cuerpo, indice = anclas_e_indice(a["cuerpo"])
    relacionados = [x for x in articulos if x["categoria"] == a["categoria"] and x is not a]
    relacionados += [x for x in articulos if x not in relacionados and x is not a]
    url = f"{DOMINIO}/articulos/{a['slug']}.html"
    jsonld = json.dumps([{
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["titulo"], "description": a["descripcion"],
        "datePublished": a["fecha"], "dateModified": a.get("actualizado", a["fecha"]),
        "author": {"@type": "Person", "name": CFG["autor"], "url": f"{DOMINIO}/sobre-nosotros.html"},
        "publisher": {"@type": "Organization", "name": CFG["nombre"]},
        "mainEntityOfPage": url, "inLanguage": "es",
        **({"image": f"{DOMINIO}/img/{a['imagen_social'] or a['imagen']}"} if a.get("imagen") else {}),
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOMINIO + "/"},
            {"@type": "ListItem", "position": 2, "name": cat_nombre, "item": f"{DOMINIO}/categoria/{a['categoria']}.html"},
            {"@type": "ListItem", "position": 3, "name": a["titulo"], "item": url},
        ]}], ensure_ascii=False)
    actualizado = ""
    if a.get("actualizado") and a["actualizado"] != a["fecha"]:
        actualizado = f' · Actualizado el <time datetime="{a["actualizado"]}">{fecha_larga(a["actualizado"])}</time>'
    toc = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in indice)
    html_art = f"""<div class="ancho articulo-grid">
<article class="articulo">
  <nav class="migas" aria-label="Ruta"><a href="../index.html">Inicio</a> › <a href="../categoria/{a['categoria']}.html">{cat_nombre}</a> › <span>{e(a['titulo'])}</span></nav>
  <h1>{e(a['titulo'])}</h1>
  <p class="entradilla">{e(a['descripcion'])}</p>
  <p class="datos">Por <a href="../sobre-nosotros.html">{e(CFG['autor'])}</a> · Publicado el <time datetime="{a['fecha']}">{fecha_larga(a['fecha'])}</time>{actualizado} · {a['lectura']} min de lectura</p>
  {f'<figure class="portada-art"><img src="../img/{a["imagen"]}" alt="{e(a["imagen_alt"])}" width="1200" height="630" fetchpriority="high"></figure>' if a.get("imagen") else ""}
  <details class="indice" open><summary>En esta guía</summary><ol>{toc}</ol></details>
  <div class="texto">
{cuerpo}
  </div>
  <aside class="autor">
    <strong>Sobre el autor</strong>
    <p>{e(CFG['autor'])} — {e(CFG['autor_bio'])}</p>
    <p>¿Encontraste un error o tienes una duda? <a href="../contacto.html">Escríbenos</a> y revisaremos la guía.</p>
  </aside>
</article>
<aside class="lateral">
  <h2>Sigue leyendo</h2>
  {''.join(tarjeta(x, pre) for x in relacionados[:3])}
</aside>
</div>
"""
    escribir(f"articulos/{a['slug']}.html",
             cabeza(a["titulo"], a["descripcion"], f"articulos/{a['slug']}.html", pre, "article",
                    f'<meta property="article:published_time" content="{a["fecha"]}">\n'
                    f'<script type="application/ld+json">{jsonld}</script>\n',
                    a.get("imagen_social", ""))
             + html_art + pie(pre))


def pagina_categoria(clave, articulos):
    pre = "../"
    nombre, desc = CATEGORIAS[clave]
    lista = [a for a in articulos if a["categoria"] == clave]
    cuerpo = f"""<section class="portada corta"><div class="ancho">
  <nav class="migas" aria-label="Ruta"><a href="../index.html">Inicio</a> › <span>{nombre}</span></nav>
  <h1>{nombre}</h1><p class="intro">{desc}</p>
</div></section>
<section class="ancho seccion"><div class="rejilla">{''.join(tarjeta(a, pre) for a in lista)}</div></section>
"""
    intro = RAIZ / "contenido" / "categorias" / f"{clave}.html"
    if intro.exists():
        cuerpo += f'<section class="ancho estrecho seccion texto sobre-tema">{reemplazar_vars(intro.read_text(encoding="utf-8"))}</section>\n'

    escribir(f"categoria/{clave}.html",
             cabeza(nombre, desc, f"categoria/{clave}.html", pre) + cuerpo + pie(pre))


def pagina_estatica(p):
    pre = ""
    cuerpo, _ = anclas_e_indice(p["cuerpo"])
    html_p = f"""<div class="ancho estrecho">
<article class="articulo">
  <nav class="migas" aria-label="Ruta"><a href="index.html">Inicio</a> › <span>{e(p['titulo'])}</span></nav>
  <h1>{e(p['titulo'])}</h1>
  <div class="texto">
{cuerpo}
  </div>
</article>
</div>
"""
    escribir(f"{p['slug']}.html", cabeza(p["titulo"], p["descripcion"], f"{p['slug']}.html", pre) + html_p + pie(pre))


def pagina_mapa(articulos, paginas):
    pre = ""
    bloques = ""
    for k, (nombre, _) in CATEGORIAS.items():
        items = "".join(f'<li><a href="articulos/{a["slug"]}.html">{e(a["titulo"])}</a></li>'
                        for a in articulos if a["categoria"] == k)
        bloques += f'<h2><a href="categoria/{k}.html">{nombre}</a></h2><ul>{items}</ul>'
    bloques += "<h2>Páginas del sitio</h2><ul>" + "".join(
        f'<li><a href="{s}.html">{t}</a></li>' for s, t in PAGINAS_PIE if s != "mapa-del-sitio") + "</ul>"
    paginas.append({"slug": "mapa-del-sitio", "titulo": "Mapa del sitio",
                    "descripcion": f"Todas las guías y páginas de {CFG['nombre']} en un solo lugar.",
                    "cuerpo": "<p>Aquí encontrarás todas las guías publicadas, ordenadas por tema.</p>" + bloques})


def pagina_404():
    pre = "/"
    cuerpo = """<div class="ancho estrecho"><article class="articulo">
<h1>No encontramos esta página</h1>
<p class="entradilla">Puede que el enlace esté mal escrito o que la guía haya cambiado de dirección.</p>
<p><a class="boton" href="/index.html">Volver al inicio</a> <a class="boton secundario" href="/mapa-del-sitio.html">Ver todas las guías</a></p>
</article></div>
"""
    cab = cabeza("Página no encontrada", "La página que buscas no existe.", "404.html", pre)
    cab = cab.replace("<meta name=\"description\"", "<meta name=\"robots\" content=\"noindex\">\n<meta name=\"description\"", 1)
    escribir("404.html", cab + cuerpo + pie(pre))


def archivos_tecnicos(articulos, paginas):
    urls = [(f"{DOMINIO}/", articulos[0]["fecha"])]
    urls += [(f"{DOMINIO}/articulos/{a['slug']}.html", a.get("actualizado", a["fecha"])) for a in articulos]
    urls += [(f"{DOMINIO}/categoria/{k}.html", None) for k in CATEGORIAS]
    urls += [(f"{DOMINIO}/{p['slug']}.html", None) for p in paginas]
    filas = "".join(
        f"  <url><loc>{u}</loc>{f'<lastmod>{f}</lastmod>' if f else ''}</url>\n" for u, f in urls)
    escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n'
             f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{filas}</urlset>\n')
    escribir("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n")
    escribir(".nojekyll", "")
    if "tudominio.com" not in DOMINIO:
        escribir("CNAME", DOMINIO.split("://", 1)[-1] + "\n")
    if PUB:
        escribir("ads.txt", f"google.com, pub-{PUB}, DIRECT, f08c47fec0942fa0\n")


def comprobar_marcadores():
    avisos = []
    if "tudominio.com" in CFG["dominio"]:
        avisos.append("config.json → 'dominio' sigue siendo el de ejemplo.")
    if "tudominio.com" in CFG["email"]:
        avisos.append("config.json → 'email' sigue siendo el de ejemplo.")
    if CFG["autor"] == "Tu Nombre":
        avisos.append("config.json → 'autor' sigue siendo 'Tu Nombre'.")
    if not PUB:
        avisos.append("config.json → 'adsense_publisher_id' vacío: no se incluye el código de AdSense ni ads.txt (correcto hasta que crees tu cuenta).")
    return avisos


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    SALIDA.mkdir()
    for f in (RAIZ / "recursos").iterdir():
        shutil.copy(f, SALIDA / f.name)
    if IMAGENES.exists():
        shutil.copytree(IMAGENES, SALIDA / "img")

    articulos = [leer_contenido(p) for p in sorted((RAIZ / "contenido/articulos").glob("*.html"))]
    articulos.sort(key=lambda a: a["fecha"], reverse=True)
    for a in articulos:
        if a["categoria"] not in CATEGORIAS:
            sys.exit(f"Categoría desconocida en {a['slug']}: {a['categoria']}")
    paginas = [leer_contenido(p) for p in sorted((RAIZ / "contenido/paginas").glob("*.html"))]
    pagina_mapa(articulos, paginas)

    pagina_inicio(articulos)
    for a in articulos:
        pagina_articulo(a, articulos)
    for k in CATEGORIAS:
        pagina_categoria(k, articulos)
    for p in paginas:
        pagina_estatica(p)
    pagina_404()
    archivos_tecnicos(articulos, paginas)

    palabras = sum(len(re.sub(r"<[^>]+>", " ", a["cuerpo"]).split()) for a in articulos)
    print(f"Listo: {len(articulos)} artículos ({palabras} palabras), {len(paginas)} páginas → {SALIDA}")
    for aviso in comprobar_marcadores():
        print("  AVISO:", aviso)


if __name__ == "__main__":
    main()
