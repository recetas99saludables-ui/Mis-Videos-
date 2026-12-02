"""Prepara las dos webs para subir a Netlify (o cualquier hosting):
  salida/web/landing/  -> página de venta (pública)
  salida/web/libro/    -> libro interactivo para compradores (código de acceso, sin indexar en Google)
y la vista previa de la landing (landing/index.html).

Uso: python3 preparar_web.py [CODIGO_DE_ACCESO]
"""
import json, os, re, shutil, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
SAL = os.path.join(ROOT, 'salida', 'web'); LAND = os.path.join(ROOT, 'landing'); LIB = os.path.join(ROOT, 'libro_interactivo')
CODIGO = (sys.argv[1] if len(sys.argv) > 1 else 'FE42').strip().upper()

def djb2(s):
    h = 5381
    for ch in s: h = ((h * 33) ^ ord(ch)) & 0xFFFFFFFF
    return h

def documento(cuerpo, extra_head=''):
    cuerpo = cuerpo.replace('<meta charset="utf-8">\n', '')
    k = cuerpo.index('</style>') + len('</style>')
    return ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<meta name="theme-color" content="#1B2A4A">\n<style>[hidden]{display:none!important}</style>\n' + extra_head + cuerpo[:k] + '\n</head>\n<body>\n' + cuerpo[k:] + '\n</body>\n</html>\n')

shutil.rmtree(SAL, ignore_errors=True)
# ---------------- landing
demo = open(os.path.join(LAND, 'demo.json')).read().replace('</', '<\\/')
land = open(os.path.join(LAND, 'plantilla.html')).read().replace('__DEMO__', demo)
open(os.path.join(LAND, 'index.html'), 'w').write(land)          # vista previa
dl = os.path.join(SAL, 'landing'); shutil.copytree(os.path.join(LAND, 'img'), os.path.join(dl, 'img'))
og = ('<meta property="og:title" content="Quiero estudiar la Biblia">\n'
      '<meta property="og:description" content="Escribe cómo te sientes y encuentra la palabra de Dios para tu momento: versículos explicados, historias de la Biblia, oración y audio.">\n'
      '<meta property="og:image" content="img/01_duelo.jpg">\n')
open(os.path.join(dl, 'index.html'), 'w').write(documento(land, og))

# ---------------- libro (compradores)
d = os.path.join(SAL, 'libro'); shutil.copytree(os.path.join(LIB, 'regalos'), os.path.join(d, 'regalos'))
shutil.copy(os.path.join(LIB, 'libro.json'), d)
libro = open(os.path.join(LIB, 'index.html')).read()
puerta = '''<div id="puerta" hidden style="position:fixed;inset:0;z-index:50;display:grid;place-items:center;padding:24px;background:radial-gradient(120% 90% at 50% 0%,#24375E,#111B31);color:#FBF6EA">
<form id="pf" style="display:block;max-width:380px;width:100%;text-align:center">
<svg viewBox="0 0 16 26" style="width:20px;height:32px;margin:0 auto 14px;display:block"><rect x="6.3" width="3.4" height="26" rx=".7" fill="#E2C98C"/><rect y="6.5" width="16" height="3.4" rx=".7" fill="#E2C98C"/></svg>
<h1 style="font:600 34px/1.1 'Cormorant Garamond',Georgia,serif;margin:0 0 8px">Bienvenido a tu libro</h1>
<p style="color:#E6DCC6;margin:0 0 18px">Escribe el código de acceso que recibiste en tu correo de compra.</p>
<input id="pc" type="text" autocomplete="off" autocapitalize="characters" aria-label="Código de acceso" style="width:100%;font:700 20px 'Nunito Sans',sans-serif;text-align:center;letter-spacing:.12em;padding:14px;border-radius:14px;border:1.5px solid #E2C98C;background:#FFFCF5;color:#1B2A4A">
<button type="submit" style="width:100%;margin-top:10px;font:800 17px 'Nunito Sans',sans-serif;background:#E2C98C;color:#1B2A4A;border:0;border-radius:14px;min-height:52px;cursor:pointer">Entrar</button>
<p id="pe" hidden style="color:#F0A3AE;margin:12px 0 0;font:600 15px 'Nunito Sans',sans-serif">Ese código no es correcto. Revisa tu correo de compra.</p>
</form></div>
<div id="inapp" hidden style="background:#8C1D2C;color:#fff;font:600 14px/1.4 'Nunito Sans',sans-serif;padding:10px 16px;text-align:center">Para escuchar el audio, abre este libro en Chrome o Safari: toca ⋯ y elige «Abrir en el navegador».</div>
<script>
{
const H = ''' + str(djb2(CODIGO)) + ''';
const h = s => { let x = 5381; for (const c of s) x = (Math.imul(x, 33) ^ c.charCodeAt(0)) >>> 0; return x; };
const ok = () => { try { return localStorage.getItem('acceso-libro') === String(H); } catch (e) { return false; } };
const p = document.getElementById('puerta');
if (!ok()) { p.hidden = false; setTimeout(() => document.getElementById('pc').focus(), 50); }
document.getElementById('pf').addEventListener('submit', ev => { ev.preventDefault();
  const v = document.getElementById('pc').value.trim().toUpperCase();
  if (h(v) === H) { try { localStorage.setItem('acceso-libro', String(H)); } catch (e) {} p.hidden = true; }
  else document.getElementById('pe').hidden = false; });
if (/Instagram|FBAN|FBAV|WhatsApp|Line\\/|TikTok|Messenger/i.test(navigator.userAgent)) document.getElementById('inapp').hidden = false;
}
</script>
'''
libro = libro.replace('<header class="top">', puerta + '<header class="top">', 1)
robots = '<meta name="robots" content="noindex, nofollow">\n'
open(os.path.join(d, 'index.html'), 'w').write(documento(libro, robots))
open(os.path.join(d, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
open(os.path.join(d, '_headers'), 'w').write('/*\n  X-Robots-Tag: noindex, nofollow\n')

# ---------------- zips para subir arrastrando
for nombre in ('landing', 'libro'):
    zp = os.path.join(SAL, f'{nombre}.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        base = os.path.join(SAL, nombre)
        for r, _, fs in os.walk(base):
            for f in fs:
                z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), base))
    print(nombre, f'{os.path.getsize(zp) / 1e6:.1f} MB')
print('código de acceso:', CODIGO)
