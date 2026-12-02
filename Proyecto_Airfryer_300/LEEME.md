# Proyecto: 300 Recetas para Airfryer (vídeo de ventas 2)

## Contenido
- codigo/engine.py: motor gráfico compartido con el vídeo 1 (vidrio, springs, textos, iconos).
- codigo/render.py: escenas S1-S5 y subtítulos. Animación directamente en tiempo de voz (sin time-warp).
  - `python3 render.py words`: tiempos de cada palabra (genera words.json, que usa audio.py)
  - `SD=stills python3 render.py stills 1.0 5.0`: fotogramas de prueba
  - `python3 render.py video 0 990 a.mp4`: render de un tramo de frames
- codigo/audio.py (+ synth.py): música y efectos sintetizados, sincronizados con words.json
- fuentes/: guion, clips, fotos y voz originales
- finales/: versiones con voz y sin voz, en 9:16 y 4:5 (recorte crop=1080:1350:0:285 del 9:16)

## Voz
Se recorta 1.0 s al inicio y lleva una pausa de 0.4 s antes del CTA (segundo 23.8 del audio original).
Cadena: highpass 80 Hz, afftdn, compresor, loudnorm -15. Música a -26 LUFS con sidechain. Mezcla final -14.3 LUFS.
Los tiempos por palabra salen de los tramos de silencio y de los núcleos silábicos detectados en la voz.

## Estilo
Igual que el vídeo 1: Inter Display, vidrio esmerilado, entradas con spring y desenfoque.
Acentos: naranja #FF9F0A (gancho), verde #30D158 (educación), rojo #FF453A (dolor), naranja #F2700E (CTA, color de marca airfryer).
