# Proyecto: Recetas Saludables para Congelar (video promo)

## Contenido
- codigo/render.py: motor de render (Python + OpenCV + PIL). Escenas S1-S7, motion graphics, subtitulos palabra a palabra, time-warp a la voz.
  - `python3 render.py stills 1.0 5.0`: fotogramas de prueba
  - `python3 render.py video 0 510 a.mp4`: render de un tramo (frames). VARIANT=45 para la maqueta 4:5 (luego crop=1080:1350:0:285)
  - `python3 render.py anchors`: exporta anchors.json (mapa tiempo voz a tiempo de animacion)
- codigo/audio2.py: musica y efectos sintetizados, sincronizados con anchors.json
- fuentes/: videos, fotos, guion y voz originales
- finales/: versiones entregadas (sin voz y con voz, 9:16 y 4:5)

## Mezcla de voz
La voz se recorta 1.0 s al inicio y lleva una pausa de 1.3 s despues de "se queda" (segundo 23.35 del audio original).
Cadena: highpass 80 Hz, afftdn, compresor, loudnorm -15 LUFS. Musica a -26 LUFS con sidechain (ducking) y mezcla final cerca de -14.6 LUFS.

## Estilo
Inter Display. Vidrio esmerilado (glassmorphism), entradas con spring y desenfoque. Acentos: naranja #FF9F0A (gancho), verde #30D158 (educacion), rojo #FF453A (dolor), verde #1E9E45 (CTA).
Zonas seguras 9:16: subtitulos en y=1390-1450, elementos superiores desde y=300.
