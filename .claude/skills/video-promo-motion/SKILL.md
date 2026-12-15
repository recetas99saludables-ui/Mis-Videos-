---
name: "video-promo-motion"
description: "Editar un video promocional vertical a partir de un guion, clips, fotos y voz en off, con motion graphics estilo Apple y subtítulos palabra por palabra."
---

# Video promocional con motion graphics estilo Apple

Flujo para convertir guion + clips + fotos (+ voz en off) en un Reel/TikTok premium. Se repite para cada tema nuevo.

## 1. Revisar el material
- Leer el guion (.docx con python-docx). Identificar bloques: Gancho, Educación, Dolor, CTA, con sus segundos.
- ffprobe de cada clip. Hojas de contacto con marca de tiempo: `-vf fps=2,scale=135:-1,drawtext=...pts...,tile=7x4`. Ojo: verificar tiempos exactos con `-ss X -frames:v 1`, porque la hoja puede ir desfasada ~1 s.
- Buscar marcas de agua, logos o texto de terceros en los clips y avisar al usuario.
- Si hay voz: `silencedetect=n=-35dB:d=0.18` para sacar los tramos de habla y asignar cada frase del guion a un tramo.

## 2. Plan de escenas (1080x1920, 30 fps)
- Gancho: clip oscurecido + motion graphic que dramatice el problema (p. ej. notificaciones iOS apiladas) + palabra final grande con spring.
- Educación: pantalla clara (#F5F5F7) con tipografía animada (palabra tachada y palabra clave con degradado). Luego el video sale de una tarjeta redondeada que se expande. Clips y fotos con Ken Burns, cada uno con una tarjeta de vidrio (píldora que cambia de texto, calendario L-D con checks, anillo de progreso).
- Dolor: fondo oscuro con brillo rojo y grano. Tarjetas que se apilan y un contador que sube. Frase puente antes del CTA.
- CTA: mockup del producto en 3D (warpPerspective) flotando, chips con contador, botón "Link en mi bio" con brillo y animación de toque.

## 3. Motor de render (Python + OpenCV + PIL, sin moviepy)
- Elementos RGBA premultiplicados en float32. `place()` con warpAffine (posición subpíxel, escala, rotación, desenfoque, opacidad).
- `glass()`: región desenfocada a 1/4 de resolución + tinte + máscara redondeada + sombra + borde 2 px.
- Curvas: easeOutExpo/Quint, easeInOutCubic y un spring amortiguado (periodo ~0.6 s, damping ~0.75). Cada entrada combina opacidad, desplazamiento en Y, escala de 0.9 a 1 y desenfoque de 8-16 a 0.
- Transiciones dentro del render: zoom con desenfoque y fundido, o tarjeta que se expande.
- Fuente Inter Display (Bold/ExtraBold para titulares, SemiBold para la interfaz).
- Render en 2 procesos en paralelo (mitades de los frames) por pipe a ffmpeg: libx264 veryfast crf 17, archivo .part y renombrar al terminar. Unir con concat -c copy.
- Antes del render completo: fotogramas de prueba en los momentos más cargados, revisados en hojas de contacto.

## 4. Subtítulos palabra por palabra
- Grupos de hasta 3 palabras o unos 16-19 caracteres, cortando en la puntuación.
- Cada palabra entra con desenfoque, subida y escala; la palabra que se lee hace una leve pulsación. Las palabras clave van en el color de acento del bloque (naranja, verde, rojo, verde oscuro).
- El grupo anterior sale 0.1 s antes de que empiece el siguiente, para que no se solapen.
- Ocultarlos donde la tipografía grande ya dice el texto.
- Zona segura en 9:16: subtítulos en y≈1390-1450, nada importante por encima de y=200 ni en la columna derecha x>940 entre y=880 y y=1500.

## 5. Sincronizar con la voz en off
- Recortar el silencio inicial. Si hace falta, insertar una pausa antes del CTA para la frase puente.
- Tiempos de cada palabra repartidos por sílabas dentro de cada tramo de habla.
- Time-warp: anclas a nivel de frase (inicio y fin) entre el tiempo de la voz y el tiempo de la animación, filtradas para que sean estrictamente crecientes y suavizadas. Las animaciones se renderizan en el tiempo de animación; los subtítulos, en el tiempo de la voz. Mezclar fotogramas vecinos en los clips para evitar tirones.

## 6. Audio
- Música sintetizada con numpy/scipy por secciones: drone tenso (gancho), acordes cálidos con arpegio y bombo suave (educación), drone menor con latido (dolor), progresión alegre (CTA).
- Efectos en cada evento visual: whoosh en las transiciones, avisos de notificación, ticks en los checks, clic en el botón.
- Voz: highpass 80, afftdn, compresor, loudnorm -15. Música a -26 LUFS con sidechaincompress (ducking). amix y alimiter; resultado cerca de -14.5 LUFS.

## 7. Entregables
- 9:16 para Reels, TikTok, Shorts e Historias.
- 4:5 para el feed: misma composición con los elementos superiores más abajo (TOP=450) y recorte `crop=1080:1350:0:285`.
- Avisar al usuario de cualquier texto añadido que no esté en el guion y de los tiempos estimados de los subtítulos.