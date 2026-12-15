# Mis-Videos — instrucciones para Claude

Responde siempre en español. Lee `perfil-creador.md` antes de cualquier trabajo: manda sobre todo lo demás. La Parte 1 es para reels y ventas; la Parte 2, solo para editor-video y planificador-video.

## Flujo de trabajo: secuencial y con autorización
1. **espia-competencia** (skill `espia-competencia-infoproductos`): analiza la competencia y propone ganchos e ideas.
2. **arquitecto-oferta** (skill `arquitecto-oferta-hotmart`): diseña la oferta en Hotmart (promesa, precio, bonus, garantía, order bump, upsell).
3. **guionista-reels** (skill `guionista-reels-infoproductos`): escribe el guion a partir de las ideas y la oferta aprobadas.
4. **editor-promo** (skill `video-promo-motion`): monta el vídeo con el guion aprobado.

Reglas:
- Un paso cada vez, en este orden. Nunca lances varios agentes a la vez.
- Antes de cada paso, explica qué vas a hacer y espera autorización.
- Al acabar cada paso, enseña el resultado y pide aprobación antes de seguir.
- Pide permiso siempre antes de renderizar, borrar archivos o subir cambios a GitHub.
