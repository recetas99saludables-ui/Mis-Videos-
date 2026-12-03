# Proyecto Biblia

## 1. Quiero estudiar la Biblia (guía por emociones) — producto principal
- `salida/Quiero_estudiar_la_Biblia_v2.pdf`: guía interactiva (135 págs.). 42 emociones, 180 pasajes (Reina-Valera 1909),
  «En palabras sencillas», 68 historias («Lo que vivieron en la Biblia»), oración, paso práctico y versículo para llevar;
  Cómo acompañar a alguien, regalos, La Biblia en 5 minutos, plan de 7 días, palabras antiguas y ayuda inmediata.
- `libro_interactivo/`: libro web (buscador por emoción, audio con la voz del celular, regalos). Publicado en
  https://quiero-estudiar-la-biblia-libro.netlify.app (Netlify, sitio público; el QR y el enlace de la guía apuntan aquí). Enlace de compra: constante `COMPRA` en index.html.
- `salida/regalos/`: 42 fondos de celular (1080×1920) y 42 tarjetas (1080×1080).
- Regenerar: `python3 codigo/guia_datos.py` → `python3 codigo/tarjetas.py` → `python3 codigo/guia.py`.
  Contenido editable en `codigo/contenido_*.py`. Texto bíblico: `fuentes/rv1909/SpaRV.json` (dominio público).
- Original del cliente: `fuentes/original_emociones/`.

## 2. Biblia completa «Palabra de Dios para ti» (BLT) rediseñada
- `salida/Biblia_Palabra_de_Dios_para_ti.pdf` (1.102 págs., 6×9", índice interactivo, 1.257 marcadores).
- Regenerar: `python3 codigo/extraer.py` → `python3 codigo/maquetar.py`. Licencia del texto: CC BY-SA 4.0 (ver página de derechos).

Requisitos: `pip install pymupdf typst qrcode fonttools brotli`. Fuentes en `fonts/` (Crimson Pro, Cormorant Garamond).
