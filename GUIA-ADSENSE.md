# Guía para publicar tu sitio y conseguir la aprobación de AdSense

Este sitio ya cumple los requisitos técnicos y de contenido que Google revisa. Algunos pasos solo los puedes hacer tú: comprar el dominio, subir el sitio y crear tu cuenta. Síguelos en orden.

> **Importante:** nadie puede garantizar la aprobación. Google decide caso por caso. Este sitio cubre todo lo que está en tus manos. Lo que más aumenta tus posibilidades es **personalizar el contenido con tu experiencia real** y **seguir publicando** guías nuevas.

---

## 1. Personaliza tus datos (5 minutos)

Abre `config.json` y cambia:

| Campo | Qué poner |
|---|---|
| `nombre` | El nombre de tu sitio (puedes dejar "TecnoClaro" o elegir otro) |
| `dominio` | Tu dominio real, p. ej. `https://www.misitio.com` |
| `email` | Un correo real que revises, idealmente del propio dominio (`contacto@misitio.com`) |
| `autor` | Tu nombre real |
| `autor_bio` | 1–2 frases verdaderas sobre ti |
| `pais` | Tu país |
| `adsense_publisher_id` | **Déjalo vacío por ahora**. Lo rellenarás en el paso 5 |

Después ejecuta:

```bash
python3 build.py
```

Esto regenera la carpeta `docs/`, que es la que se publica en internet. El script te avisa si queda algún dato de ejemplo.

**Personaliza también** `contenido/paginas/sobre-nosotros.html` con tu historia real. Google valora ver a una persona real detrás del sitio (lo que llama E-E-A-T: experiencia, conocimiento, autoridad y confianza).

## 2. Compra un dominio propio

- AdSense pide que el sitio esté en un dominio que controles. Un dominio propio (`.com`, `.co`, `.net`, etc.) es lo más recomendable.
- Puedes comprarlo en Cloudflare, Namecheap, Porkbun, GoDaddy o un registrador local. Cuesta unos 10–15 USD al año.
- **No uses** subdominios gratuitos tipo `misitio.netlify.app` para solicitar AdSense.

## 3. Publica el sitio (gratis)

Es un sitio estático: no necesitas un hosting de pago. Opciones gratuitas con HTTPS incluido:

- **Cloudflare Pages** (recomendado): crea un proyecto, elige "Upload assets" y sube el contenido de `docs/`. Luego añade tu dominio en *Custom domains*.
- **Netlify**: arrastra la carpeta `docs/` a app.netlify.com/drop y conecta tu dominio.
- **GitHub Pages** (el proyecto ya está en tu repositorio): en GitHub ve a *Settings → Pages*, en *Source* elige "Deploy from a branch", rama `main` y carpeta `/docs`, y guarda. En *Custom domain* escribe tu dominio. Cuando pongas tu dominio en `config.json`, `build.py` genera solo el archivo `CNAME`.

Comprueba que:
- `https://tudominio.com` carga (con candado HTTPS).
- `https://tudominio.com/robots.txt` y `/sitemap.xml` se ven.
- El sitio carga rápido en el celular.

## 4. Indexa el sitio en Google (antes de solicitar AdSense)

1. Entra en **Google Search Console** (search.google.com/search-console) y añade tu dominio.
2. Verifica la propiedad (registro DNS o etiqueta HTML).
3. En *Sitemaps*, envía `sitemap.xml`.
4. Espera a que las páginas aparezcan como indexadas. Suele tardar de unos días a unas semanas.

Mientras esperas, **escribe más artículos** (ver sección 8). Llegar a 20–30 guías de calidad antes de solicitar AdSense aumenta mucho las probabilidades. No es una regla oficial, pero es lo que la experiencia de muchos editores recomienda.

## 5. Crea tu cuenta de AdSense y conecta el sitio

1. Ve a **adsense.google.com** y regístrate con tu cuenta de Google. Debes tener **18 años o más**.
2. Añade tu sitio y completa tus datos de pago **con tu nombre y dirección reales** (Google te enviará un PIN por correo postal más adelante).
3. AdSense te mostrará tu ID de editor, con formato `ca-pub-1234567890123456`.
4. Pon ese ID en `config.json` → `adsense_publisher_id` y ejecuta `python3 build.py` de nuevo. Automáticamente:
   - se añade el **código de AdSense** en el `<head>` de todas las páginas,
   - se añade la **meta etiqueta** `google-adsense-account` (otro método de verificación),
   - se crea el archivo **ads.txt** con la línea `google.com, pub-XXXX, DIRECT, f08c47fec0942fa0`.
5. Sube de nuevo la carpeta `docs/` a tu hosting.
6. En AdSense, marca la casilla de que pegaste el código y haz clic en **Solicitar revisión**.

La revisión suele tardar desde unos días hasta 2–4 semanas. **No quites el código** mientras esperas.

## 6. Configura el consentimiento de cookies (obligatorio para Europa)

Desde 2024, Google exige una **CMP certificada** para mostrar anuncios a visitantes del Espacio Económico Europeo, Reino Unido y Suiza.

La forma más sencilla y gratuita:
1. En AdSense, ve a **Privacidad y mensajes** → **Reglamentos europeos**.
2. Crea el mensaje, vincúlalo a tu sitio, enlaza tu política de privacidad (`/politica-de-privacidad.html`) y publícalo.

No necesitas añadir código extra: funciona con el mismo código de AdSense. La política de privacidad del sitio ya menciona este mensaje.

## 7. Qué revisa Google y cómo lo cumple este sitio

| Requisito | Estado en este sitio |
|---|---|
| Contenido original y útil | ✅ 12 guías originales de ~1.000–1.250 palabras cada una (≈12.700 palabras) |
| Política de privacidad con mención a cookies de Google, proveedores externos y opción de inhabilitar (adssettings.google.com, aboutads.info) | ✅ `politica-de-privacidad.html` |
| Páginas de confianza: Sobre nosotros, Contacto | ✅ Con política editorial y correo visible |
| Términos, Política de cookies y Aviso legal | ✅ |
| Navegación clara (menú, categorías, migas de pan, mapa del sitio) | ✅ |
| Sin enlaces rotos ni páginas vacías o "en construcción" | ✅ Comprobado automáticamente |
| Diseño adaptable al celular y carga rápida | ✅ Sin JavaScript, CSS ligero |
| HTTPS | ✅ Lo da el hosting (paso 3) |
| sitemap.xml y robots.txt (sin bloquear a Google) | ✅ |
| ads.txt | ✅ Se genera al poner tu ID |
| Datos estructurados (Article, BreadcrumbList), meta descripciones, canonical | ✅ |
| Imagen destacada original en cada artículo, con texto alternativo e imagen para redes (og:image) | ✅ |
| Contenido conforme a las políticas (sin contenido adulto, violento, engañoso, con derechos de autor ajenos, etc.) | ✅ Temática segura: tecnología práctica |
| CMP para Europa | ⚠️ Lo activas tú en AdSense (paso 6) |

## 8. Cómo añadir artículos nuevos

1. Crea un archivo en `contenido/articulos/`, por ejemplo `13-mi-nueva-guia.html` (el número solo sirve para ordenarlos; la URL será `/articulos/mi-nueva-guia.html`).
2. Usa este formato:

```html
titulo: Título de la guía
descripcion: Resumen de 1–2 frases (aparece en Google y en las tarjetas).
categoria: seguridad
fecha: 2027-01-10
lectura: 7
---
<p>Introducción...</p>
<h2>Primer apartado</h2>
<p>...</p>
```

   Categorías válidas: `seguridad`, `celulares`, `computadoras`, `internet`, `productividad`. Si añades `actualizado: AAAA-MM-DD`, se mostrará la fecha de revisión.
3. Ejecuta `python3 build.py` y sube `docs/` de nuevo. El índice, las categorías, el mapa del sitio y el sitemap se actualizan solos.

### Imágenes de las entradas

Cada guía tiene una ilustración original en `contenido/imagenes/`. Hay dos versiones de cada una:
- **`.svg`**: la que se muestra en el sitio (ligera y nítida).
- **`.png`** de 1200×630: la que usan Google y las redes sociales al compartir.

Para un artículo nuevo:
1. Guarda la imagen en `contenido/imagenes/` con el **mismo nombre que el artículo**, sin el número: para `13-mi-nueva-guia.html` sería `mi-nueva-guia.jpg`. Usa preferiblemente 1200×630 px y menos de 200 KB. Si tiene otro nombre, indícalo en la cabecera con `imagen: archivo.jpg`.
2. Añade una descripción para Google y para personas con discapacidad visual: `imagen_alt: Descripción de lo que se ve en la imagen`.
3. Ejecuta `python3 build.py`.

**Usa solo imágenes propias o con licencia libre.** Sirven tus propias fotos o capturas de pantalla, o bancos gratuitos como Unsplash, Pexels o Pixabay. Copiar imágenes de Google Imágenes puede infringir derechos de autor y es motivo de rechazo en AdSense.

Ideas de próximos artículos: cómo detectar apps espía en el celular, cómo configurar el control parental, cómo elegir un plan de internet, cómo pasar los datos a un celular nuevo, cómo escanear documentos con el celular, cómo usar la nube gratis, cómo cuidar la privacidad en redes sociales, cómo saber si te hackearon una cuenta...

**Consejo:** añade tu experiencia personal ("lo probé en mi Samsung y...", capturas de pantalla propias, fotos reales). Es lo que distingue el contenido valioso del genérico.

## 9. Errores que provocan rechazo o suspensión (evítalos)

- ❌ Copiar o reescribir artículos de otros sitios.
- ❌ Solicitar con pocas páginas o páginas vacías.
- ❌ Hacer clic en tus propios anuncios o pedir a otros que lo hagan (suspensión permanente).
- ❌ Comprar tráfico o usar bots.
- ❌ Poner frases como "haz clic en los anuncios" o colocar anuncios engañosos.
- ❌ Sitio caído o muy lento durante la revisión.
- ❌ Datos falsos en la cuenta de AdSense (nombre o dirección).

## 10. Si te rechazan

AdSense indica el motivo. Los más habituales:

- **"Contenido de poco valor"** → añade más artículos, hazlos más completos y personales, mejora la página "Sobre nosotros" y espera a tener algo de tráfico orgánico. Vuelve a solicitar tras 2–4 semanas.
- **"Sitio no disponible"** → comprueba que el dominio carga con y sin `www`, que el código de AdSense sigue en el `<head>` y que no bloqueas a Google en `robots.txt`.
- **"Infracciones de las políticas"** → revisa que no haya contenido o enlaces problemáticos.

Corrige y vuelve a solicitar desde la sección **Sitios** de AdSense. No hay límite de solicitudes.
