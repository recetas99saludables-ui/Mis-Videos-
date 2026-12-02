# Versión 2 (2 dic 2026)

## Cambios frente a la v1
- Subtítulos en una sola franja (y=1440) con placa de vidrio que crece palabra a palabra; palabras clave en pastilla de color con texto blanco.
- "Hay una forma mejor.": transición del brillo rojo a un fondo verde animado; "mejor." resaltado.
- CTA: fondo de malla animado (crema, verde, melocotón) en lugar de la foto desenfocada.
- Final más corto (32,8 s en vez de 34 s): el libro se acerca despacio y el botón tiene un halo que late.
- Corrección de color común (curva S suave y calidez) en todos los clips de cocina.
- Efectos de sonido de recursos/sfx (notificación, impacto, whoosh, pop, tic, clic, éxito).

## Cómo regenerar
- `python3 codigo/render_v2.py anchors` genera anchors_v2.json
- `python3 codigo/audio_v2.py` (desde codigo/) genera bed_v2.wav
- `python3 codigo/render_v2.py video 0 984 a.mp4` (VARIANT=45 para 4:5 y luego crop=1080:1350:0:285)
- Voz: recorte de 1,0 s, pausa de 1,3 s en el segundo 22,35, highpass 80, afftdn, compresor y loudnorm -15. Música a -26 LUFS con sidechain.
- Versión sin voz: bed_v2.wav normalizado a -15 LUFS.

## Pendiente
- El clip de video_1 (segundos 6–10) lleva la marca de agua @minhacarinha.
