"""Paquete para Hotmart: libro interactivo en UN solo archivo HTML (funciona sin internet) + PDF + regalos + instrucciones.

Salida: salida/hotmart/Quiero_estudiar_la_Biblia.zip
"""
import base64, json, os, re, shutil, zipfile
import typst

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
LIB = os.path.join(ROOT, 'libro_interactivo'); SAL = os.path.join(ROOT, 'salida'); OUT = os.path.join(SAL, 'hotmart')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)

def b64(path, mime): return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

# ---- 1. libro interactivo en un solo archivo
html = open(os.path.join(LIB, 'index.html')).read()
html = html.replace('<meta charset="utf-8">\n', '')
# fuentes incrustadas en lugar de Google Fonts (funciona sin internet)
html = re.sub(r'<link rel="preconnect"[^>]*>\n', '', html)
html = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n', '', html)
F = os.path.join(ROOT, 'fonts', 'web')
caras = [('Nunito Sans', 'normal', w, f'nunito-sans-latin-{w}-normal.woff2') for w in (400, 600, 700)] + \
        [('Crimson Pro', st, w, f'crimson-pro-latin-{w}-{st}.woff2') for w in (400, 600) for st in ('normal', 'italic')] + \
        [('Cormorant Garamond', st, 600, f'cormorant-garamond-latin-600-{st}.woff2') for st in ('normal', 'italic')]
ff = ''.join(f"@font-face{{font-family:'{n}';font-style:{st};font-weight:{w};font-display:swap;src:url({b64(os.path.join(F, f), 'font/woff2')}) format('woff2')}}\n"
             for n, st, w, f in caras)
html = html.replace('<style>\n', '<style>\n' + ff, 1)
datos = open(os.path.join(LIB, 'libro.json')).read()
imgs = {}
for sub in ('fondos', 'tarjetas'):
    for f in sorted(os.listdir(os.path.join(LIB, 'regalos', sub))):
        imgs[f'regalos/{sub}/{f}'] = b64(os.path.join(LIB, 'regalos', sub, f), 'image/jpeg')
seguro = lambda t: t.replace('</', '<\\/')
incrustado = '<script>\nwindow.__DATOS = ' + seguro(datos) + ';\nwindow.__IMGS = ' + seguro(json.dumps(imgs)) + ';\n</script>\n'
html = html.replace('<script>\n{', incrustado + '<script>\n{', 1)
doc = ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       '<meta name="theme-color" content="#1B2A4A">\n')
# separar cabecera (title, style) del cuerpo
k = html.index('</style>') + len('</style>')
doc += html[:k] + '\n</head>\n<body>\n' + html[k:] + '\n</body>\n</html>\n'
libro = os.path.join(OUT, 'Libro_interactivo_Quiero_estudiar_la_Biblia.html')
open(libro, 'w').write(doc)

# ---- 2. instrucciones para el comprador (PDF de una página)
est = open(os.path.join(HERE, 'estilo_guia.typ')).read()
instr = est + '''
#set page(footer: none)
#titulo-pag("Gracias por tu compra", "Cómo abrir tu libro")
Tu compra incluye tres partes. Puedes usar las que prefieras:
#v(6pt)
#paso(1, "El libro interactivo (Libro_interactivo….html)", [Ábrelo con #text(weight: 600, fill: azul, "Chrome, Safari o Edge"). Escribe cómo te sientes, escucha los versículos y las oraciones con el botón ▶ y guarda los fondos para tu celular. Funciona #text(weight: 600, fill: azul, "sin internet").])
#v(4pt)
#block(inset: (left: 30pt), text(size: 10pt)[
  - #text(weight: 600, "En computadora:") doble clic sobre el archivo.
  - #text(weight: 600, "En Android:") descárgalo y ábrelo con Chrome (desde «Descargas», toca el archivo y elige Chrome).
  - #text(weight: 600, "En iPhone:") guárdalo en «Archivos», tócalo y, si solo ves el texto, usa Compartir → «Abrir en Safari». Si prefieres, usa el PDF.
  - Para tenerlo como una app, ábrelo en el navegador y elige «Añadir a pantalla de inicio».])
#v(4pt)
#paso(2, "La guía en PDF", [Ábrela con cualquier lector de PDF. Toca una emoción en el índice para saltar directo a sus versículos; «Volver al índice» te regresa.])
#v(4pt)
#paso(3, "Tus regalos", [En la carpeta «Regalos» están los 42 fondos de pantalla y las 42 tarjetas. Pon de fondo el de lo que sientes hoy y comparte las tarjetas por WhatsApp.])
#v(12pt)
#block(width: 100%, inset: 11pt, radius: 4pt, fill: marfil, stroke: (left: 2pt + vino), text(size: 9.6pt, fill: gris)[
  Este libro acompaña; no sustituye la ayuda de un profesional. Si estás en peligro o piensas en hacerte daño, abre la sección «Ayuda inmediata» y llama ya.])
#v(1fr)
#align(center, text(font: titulo, style: "italic", size: 14pt, fill: oro-osc, "Que cada página te acerque más a Él."))
'''
src = os.path.join(SAL, 'instrucciones.typ'); open(src, 'w').write(instr)
pdf_instr = typst.compile(src, font_paths=[os.path.join(ROOT, 'fonts')], root=ROOT)

# ---- 3. ZIP para Hotmart
zpath = os.path.join(OUT, 'Quiero_estudiar_la_Biblia.zip')
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('Quiero estudiar la Biblia/LEEME - Cómo abrir tu libro.pdf', pdf_instr)
    z.write(libro, 'Quiero estudiar la Biblia/Libro_interactivo_Quiero_estudiar_la_Biblia.html')
    z.write(os.path.join(SAL, 'Quiero_estudiar_la_Biblia_v2.pdf'), 'Quiero estudiar la Biblia/Quiero estudiar la Biblia - Guía.pdf')
    for sub, nom in (('fondos_celular', 'Fondos para el celular'), ('tarjetas', 'Tarjetas para compartir')):
        for f in sorted(os.listdir(os.path.join(SAL, 'regalos', sub))):
            z.write(os.path.join(SAL, 'regalos', sub, f), f'Quiero estudiar la Biblia/Regalos/{nom}/{f}')
open(os.path.join(OUT, 'LEEME - Cómo abrir tu libro.pdf'), 'wb').write(pdf_instr)
mb = lambda p: f'{os.path.getsize(p) / 1e6:.1f} MB'
print('libro html', mb(libro), '| zip', mb(zpath))
