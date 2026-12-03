"""Genera la guía «Quiero estudiar la Biblia» v2 (PDF interactivo) a partir de salida/guia.json."""
import json, os, re, time, sys
import typst

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
SAL = os.path.join(ROOT, 'salida')
G = json.load(open(os.path.join(SAL, 'guia.json')))
CHATBOT = 'https://quiero-estudiar-la-biblia-libro.netlify.app'

def s(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"') + '"'
def T(t): return '#' + s(t)

E = G['estados']; byid = {e['i']: e for e in E}
LIBROS = [f['libro'] for f in G['partes']['fichas']]
n_pas = sum(len(e['p']) for e in E); n_his = sum(len(e['h']) for e in E)

def enlaza_libros(texto):
    """'Salmos y Juan.' -> enlaces a las fichas de la Parte 2"""
    alias = {'Salmo': 'Salmos', 'Cantar de los Cantares': 'Cantares'}
    pat = re.compile(r'\b(' + '|'.join(sorted([re.escape(x) for x in LIBROS + list(alias)], key=len, reverse=True)) + r')\b')
    out = []; pos = 0
    for m in pat.finditer(texto):
        out.append(T(texto[pos:m.start()]))
        lib = alias.get(m.group(1), m.group(1))
        out.append(f'#link(label("l-{lib}"))[#underline(stroke: 0.5pt + oro-claro, offset: 2pt, {s(m.group(1))})]')
        pos = m.end()
    out.append(T(texto[pos:]))
    return ''.join(out)

o = [open(os.path.join(HERE, 'estilo_guia.typ')).read()]
o.append(f'#portada({len(E)}, {n_pas}, {n_his})\n')

# --- Cómo usar
o.append('''#titulo-pag("Antes de empezar", "Cómo usar este libro")
La Biblia es larga, y por eso mucha gente nunca empieza. Este libro hace dos cosas: te encuentra donde estás y te lleva más lejos.
#v(6pt)
#paso(1, "Busca cómo te sientes.", [Escríbelo en la página siguiente o ve al #link(<indice>)[#underline("índice")] y toca la emoción: saltarás directo a sus pasajes.])
#v(4pt)
#paso(2, "Lee con calma.", [Cada estado trae de 4 a 8 pasajes. Debajo de cada uno, #text(weight: 600, fill: azul, "En palabras sencillas") te explica qué quiere decir.])
#v(4pt)
#paso(3, "Estudia más a fondo.", [En #text(weight: 600, fill: azul, "Lo que vivieron en la Biblia") conocerás a personas que pasaron por lo mismo que tú, y qué aprendemos de ellas.])
#v(4pt)
#paso(4, "Ora y da un paso.", [Cada estado termina con #text(weight: 600, fill: azul, "una oración para hoy"), #text(weight: 600, fill: azul, "un paso práctico") y #text(weight: 600, fill: azul, "el versículo para llevar contigo").])
#v(4pt)
#paso(5, "Sigue leyendo.", [Al final de cada estado verás #text(weight: 600, fill: azul, "Quiero estudiar más"): toca el libro y la Parte 2 te lo explica en un minuto.])
#v(10pt)
#block(width: 100%, inset: 11pt, radius: 4pt, fill: marfil, stroke: (left: 2pt + vino), text(size: 9.6pt, fill: gris)[
  Este libro acompaña. No sustituye la ayuda de un profesional de la salud mental, un médico o un abogado. Si estás en peligro o piensas en hacerte daño, ve a #link(<ayuda>)[#text(fill: vino, weight: 600, "Ayuda inmediata")] y llama ya.])
''')
# --- ¿Cómo te sientes hoy?
o.append(f'''#pagebreak()
#titulo-pag("Tu momento", "¿Cómo te sientes hoy?")
Escribe aquí con tus palabras lo que estás viviendo. Es solo para ti.
#v(4pt)
#rect(width: 100%, height: 2.3in, radius: 5pt, stroke: 0.8pt + oro, fill: rgb("#FFFFFF"))
Después, toca tu estado en el #link(<indice>)[#underline("índice")] para ver los pasajes.
#v(14pt)
#block(width: 100%, inset: 14pt, radius: 6pt, fill: azul, grid(columns: (1.15in, 1fr), column-gutter: 14pt, align: horizon,
  box(fill: white, inset: 5pt, radius: 3pt, image("qr_chatbot.svg", width: 100%)),
  {{
    set text(fill: crema)
    text(font: titulo, size: 17pt, weight: 600, fill: oro-claro, "Ábrelo en tu celular y escúchalo")
    v(-4pt)
    [Escanea el código o abre el #link({s(CHATBOT)})[#underline("libro interactivo")]. Escribes lo que sientes y te muestra los versículos #text(weight: 600, fill: oro-claro, "con audio"), las historias, la oración y tus fondos para el celular.]
  }}))
''')
# --- Índice
o.append('#pagebreak()\n#metadata("indice") <indice>\n#titulo-pag("Toca lo que sientes", "Índice por emoción")\n')
for cat in G['categorias']:
    ids = [e for e in E if e['cat'] == cat]
    o.append(f'#block(above: 1em, below: 0.4em, sticky: true, etiqueta({s(cat)}, c: azul, tr: 1.6pt, s: 8pt))\n')
    o.append('#grid(columns: (1fr, 1fr), column-gutter: 6pt, row-gutter: 5pt, ' + ', '.join(f'chip({s(e["i"])}, {s(e["t"])})' for e in ids) + ')\n')
o.append('''#v(12pt)
#grid(columns: (1fr, 1fr, 1fr), column-gutter: 6pt, row-gutter: 6pt,
  link(<acompanar>, box(width: 100%, inset: 8pt, radius: 5pt, fill: vino, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "PARA OTROS") \\ Cómo acompañar])),
  link(<regalos>, box(width: 100%, inset: 8pt, radius: 5pt, fill: vino, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "REGALOS") \\ Tarjetas y fondos])),
  link(<ayuda>, box(width: 100%, inset: 8pt, radius: 5pt, fill: vino, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "AYUDA") \\ Ayuda inmediata])),
  link(<parte2>, box(width: 100%, inset: 8pt, radius: 5pt, fill: azul, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "PARTE 2") \\ La Biblia en 5 minutos])),
  link(<parte3>, box(width: 100%, inset: 8pt, radius: 5pt, fill: azul, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "PARTE 3") \\ Plan de 7 días])),
  link(<glosario>, box(width: 100%, inset: 8pt, radius: 5pt, fill: azul, text(size: 9pt, fill: crema)[#text(fill: oro-claro, weight: 700, "AYUDA") \\ Palabras antiguas])))
''')
# --- Glosario
GLOS = [('á, é, ó', 'a, e, o (antes se acentuaban)'), ('fué, dió', 'fue, dio'), ('vosotros, os', 'ustedes'), ('vuestro', 'de ustedes, su'),
        ('Jehová', 'el nombre propio de Dios'), ('caridad', 'amor'), ('empero, mas', 'pero'), ('presto', 'pronto, rápido'),
        ('congojarse', 'angustiarse, preocuparse'), ('aparejar', 'preparar'), ('hase, hame', 'se ha, me ha'), ('misericordia', 'amor compasivo que perdona'),
        ('contrito', 'arrepentido, con el corazón roto'), ('cayado', 'bastón del pastor'), ('tribulación', 'sufrimiento, dificultad'),
        ('flaqueza', 'debilidad'), ('airarse', 'enojarse'), ('ensalzar', 'levantar, honrar'), ('gloriarse', 'sentirse orgulloso de algo'),
        ('justo', 'persona recta, que hace lo correcto'), ('gentiles', 'los que no eran judíos'), ('sazón', 'momento oportuno'),
        ('endechar', 'llorar, lamentarse'), ('allegar', 'juntar'), ('enseñorearse', 'dominar, controlar'), ('menester', 'necesario'),
        ('Selah', 'pausa en un canto: una invitación a detenerse y pensar')]
o.append('#pagebreak()\n#metadata("g") <glosario>\n#titulo-pag("Para leer sin trabarte", "Palabras antiguas", sub: "La Reina-Valera 1909 usa un español de hace más de cien años. Con esta lista la entenderás sin problema.")\n')
o.append('#set par(spacing: 0.4em)\n#grid(columns: (1.35in, 1fr), row-gutter: 6.2pt, column-gutter: 10pt, ' +
         ', '.join(f'text(weight: 600, fill: azul, {s(a)}), text(size: 10.4pt, {s(b)})' for a, b in GLOS) + ')\n#set par(spacing: 0.75em)\n')

# --- Parte 1
o.append('''#page(footer: none, fill: gradient.radial(azul2, azul3, center: (50%, 42%), radius: 85%), margin: 0.6in, {
  place(center + horizon, rect(width: 100% + 0.3in, height: 100% + 0.3in, stroke: 0.6pt + oro))
  align(center + horizon, {
    adorno(w: 22%, c: oro-claro)
    v(14pt)
    etiqueta("Parte 1", c: oro-claro, tr: 3.5pt, s: 9pt)
    v(4pt)
    text(font: titulo, size: 36pt, weight: 600, fill: crema, "La Biblia según lo que siento")
    v(8pt)
    text(font: titulo, style: "italic", size: 13.5pt, fill: oro-claro, "Versículos para hoy · En palabras sencillas · Lo que vivieron en la Biblia")
    v(14pt)
    adorno(w: 22%, c: oro-claro)
  })
})
''')
for e in E:
    o.append(f'#emocion({s(e["i"])}, {s(e["cat"])}, {s(e["t"])}, {s(e["f"])})\n')
    o.append('#seccion("Versículos para hoy")\n')
    for p in e['p']:
        if len(p['v']) == 1: cuerpo = T(p['v'][0]['t'])
        else: cuerpo = ' '.join(f'#vnum({v["n"]}){T(v["t"])}' for v in p['v'])
        o.append(f'#pasaje({s(p["r"])}, [{cuerpo}], {s(p["s"])})\n')
    if e['h']:
        o.append('#seccion("Lo que vivieron en la Biblia", sub: "Estudio profundo: personas que pasaron por lo mismo que tú")\n')
        for h in e['h']:
            o.append(f'#historia({s(h["t"])}, {s(h["r"])}, {s(h["h"])}, {s(h["a"])})\n')
    o.append('#seccion("Para hoy", sub: "Ora, da un paso y lleva la Palabra contigo")\n')
    o.append(f'#oracion({s(e["o"])})\n#paso-hoy({s(e["paso"])})\n')
    k = E.index(e) + 1
    o.append(f'#llevar("regalos/tarjetas/{k:02d}_{e["i"]}.jpg", {s(e["llevar"]["r"])})\n')
    rel = ', '.join(f'({s(x)}, {s(byid[x]["t"])})' for x in e['rel'])
    o.append(f'#cierre([{enlaza_libros(e["e"])}], ({rel}{"," if len(e["rel"]) == 1 else ""}))\n')

# --- Cómo acompañar
o.append('#pagebreak()\n#metadata("ac") <acompanar>\n#titulo-pag("Para consolar a otros", "Cómo acompañar a alguien", sub: "Qué decir, qué evitar y qué versículo regalar a quien está sufriendo")\n')
o.append('#text(size: 10.6pt)[No necesitas tener todas las respuestas. Jesús lloró con sus amigos antes de decir nada (Juan 11:35). Escuchar, quedarte y ayudar en lo concreto vale más que cualquier discurso.]\n')
for x in G['acompanar']:
    vtxt = ' '.join(v['t'] for v in x['regalo']['v'])
    o.append(f'#acompanar({s(x["t"])}, {s(x["intro"])}, ({",".join(s(d) for d in x["decir"])},), ({",".join(s(d) for d in x["evitar"])},), {s(x["hacer"])}, {s(x["regalo"]["r"])}, {s(vtxt)}, {s(x["estado"])}, {s(byid[x["estado"]]["t"])})\n')
# --- Regalos
o.append('#pagebreak()\n#metadata("rg") <regalos>\n#titulo-pag("Tus regalos", "Tarjetas y fondos para el celular", sub: "Un versículo para cada estado del corazón, listo para guardar y compartir")\n')
o.append('Con este libro recibes #text(weight: 600, fill: azul)[42 fondos de pantalla] para tu celular y #text(weight: 600, fill: azul)[42 tarjetas] para compartir por WhatsApp o en tus estados, una por cada emoción. Elige la de lo que sientes hoy y ponla de fondo: cada vez que mires el teléfono, recordarás la promesa de Dios.\n#v(6pt)\n')
o.append('#grid(columns: (1fr,) * 7, column-gutter: 4pt, row-gutter: 4pt, ' + ', '.join(
    f'link(label("e-{e["i"]}"), box(radius: 2pt, clip: true, image("regalos/tarjetas/{k + 1:02d}_{e["i"]}.jpg", width: 100%)))' for k, e in enumerate(E)) + ')\n')
o.append('#v(4pt)\n#text(size: 9pt, fill: gris)[Toca una tarjeta para ir a su emoción. Los archivos en alta calidad vienen en la carpeta «Regalos» y en el libro interactivo.]\n')

# --- Parte 2
P = G['partes']
o.append('#pagebreak()\n#metadata("p2") <parte2>\n#titulo-pag("Parte 2", "La Biblia en 5 minutos")\n')
o.append(T(P['intro']) + '\n#v(4pt)\n')
for k, f in enumerate(P['fichas']):
    if f['libro'] == 'Mateo':
        o.append('#block(above: 1.2em, below: 0.4em, sticky: true, etiqueta("Nuevo Testamento", c: azul, s: 8.5pt))\n')
    if k == 0:
        o.append('#block(above: 1em, below: 0.4em, sticky: true, etiqueta("Antiguo Testamento", c: azul, s: 8.5pt))\n')
    o.append(f'#ficha({s(f["libro"])}, {s(f["trata"])}, {s(f["mensaje"])}, {s(f["empezar"])})\n')
# --- Parte 3
o.append('#pagebreak()\n#metadata("p3") <parte3>\n#titulo-pag("Parte 3", "Plan de 7 días para empezar")\n')
o.append(T(P['plan_intro']) + '\n#v(8pt)\n')
for d, l in P['plan']:
    o.append(f'#dia({s(d)}, {s(l)})\n')
o.append('''#v(16pt)
#block(width: 100%, inset: 12pt, radius: 5pt, fill: marfil, stroke: (left: 2pt + oro), {
  text(font: titulo, size: 15pt, weight: 600, fill: azul, "Después de los 7 días")
  v(-4pt)
  text(size: 10.4pt)[Vuelve al #link(<indice>)[#underline("índice")] cada vez que lo necesites, o elige un libro de la #link(<parte2>)[#underline("Parte 2")] y léelo empezando por los capítulos que te sugerimos.]
})
''')
# --- Ayuda inmediata
LINEAS = [('México', 'Línea de la Vida: 800 911 2000'), ('Argentina', '135 (CABA y GBA) o 0800 345 1435'),
          ('Colombia', '106 (Bogotá) o 192, opción 4'), ('Chile', '*4141'), ('Perú', '113, opción 5'), ('España', '024'),
          ('Estados Unidos', '988 (también en español)'), ('Cualquier país', 'el número de emergencias local, como el 911')]
o.append('#pagebreak()\n#metadata("a") <ayuda>\n#titulo-pag("No estás solo", "Ayuda inmediata")\n')
o.append('''Si estás en peligro o piensas en hacerte daño, llama ahora. Si puedes, avisa a alguien cercano para que se quede contigo. Pedir ayuda es un acto de valentía.
#v(6pt)
#block(width: 100%, inset: 12pt, radius: 5pt, fill: crema, stroke: 0.6pt + vino,
  grid(columns: (1.3in, 1fr), row-gutter: 7pt, ''' + ', '.join(f'text(weight: 600, fill: azul, {s(a)}), text({s(b)})' for a, b in LINEAS) + '''))
#text(size: 8.6pt, fill: gris)[Los números pueden cambiar: si uno no responde, busca la línea de prevención del suicidio de tu país o llama a emergencias.]
#v(14pt)
#link(label("e-esperanza"))[#underline("Pasajes para cuando no hay esperanza")] #h(10pt) #link(label("e-desanimo"))[#underline("Desánimo y tristeza profunda")]
#v(1fr)
#line(length: 100%, stroke: 0.4pt + oro)
#text(size: 8.6pt, fill: gris)[*Notas sobre el texto.* Texto bíblico: Reina-Valera 1909, de dominio público. Se conserva su ortografía original (por eso aparece «á» o «fué») y algunas formas antiguas. Las frases de acompañamiento, las explicaciones «En palabras sencillas», las historias de «Lo que vivieron en la Biblia», las fichas de los libros, el diseño y la portada son obra original de este libro.]
''')

src = ''.join(o)
open(os.path.join(SAL, 'guia.typ'), 'w').write(src)
t0 = time.time()
pdf = typst.compile(os.path.join(SAL, 'guia.typ'), font_paths=[os.path.join(ROOT, 'fonts')], root=ROOT)
out = os.path.join(SAL, 'Quiero_estudiar_la_Biblia_v2.pdf')
open(out, 'wb').write(pdf)
print(os.path.basename(out), f'{len(pdf) / 1e6:.1f} MB', f'{time.time() - t0:.0f} s')
