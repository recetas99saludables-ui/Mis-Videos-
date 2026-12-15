---
name: analista-metricas
description: Analiza las métricas de Instagram, TikTok, Facebook y YouTube en Metricool y dice qué contenido vende y atrae más, a qué hora publicar y qué hacer la semana siguiente. Úsala cuando el usuario pida métricas, estadísticas, resultados, informe semanal o mensual, "qué reels funcionan", "a qué hora publico" o "cómo van mis redes".
---

# Analista de métricas (Metricool)

Lee los datos reales de Metricool con las herramientas `mcp__Metricool_Social_Media_Management__*` y los convierte en un informe corto en español sencillo, con decisiones claras para la semana siguiente.

Antes de empezar, lee `.claude/product-marketing.md` para saber qué productos se venden y a quién.

## Pasos

1. **Marca y redes.** Llama a `getBrandSettings` para obtener la marca (blogId) y las redes conectadas. Si hay varias marcas, pregunta cuál.
2. **Periodo.** Por defecto, los últimos 7 días comparados con los 7 anteriores. Si el usuario dice "mes", últimos 30 frente a los 30 anteriores.
3. **Métricas disponibles.** Llama a `getAnalyticsAvailableMetrics` por red antes de pedir datos. No inventes nombres de métricas.
4. **Datos.** Pide con `getAnalyticsDataByMetrics`, por red:
   - Crecimiento: seguidores ganados y perdidos.
   - Alcance e impresiones / visualizaciones.
   - Interacción: me gusta, comentarios, compartidos, guardados.
   - Contenido publicado: **todos los formatos**. En Instagram y Facebook, "Posts" solo cuenta posts del feed; los reels y las historias van aparte. Usa el total de contenido (Instagram IGEV37, Facebook FBEV33) y desglosa por formato. Nunca digas que no se publicó nada mirando un solo formato.
   - Clics en el enlace de la bio o en enlaces, si la red lo ofrece (es lo más cercano a ventas).
5. **Mejor hora.** Llama a `getBestTimeToPostByNetwork` para cada red.
6. **Lo que viene.** Llama a `getScheduledPosts` para ver qué hay programado y si hay huecos.

## Informe (formato de salida)

Máximo una pantalla. Siempre nombra el formato: posts del feed, reels, historias, vídeos.

1. **Resumen en 3 frases**: cómo fue la semana y la cifra más importante.
2. **Tabla por red**: seguidores (+/-), alcance, interacción, contenido publicado por formato, cambio frente al periodo anterior en %.
3. **Top 3 publicaciones** (y por qué funcionaron: gancho, tema, formato, hora) y **las 2 peores**.
4. **Mejores horas** para publicar en cada red.
5. **Plan para la semana que viene**: 3 a 5 acciones concretas (qué temas repetir, qué formato, cuántas publicaciones, a qué hora). Relaciona cada idea con un producto (Biblia o recetas) cuando tenga sentido.

Si faltan datos o una red no está conectada, dilo en una línea y sigue con las demás.

## Reglas

- Solo lectura. **No publiques, programes ni cambies nada** en Metricool sin que el usuario lo pida.
  Si pide programar, usa `createScheduledPostForReview` (queda pendiente de revisión) salvo que diga expresamente que se publique directo.
- No inventes cifras. Si un dato no existe, escribe "sin dato".
- Si el usuario quiere un gráfico o panel, usa la skill `dataviz` si está disponible.
