"""Genera biblia.typ (Typst) a partir de biblia.json + preambulo.json y compila el PDF.

Uso:  python3 maquetar.py            -> salida/Biblia_Palabra_de_Dios_para_ti.pdf (completa)
      python3 maquetar.py muestra    -> salida/muestra.pdf (portada, preliminares y algunos libros)
"""
import json, re, os, sys, time
import typst

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
SAL = os.path.join(ROOT, 'salida')
B = json.load(open(os.path.join(SAL, 'biblia.json')))
PRE = json.load(open(os.path.join(SAL, 'preambulo.json')))
MUESTRA = len(sys.argv) > 1 and sys.argv[1] == 'muestra'

# ---------------------------------------------------------------- texto -> código Typst
def s(t):
    """cadena Typst segura"""
    return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ') + '"'

DIV = ['EL-SHADDAY', 'EL-OLAM', 'ELOHIM', 'ADONAY', 'YAVÉ', 'YAVE', 'ELYÓN', 'ELYON', 'ADÓN', 'ELOHA', 'ELOAH',
       'ELAH', 'SHADDAY', 'YIREH', 'NISSI', 'ELA', 'EL', 'YA']
DIV_RE = re.compile(r'(?<![A-Za-zÁÉÍÓÚÑáéíóúñ])(' + '|'.join(re.escape(x) for x in DIV) + r')(?![A-Za-zÁÉÍÓÚÑáéíóúñ])')

def fix(t):
    t = t.replace('ʼ', '’')   # apóstrofo tipográfico (solo cambia el glifo)
    t = re.sub(r'(ELYÓ|ADÓ)n\b', lambda m: m.group(1) + 'N', t)
    return t

def inline(t, notes_iter):
    """texto plano con nombres divinos y marcas de nota -> lista de trozos Typst"""
    out = []
    for part in re.split('(\x01)', fix(t)):
        if part == '\x01':
            nt = next(notes_iter, None)
            if nt: out.append('#footnote[' + ('#strong(' + s(nt['ref'].replace(':', '.')) + ') ' if nt['ref'] else '') + '#' + s(nt['txt']) + ']')
            continue
        pos = 0
        for m in DIV_RE.finditer(part):
            if m.start() > pos: out.append('#' + s(part[pos:m.start()]))
            out.append('#sc(' + s(m.group(1)) + ')')
            pos = m.end()
        if pos < len(part): out.append('#' + s(part[pos:]))
    return ''.join(out)

def runs_code(runs, notes):
    it = iter(notes); out = []
    for t, st in runs:
        c = inline(t, it)
        if not c: continue
        if 'i' in st: c = '#emph[' + c + ']'
        if 'b' in st: c = '#strong[' + c + ']'
        if 'r' in st: c = '#jw[' + c + ']'
        out.append(c)
    return ''.join(out)

def split_lines(runs):
    """divide runs por '\n' (líneas poéticas)"""
    lines = [[]]
    for t, st in runs:
        parts = t.split('\n')
        for k, p in enumerate(parts):
            if k: lines.append([])
            if p.strip() or p: lines[-1].append([p, st])
    out = []
    for ln in lines:
        if ln: ln[0][0] = ln[0][0].lstrip()
        if ln: ln[-1][0] = ln[-1][0].rstrip()
        ln = [r for r in ln if r[0]]
        if ln: out.append(ln)
    return out

def verse_code(v):
    runs = [list(r) for r in v['runs']]
    # marcadores [[ ]] de pasajes ausentes en manuscritos antiguos
    if runs and runs[-1][0].rstrip().endswith('[['):
        runs[-1][0] = runs[-1][0].rstrip()[:-2].rstrip()
    if runs and runs[0][0].startswith(']]'):
        runs[0][0] = '[[ ]]' + runs[0][0][2:]
    if not runs or not any(r[0].strip() for r in runs):
        return ''
    n = v['n']
    notes = v['notes']
    if v['poe']:
        lines = split_lines(runs)
        it_notes = notes; out = []
        # distribuir notas en orden por las líneas
        k = 0
        for i, ln in enumerate(lines):
            cnt = sum(r[0].count('\x01') for r in ln)
            out.append('[' + runs_code(ln, it_notes[k:k + cnt]) + ']'); k += cnt
        return f'#P({s(n)}, ({",".join(out)},))\n'
    # prosa: los saltos de párrafo internos se convierten en espacio
    for r in runs: r[0] = r[0].replace('\n', ' ')
    return f'#V({s(n)})[{runs_code(runs, notes)}]\n'

# ---------------------------------------------------------------- documento
out = []
out.append(open(os.path.join(HERE, 'estilo.typ')).read())

# portada, preliminares
j316 = next(v for b in B if b['nombre'] == 'Juan' for c in b['capitulos'] if c['n'] == 3 for v in c['items'] if v['t'] == 'v' and v['n'] == '16')
cita = runs_code([[t.replace('\x01', ''), st.replace('r', '')] for t, st in j316['runs']], [])
out.append('#portada()\n#portadilla()\n#derechos()\n#bienvenida([' + cita + '])\n#indice()\n')
# preámbulo
pre = []; started = False
for p in PRE:
    if p['k'] == 'h' and p['t'] == 'Preámbulo': started = True; continue
    if not started: continue
    if p['k'] == 's':
        if pre and pre[-1][0] == 's' and not pre[-1][1].endswith('.'): pre[-1][1] += ' ' + p['t']
        else: pre.append(['s', p['t']])
    else: pre.append(['p', fix(p['t'].replace('’', 'ʼ'))])
out.append('#preambulo[\n')
for k, t in pre:
    if k == 's': out.append(f'#presub({s(t)})\n')
    else: out.append(f'#prepar[{inline(t, iter([]))}]\n')
out.append(']\n')

sel = B
if MUESTRA:
    keep = {'Génesis', 'Salmos', 'Juan', 'Apocalipsis'}
    sel = [b for b in B if b['nombre'] in keep]

cur_test = None
for bi, b in enumerate(B):
    if b not in sel: continue
    if b['test'] != cur_test:
        cur_test = b['test']
        out.append(f'#testamento({s(cur_test)})\n')
    nm = b['nombre']
    def incluido(c):
        if not MUESTRA: return True
        return not ((nm == 'Génesis' and c > 3) or (nm == 'Salmos' and not 21 <= c <= 24) or
                    (nm == 'Juan' and c > 3) or (nm == 'Apocalipsis' and c < 21))
    caps = [c['n'] for c in b['capitulos'] if incluido(c['n'])]
    out.append(f'#libro({bi}, {s(nm)}, {s(b["test"])}, ({",".join(str(c) for c in caps)},))\n')
    for c in b['capitulos']:
        if not incluido(c['n']): continue
        out.append(f'#cap({bi}, {s(nm)}, {c["n"]})\n')
        items = c['items']
        # Juan 8: el original omite 8:1-11 (solo deja [[ ]]); se reproduce igual
        if nm == 'Juan' and c['n'] == 8 and items and not any(it['t'] == 'v' and it['n'].startswith('1') and len(it['n']) <= 4 and it['n'] in ('1', '1-11') for it in items):
            items = [{'t': 'v', 'n': '1-11', 'poe': False, 'runs': [['[[ ]]\x01', '']],
                      'notes': [{'ref': '8:1-11', 'txt': 'Estos versículos no se hallan en los manuscritos más antiguos y confiables.'}]}] + items
        for it in items:
            if it['t'] == 'h':
                nts = iter(it.get('notes', []))
                txt = inline(it['txt'], nts) + ''.join('#footnote[#' + s(n['txt']) + ']' for n in nts)
                out.append(f'#sec({it.get("lvl", 1)})[{txt}]\n')
            else:
                out.append(verse_code(it))
    out.append('#finlibro()\n')

src = ''.join(out)
name = 'muestra' if MUESTRA else 'Biblia_Palabra_de_Dios_para_ti'
typ = os.path.join(SAL, name + '.typ')
open(typ, 'w').write(src)
t0 = time.time()
pdf = typst.compile(typ, font_paths=[os.path.join(ROOT, 'fonts')], root=ROOT)
open(os.path.join(SAL, name + '.pdf'), 'wb').write(pdf)
print(name + '.pdf', f'{len(pdf) / 1e6:.1f} MB', f'{time.time() - t0:.0f} s')
