"""Extrae el texto estructurado de la Biblia (PDF original de eBible.org) a JSON.

Salida: biblia.json = lista de libros {nombre, test, capitulos:[{n, items:[...]}]}
items: {'t':'h', 'txt'}                       título de sección
       {'t':'v', 'n', 'poe', 'runs':[[texto, estilo]], 'notes':[...]}
estilo: cadena con letras r (rojo), i (cursiva), b (negrita); '\n' en el texto = salto de línea poético,
'\x01k' marca la posición de la nota k de ese versículo.
"""
import pymupdf, json, re, sys, os
from collections import Counter

PDF = os.path.join(os.path.dirname(__file__), '..', 'fuentes', 'Biblia_original.pdf')
OUT = os.path.join(os.path.dirname(__file__), '..', 'salida', 'biblia.json')
RED, NAVY, BLUE = 0xff0000, 0x80, 0xff
MARKS = '*†‡§¶#'

d = pymupdf.open(PDF)
NT_START = 'Mateo'

def kind(s):
    f, sz, col = s['font'], round(s['size'], 1), s['color']
    if sz >= 17: return 'big'
    if sz >= 15: return 'h'
    if sz <= 8.5: return 'hdr'
    if sz <= 9.5: return 'vn' if col == NAVY and 'Italic' not in f and 'Bold' not in f else 'small'
    if 'Italic' in f and col == NAVY: return 'h'
    return 'txt'

def style(s):
    f = s['font']; st = ''
    if s['color'] == RED: st += 'r'
    if 'Italic' in f or 'Itali' in f: st += 'i'
    if 'Bold' in f: st += 'b'
    return st

carry = []
books = []; book = None; chap = None; verse = None
pending_heading = None
mode = None
warn = []
fn_queue = []          # notas de la página pendientes de asignar
marks_page = []        # (verse, idx) en orden de aparición en la página

def new_verse(n, poe):
    global verse
    verse = {'t': 'v', 'n': n, 'poe': poe, 'runs': [], 'notes': []}
    page_verses.append(verse)
    global chap, pending_heading
    if chap is None:
        if book is None:
            warn.append(f'versiculo sin libro {n}'); return
        chap = {'n': 1, 'items': []}; book['capitulos'].append(chap)
        if pending_heading: chap['items'].append(pending_heading); pending_heading = None
    verse['_c'] = chap['n']
    chap['items'].append(verse)

def add_text(txt, st, sep):
    if verse is None: return
    r = verse['runs']
    if sep and r:
        last = r[-1][0]
        if sep == '\n': r.append(['\n', r[-1][1]])
        elif not last.endswith((' ', '\n')): r.append([' ', st])
    if r and r[-1][1] == st: r[-1][0] += txt
    else: r.append([txt, st])

for pn in range(6, len(d)):
    pg = d[pn]
    # línea separadora de notas
    fy = 10000
    for dr in pg.get_drawings():
        rc = dr['rect']
        if rc.height < 2 and 60 < rc.width < 200 and rc.y0 > 300: fy = min(fy, rc.y0)
    lines = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'] != '']
            if not sp: continue
            x0, y0 = l['bbox'][0], l['bbox'][1]
            lines.append((x0, y0, sp))
    hdr = [ln for ln in lines if all(kind(s) == 'hdr' for s in ln[2])]
    m = min((ln[0] for ln in hdr), default=54)
    m = 54 if m < 63 else 72
    body = [ln for ln in lines if ln not in hdr and ln[1] < fy - 2]
    foot = [ln for ln in lines if ln[1] >= fy - 2]
    colx = m + 248
    def col(ln): return 1 if ln[0] >= colx - 20 else 0
    body.sort(key=lambda ln: (col(ln), round(ln[1], 1)))
    # notas al pie de esta página
    notes = []
    for x0, y0, sp in sorted(foot, key=lambda ln: (col(ln), ln[1])):
        t = ''.join(s['text'] for s in sp)
        st = t.lstrip()
        if st and st[0] in MARKS:
            mm = re.match(r'\s*([' + re.escape(MARKS) + r']+)\s*(\d+:\d*(?:-\d+)?)?\s*(.*)', t)
            notes.append({'ref': mm.group(2) or '', 'txt': mm.group(3).strip()})
        elif notes:
            notes[-1]['txt'] += ' ' + st.strip()
    page_marks = []
    page_verses = [verse] if verse is not None else []
    page_heads = []
    prev_y = None
    for x0, y0, sp in body:
        c = col(ln := (x0, y0, sp)); cm = m + (248 if c else 0)
        dx = x0 - cm
        k0 = kind(sp[0])
        ks = [kind(s) for s in sp]
        if 'big' in ks:
            t = ''.join(s['text'] for s in sp).strip()
            if t.isdigit():
                chap = {'n': int(t), 'items': []}
                book['capitulos'].append(chap); verse = None
                if pending_heading:
                    chap['items'].append(pending_heading); pending_heading = None
            else:
                if book and book['nombre'] and not book['capitulos'] and not book.get('_closed'):
                    book['nombre'] += ' ' + t; continue
                book = {'nombre': t, 'capitulos': []}
                books.append(book)
                chap = None; verse = None
                if t == NT_START or (books and books[-1]['nombre'] == NT_START): pass
            continue
        if all(k == 'h' for k in ks if sp[ks.index(k)]['text'].strip()) and k0 == 'h':
            t = ''.join(s['text'] for s in sp).strip()
            t = ''.join(ch for ch in t if ch not in MARKS).strip()
            # título que sigue a otro título en la línea siguiente = continuación
            last = chap['items'][-1] if chap and chap['items'] else pending_heading
            if last is not None and last.get('t') == 'h' and last.get('_open') and prev_y is not None and y0 - prev_y < 22:
                last['txt'] += ' ' + t
            else:
                h = {'t': 'h', 'txt': t, '_open': True, 'lvl': 2 if round(sp[0]['size']) >= 15 else 1, 'notes': []}
                h['_c'] = chap['n'] + (1 if False else 0) if chap else 1
                page_heads.append(h)
                if chap is None: pending_heading = h
                else: chap['items'].append(h)
                if chap is not None and chap['items'] and verse is not None:
                    pass
                verse = verse  # el título no cierra el versículo (el siguiente vn sí)
            prev_y = y0
            continue
        # cerrar títulos abiertos
        if chap and chap['items'] and chap['items'][-1].get('t') == 'h': chap['items'][-1].pop('_open', None)
        prev_y = y0
        first = True
        if k0 == 'vn':
            n = sp[0]['text'].strip()
            poe = dx < 6
            new_verse(n, poe)
            sp = sp[1:]
            sep = None
        else:
            if verse is None:
                warn.append(f'p{pn+1}: texto sin versiculo: {"".join(s["text"] for s in sp)[:40]}'); continue
            if verse['poe']:
                sep = '\n' if dx < 30 else ' '
            else:
                sep = '\n' if 6 < dx < 30 else ' '
        for s in sp:
            t = s['text']; st = style(s)
            if kind(s) == 'vn':   # número de versículo en medio de la línea
                new_verse(t.strip(), False); sep = None; continue
            out = ''
            for ch in t:
                if ch in MARKS:
                    page_marks.append(verse); out += '\x01'
                else: out += ch
            if out:
                add_text(out, st, sep); sep = None
    # asignar notas por referencia capítulo:versículo (las no encontradas esperan a la página siguiente)
    retry = carry; carry = []
    for nt in retry + notes:
        mm = re.match(r'(\d+):(\d*)', nt['ref'])
        if not mm:
            warn.append(f'p{pn+1}: nota sin ref {nt["txt"][:30]}'); continue
        c, v = int(mm.group(1)), mm.group(2)
        tgt = None
        def match(x): return x.get('_c') == c and (x['n'] == v or x['n'].split('-')[0] == v)
        if v:
            tgt = next((x for x in page_verses if match(x)), None)
            if tgt is None and book:
                for ch in book['capitulos']:
                    if ch['n'] == c:
                        tgt = next((x for x in ch['items'] if x['t'] == 'v' and match(x)), None)
        else:
            tgt = next((h for h in page_heads), None)
        if tgt is None:
            if nt in retry: warn.append(f'p{pn+1}: no encuentro {nt["ref"]}')
            else: carry.append(nt)
            continue
        tgt['notes'].append({'ref': nt['ref'], 'txt': nt['txt']})

# limpieza: quitar \x01 sobrantes de marcas dobles, compactar espacios
for b in books:
    for c in b['capitulos']:
        for it in c['items']:
            it.pop('_open', None); it.pop('_c', None)
            if it['t'] != 'v': continue
            runs = []
            for t, st in it['runs']:
                t = re.sub(r'[ \t]+', ' ', t)
                if runs and runs[-1][1] == st: runs[-1][0] += t
                else: runs.append([t, st])
            # ajustar marcas \x01 al número de notas
            nm = sum(t.count('\x01') for t, _ in runs); nn = len(it['notes'])
            if nm > nn:
                extra = nm - nn
                for r in reversed(runs):
                    while extra and '\x01' in r[0]:
                        k = r[0].rfind('\x01'); r[0] = r[0][:k] + r[0][k + 1:]; extra -= 1
            elif nn > nm and runs:
                runs[-1][0] = runs[-1][0].rstrip() + '\x01' * (nn - nm)
            if runs: runs[0][0] = runs[0][0].lstrip()
            if runs: runs[-1][0] = runs[-1][0].rstrip()
            it['runs'] = [r for r in runs if r[0]]

test = 'AT'
for b in books:
    if b['nombre'] == NT_START: test = 'NT'
    b['test'] = test

json.dump(books, open(OUT, 'w'), ensure_ascii=False)
nv = sum(1 for b in books for c in b['capitulos'] for it in c['items'] if it['t'] == 'v')
print(len(books), 'libros', sum(len(b['capitulos']) for b in books), 'capitulos', nv, 'versiculos')
print(len(warn), 'avisos'); print('\n'.join(warn[:40]))
