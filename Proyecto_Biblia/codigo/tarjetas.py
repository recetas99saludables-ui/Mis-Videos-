"""Genera los regalos: 42 fondos de pantalla (1080x1920) y 42 tarjetas cuadradas (1080x1080) con el versículo para llevar."""
import json, os, re, typst
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); SAL = os.path.join(ROOT, 'salida')
G = json.load(open(os.path.join(SAL, 'guia.json')))
RECORTE = {'soledad': 'he aquí, yo estoy', 'aburrimiento': 'yo he venido'}   # empezar la tarjeta en esta frase
def s(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"') + '"'
def texto_tarjeta(e):
    t = ' '.join(v['t'] for v in e['llevar']['v'])
    if e['i'] in RECORTE:
        k = t.index(RECORTE[e['i']]); t = '…' + t[k:]
    return t
EST = open(os.path.join(HERE, 'estilo_guia.typ')).read()
EST = re.sub(r'#set page\(.*?\)\n', '', EST)
cuerpo = [EST, '''
#let tam(t, base) = if t.len() > 170 { base * 0.74 } else if t.len() > 130 { base * 0.84 } else if t.len() > 95 { base * 0.93 } else { base }
#let fondo(t, ref, emo) = page(width: 360pt, height: 640pt, margin: 0pt, footer: none,
  fill: gradient.radial(azul2, azul3, center: (50%, 45%), radius: 95%), {
  place(top + left, dx: 14pt, dy: 14pt, rect(width: 332pt, height: 612pt, stroke: 0.7pt + oro.transparentize(20%)))
  place(center + horizon, dy: 50pt, circle(radius: 150pt, fill: gradient.radial(oro.transparentize(80%), azul2.transparentize(100%))))
  place(center + horizon, dy: 50pt, box(width: 296pt, align(center, {
    cruz(h: 44pt)
    v(12pt)
    text(size: 7.4pt, weight: 700, fill: oro-claro, tracking: 2.2pt, upper("Para cuando sientes · " + emo))
    v(16pt)
    par(leading: 0.48em, justify: false, text(font: titulo, style: "italic", weight: 600, size: tam(t, 27pt), fill: crema, "“" + t + "”"))
    v(14pt)
    adorno(w: 20%, c: oro-claro)
    v(8pt)
    text(size: 9.4pt, weight: 700, fill: oro-claro, tracking: 1.8pt, upper(ref))
  })))
  place(bottom + center, dy: -34pt, text(font: titulo, size: 10pt, style: "italic", fill: oro-claro.transparentize(25%), "Quiero estudiar la Biblia"))
})
#let tarjeta(t, ref, emo) = page(width: 360pt, height: 360pt, margin: 0pt, footer: none, fill: papel, {
  place(top + left, dx: 12pt, dy: 12pt, rect(width: 336pt, height: 336pt, stroke: 0.9pt + oro))
  place(top + left, dx: 17pt, dy: 17pt, rect(width: 326pt, height: 326pt, stroke: 0.3pt + oro.transparentize(30%)))
  place(center + horizon, box(width: 280pt, align(center, {
    text(size: 6.4pt, weight: 700, fill: oro-osc, tracking: 2pt, upper("Para cuando sientes · " + emo))
    v(10pt)
    par(leading: 0.5em, justify: false, text(font: titulo, style: "italic", weight: 600, size: tam(t, 21pt), fill: azul, "“" + t + "”"))
    v(8pt)
    adorno(w: 18%)
    v(4pt)
    text(size: 7.6pt, weight: 700, fill: oro-osc, tracking: 1.4pt, upper(ref))
  })))
  place(bottom + center, dy: -24pt, text(font: titulo, size: 9pt, style: "italic", fill: oro-osc, "Quiero estudiar la Biblia"))
})
''']
EMO = lambda e: re.split(r'[,:]', e['t'])[0]
for k, e in enumerate(G['estados']):
    cuerpo.append(f'#fondo({s(texto_tarjeta(e))}, {s(e["llevar"]["r"])}, {s(EMO(e))})\n')
for e in G['estados']:
    cuerpo.append(f'#tarjeta({s(texto_tarjeta(e))}, {s(e["llevar"]["r"])}, {s(EMO(e))})\n')
src = os.path.join(SAL, 'tarjetas.typ'); open(src, 'w').write(''.join(cuerpo))
pngs = typst.compile(src, font_paths=[os.path.join(ROOT, 'fonts')], root=ROOT, format='png', ppi=216)
n = len(G['estados']); assert len(pngs) == 2 * n, len(pngs)
from PIL import Image; import io
for k, e in enumerate(G['estados']):
    for sub, img in (('fondos_celular', pngs[k]), ('tarjetas', pngs[n + k])):
        im = Image.open(io.BytesIO(img)).convert('RGB')
        im.save(os.path.join(SAL, 'regalos', sub, f'{k + 1:02d}_{e["i"]}.jpg'), quality=88, optimize=True)
print('ok', n, 'fondos y', n, 'tarjetas', Image.open(io.BytesIO(pngs[0])).size, Image.open(io.BytesIO(pngs[n])).size)
