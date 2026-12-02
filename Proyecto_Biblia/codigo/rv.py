"""Acceso a la Reina-Valera 1909 (scrollmapper SpaRV.json, dominio público)."""
import json, os, re, unicodedata
_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fuentes', 'rv1909', 'SpaRV.json')
LIBROS = ['Génesis','Éxodo','Levítico','Números','Deuteronomio','Josué','Jueces','Rut','1 Samuel','2 Samuel','1 Reyes','2 Reyes',
 '1 Crónicas','2 Crónicas','Esdras','Nehemías','Ester','Job','Salmos','Proverbios','Eclesiastés','Cantares','Isaías','Jeremías',
 'Lamentaciones','Ezequiel','Daniel','Oseas','Joel','Amós','Abdías','Jonás','Miqueas','Nahúm','Habacuc','Sofonías','Hageo',
 'Zacarías','Malaquías','Mateo','Marcos','Lucas','Juan','Hechos','Romanos','1 Corintios','2 Corintios','Gálatas','Efesios',
 'Filipenses','Colosenses','1 Tesalonicenses','2 Tesalonicenses','1 Timoteo','2 Timoteo','Tito','Filemón','Hebreos','Santiago',
 '1 Pedro','2 Pedro','1 Juan','2 Juan','3 Juan','Judas','Apocalipsis']
_raw = json.load(open(_D))['books']
assert len(_raw) == 66
BIB = {LIBROS[i]: {c['chapter']: {v['verse']: v['text'] for v in c['verses']} for c in b['chapters']} for i, b in enumerate(_raw)}
def _n(s): return unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()
_ALIAS = {_n(x): x for x in LIBROS}
_ALIAS.update({'salmo': 'Salmos', 'cantar de los cantares': 'Cantares'})
def parse(ref):
    """'Salmo 23:1-6' -> ('Salmos', 23, 1, 6)"""
    m = re.match(r'^(.*?)\s+(\d+):(\d+)(?:-(\d+))?$', ref.strip())
    lib = _ALIAS[_n(m.group(1))]
    return lib, int(m.group(2)), int(m.group(3)), int(m.group(4) or m.group(3))
def texto(ref):
    lib, c, a, b = parse(ref)
    vs = [BIB[lib][c][v].strip() for v in range(a, b + 1)]
    # la fuente pone en mayúsculas la primera palabra del capítulo ("EN el principio")
    if a == 1:
        vs[0] = re.sub(r'^([A-ZÁÉÍÓÚÑ]{2,})', lambda m: m.group(1)[0] + m.group(1)[1:].lower(), vs[0])
    return lib, c, a, vs
