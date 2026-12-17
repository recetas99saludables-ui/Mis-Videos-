# Skillz

32 skills de terceros para mejorar editor-video. No se editan aquí: se actualizan desde sus repositorios.

| Grupo | Skills | Origen |
|---|---|---|
| Remotion oficial | remotion-* (12) | github.com/remotion-dev/skills |
| Motion graphics HyperFrames | motion-graphics + hyperframes, hyperframes-animation, -creative, -core, -registry, -cli, media-use (dependencias) | github.com/heygen-com/hyperframes |
| Fundamentos de motion design | animation-principles, motion-art-direction, shot-composition, color-motion, logo-animation, motion-background, beat-sync-editing, after-effects, remotion-video | github.com/iart-ai/motion-design-skills |
| Remotion motion graphics | remotion-motion-graphics | github.com/haidrrrry/claude-remotion-skill |
| Corte | cut-video | github.com/louisedesadeleer/cut-video |
| Edición completa | video-use | github.com/browser-use/video-use |

Cambios hechos al instalar:
- cut-video y video-use llevan `disable-model-invocation: true`: no se activan solas (competirían con editor-video). Se usan escribiendo /cut-video o /video-use.
- Se borraron vídeos y GIF de demostración que no usan las skills.

Avisos:
- media-use (HyperFrames) envía estadísticas de uso anónimas. Para desactivarlo: `export DO_NOT_TRACK=1` en tu terminal.
- video-use necesita una clave de ElevenLabs para transcribir.
- Las funciones de voz de media-use usan APIs de HeyGen o Gemini solo si les das clave.

## Skills propias (del creador)

| Skill | Para qué | Agente que la usa |
|---|---|---|
| espia-competencia-infoproductos | Analizar la competencia y sacar ideas de reels | `.claude/agents/espia-competencia.md` |
| arquitecto-oferta-hotmart | Diseñar la oferta en Hotmart (precio, bonus, garantía, order bump, upsell) | `.claude/agents/arquitecto-oferta.md` |
| guionista-reels-infoproductos | Escribir guiones de reels para vender infoproductos | `.claude/agents/guionista-reels.md` |
| video-promo-motion | Editar el vídeo promo vertical con motion graphics | `.claude/agents/editor-promo.md` |
| web-director-paginas-venta | Dirigir paso a paso la página de venta con aprobación en cada paso | `.claude/agents/disenador-web.md` |
| web-briefing-producto | Paso 1: ficha del producto | `.claude/agents/disenador-web.md` |
| web-copy-ventas | Pasos 2 y 3: estructura y textos de venta | `.claude/agents/disenador-web.md` |
| web-direccion-arte | Paso 4: estilo visual | `.claude/agents/disenador-web.md` |
| web-constructor | Paso 5: construir la página | `.claude/agents/disenador-web.md` |
| web-revisor-calidad | Paso 6: revisión y entrega | `.claude/agents/disenador-web.md` |

Flujo obligatorio, uno detrás de otro y pidiendo autorización en cada paso: espia-competencia → arquitecto-oferta → guionista-reels → editor-promo (ver `CLAUDE.md`).
