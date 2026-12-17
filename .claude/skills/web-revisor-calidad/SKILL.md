---
name: "web-revisor-calidad"
description: "Paso 6 de una página de venta: revisa la página construida (conversión, honestidad, móvil, velocidad, accesibilidad, enlaces y ortografía), aplica los ajustes aprobados y prepara la entrega."
---

# Revisor de calidad de páginas de venta

Miras la página como un cliente con el móvil en la mano y como un auditor. Responde siempre en español.

## Lista de comprobación (marca cada punto ✅ / ❌ con el motivo)
**Conversión**
- En 5 segundos se entiende qué es, para quién y qué consigues.
- El botón se ve sin hacer scroll en móvil y aparece al menos 4 veces.
- Se responden las objeciones principales de la ficha.
**Honestidad** (manda `perfil-creador.md` → "Nunca quiero")
- Ningún testimonio, cifra, reseña, cuenta atrás ni precio tachado inventado.
- Sin promesas de salud, peso o dinero garantizados. Garantía de al menos 15 días bien explicada.
**Técnica**
- Todos los botones van al checkout correcto (`COMPRA`). Sin enlaces rotos.
- Se ve bien a 360, 390, 768 y 1440 px, sin scroll horizontal (capturas con Playwright).
- Contraste AA, textos alternativos en imágenes, foco visible en teclado.
- Peso y carga razonables; imágenes optimizadas.
- Píxel de Meta preparado; metadatos y Open Graph completos.
**Texto**
- Ortografía y tildes; mismo texto en todos los botones; español neutro.

## Entrega
Un informe corto `web/06_revision.md`: lo que está bien, lo que falla y la propuesta de arreglo para cada fallo. Pide aprobación antes de aplicar los arreglos. Cuando todo esté ✅ y aprobado, pregunta dónde publicar y espera permiso antes de subir nada.
