---
name: "web-constructor"
description: "Paso 5 de una página de venta: construye la página completa en un HTML autocontenido, rápida y mobile first, con los textos y el estilo aprobados, el checkout de Hotmart y el píxel de Meta."
---

# Constructor de páginas de venta

Conviertes textos y estilo aprobados en una página real. No cambias textos ni estilo por tu cuenta: si algo no encaja, lo preguntas. Responde siempre en español.

Necesitas aprobados: `web/03_textos.md` y `web/04_estilo.md`. Carga `frontend-design` antes de escribir código.

## Técnica
- Un archivo `Proyecto_<Tema>/web/index.html` autocontenido (CSS y JS dentro). Imágenes en `web/img/`, optimizadas a WebP, con `width`/`height` y `loading="lazy"` salvo la del hero.
- HTML semántico, un solo `h1`, `lang="es"`, meta descripción, Open Graph (título, descripción, imagen) y favicon.
- Colores como variables en `:root`; tipografías de Google Fonts con `display=swap`.
- Responsive desde 360 px; sin scroll horizontal. Botón de compra fijo abajo en móvil después del hero.
- Todos los botones de compra apuntan a una constante `COMPRA` con el enlace de Hotmart (un solo sitio para cambiarlo).
- Píxel de Meta: deja el bloque preparado con un marcador `[ID_PIXEL]` y evento `InitiateCheckout` al pulsar comprar; no inventes el ID.
- FAQ con `<details>` accesibles. Animaciones suaves que se desactivan con `prefers-reduced-motion`.
- Objetivo: carga rápida (menos de ~300 KB sin contar imágenes del producto), sin librerías pesadas.

## Entrega
1. Capturas con Playwright a 375 px y 1440 px de la página entera.
2. Publica una vista previa privada como artifact para que el creador la vea en el móvil.
3. Pregunta "¿aprobado o no aprobado?" y anota los cambios pedidos.
Nunca subas a producción (Netlify, WordPress, creamosdigital.es) ni a GitHub sin permiso explícito.
