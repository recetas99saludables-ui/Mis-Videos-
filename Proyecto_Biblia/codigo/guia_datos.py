"""Reúne todo el contenido de la guía v2 en salida/guia.json (lo usan el PDF y el chatbot)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rv
from contenido_pasajes import EXTRA, SENCILLO
from contenido_historias import HISTORIAS
from contenido_oracion import ORACION, PASO, LLEVAR
from contenido_acompanar import ACOMPANAR
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'salida')
D = {e['i']: e for e in json.load(open(os.path.join(SAL, 'emociones_original.json')))}
P23 = json.load(open(os.path.join(SAL, 'partes_2_3.json')))

CATEGORIAS = [
    ('Dolor y pérdida', ['duelo', 'muerte', 'nostalgia', 'soledad', 'rechazo', 'enfermedad']),
    ('Relaciones', ['pareja', 'separacion', 'traicion', 'perdon', 'enojo', 'amor', 'celos', 'compasion', 'hijo', 'hijos']),
    ('Cómo me siento por dentro', ['ansiedad', 'miedo', 'desanimo', 'esperanza', 'estres', 'cansancio', 'culpa', 'verguenza',
                                   'envidia', 'orgullo', 'aburrimiento', 'alivio', 'paz']),
    ('Fe y dudas', ['dudas', 'pruebas', 'paciencia', 'injusticia']),
    ('Vida diaria y decisiones', ['dinero', 'decisiones', 'tentacion']),
    ('Celebrar y dar gracias', ['cumple', 'alegria', 'gratitud', 'asombro']),
    ('Levantarme', ['fracaso', 'motivacion']),
]
assert sorted(i for _, L in CATEGORIAS for i in L) == sorted(D)

# palabras clave nuevas para el chatbot (se suman a las 393 originales)
CLAVES_EXTRA = {
    'duelo': ['murio mi', 'se murio', 'perdi a mi', 'extrano a mi', 'velorio', 'funeral', 'ser querido'],
    'enfermedad': ['cancer', 'hospital', 'diagnostico', 'operacion', 'cirugia', 'quimio', 'enfermo', 'enferma'],
    'pareja': ['me dejo', 'me dejaron', 'termine con', 'terminamos', 'mi ex', 'corazon roto', 'ruptura'],
    'separacion': ['divorcio', 'me divorcie', 'me estoy divorciando', 'separados'],
    'ansiedad': ['ataque de panico', 'panico', 'no puedo dormir', 'insomnio', 'nervios', 'angustia'],
    'desanimo': ['depresion', 'deprimido', 'deprimida', 'sin ganas', 'no tengo ganas', 'vacio por dentro'],
    'dinero': ['sin trabajo', 'me despidieron', 'perdi mi trabajo', 'no me alcanza', 'deuda', 'renta', 'alquiler'],
    'hijos': ['mi hijo se fue', 'mi hija', 'adolescente', 'rebelde', 'drogas'],
    'injusticia': ['me pegan', 'me golpea', 'violencia', 'abuso', 'acoso', 'bullying', 'me humillan'],
    'tentacion': ['adiccion', 'alcohol', 'pornografia', 'apuestas', 'vicio', 'recaida'],
    'soledad': ['nadie me quiere', 'no tengo amigos', 'me siento solo', 'me siento sola', 'estoy solo', 'estoy sola'],
    'verguenza': ['me odio', 'no valgo', 'soy feo', 'soy fea', 'nadie me valora', 'inseguro', 'insegura'],
}

def pasaje_original(p):
    return dict(r=p['r'], v=[dict(n=p['s'] + i, t=t) for i, t in enumerate(p['v'])], nuevo=False)

def pasaje_nuevo(ref):
    lib, c, a, vs = rv.texto(ref)
    return dict(r=ref, v=[dict(n=a + i, t=t) for i, t in enumerate(vs)], nuevo=True)

estados = []
for cat, ids in CATEGORIAS:
    for i in ids:
        e = D[i]
        ps = [pasaje_original(p) for p in e['p']] + [pasaje_nuevo(r) for r in EXTRA.get(i, [])]
        for p in ps:
            p['s'] = SENCILLO[p['r']]
        rel = [x for x in ids if x != i][:4]
        # versículo para llevar: se toma del pasaje que lo contiene (mismo texto que en la guía)
        lib, c, a, z = rv.parse(LLEVAR[i])
        src = next(p for p in ps if rv.parse(p['r'])[:2] == (lib, c) and rv.parse(p['r'])[2] <= a and rv.parse(p['r'])[3] >= z)
        llevar = dict(r=LLEVAR[i], v=[v for v in src['v'] if a <= v['n'] <= z])
        estados.append(dict(i=i, t=e['t'], cat=cat, f=e['f'], k=e['k'] + CLAVES_EXTRA.get(i, []), p=ps,
                            h=HISTORIAS.get(i, []), e=e['e'], rel=rel, o=ORACION[i], paso=PASO[i], llevar=llevar))

for f in P23['fichas']:
    f['empezar'] = re.sub(r'\s+\d+\s+Volver al índice.*$', '', f['empezar']).strip()
    if f['libro'] == 'Cantar de los Cantares': f['libro'] = 'Cantares'

acomp = []
for x in ACOMPANAR:
    lib, c, a, z = rv.parse(x['regalo'])
    src = next((p for e in estados for p in e['p'] if rv.parse(p['r'])[:2] == (lib, c) and rv.parse(p['r'])[2] <= a and rv.parse(p['r'])[3] >= z), None)
    vs = [v for v in src['v'] if a <= v['n'] <= z] if src else [dict(n=a + k, t=t) for k, t in enumerate(rv.texto(x['regalo'])[3])]
    acomp.append(dict(x, regalo=dict(r=x['regalo'], v=vs)))
json.dump(dict(categorias=[c for c, _ in CATEGORIAS], estados=estados, partes=P23, acompanar=acomp), open(os.path.join(SAL, 'guia.json'), 'w'),
          ensure_ascii=False, indent=1)
print(len(estados), 'estados,', sum(len(e['p']) for e in estados), 'pasajes,', sum(len(e['h']) for e in estados), 'historias,',
      sum(len(e['k']) for e in estados), 'palabras clave; mínimo de pasajes por estado:', min(len(e['p']) for e in estados))
