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

---

# Skills de marketing (añadidas 2026-12-15)

Las usan los 4 agentes de `.claude/agents/`. El contexto del negocio que todas leen está en `.claude/product-marketing.md`.

| Agente | Para qué | Skills |
|---|---|---|
| vendedor-copy | Páginas de venta, ofertas, precios, lanzamientos, emails | copywriting, copy-editing, offers, pricing, launch, emails, email-sequence, lead-magnets, marketing-psychology, draft-content, campaign-plan |
| community-manager | Calendario, ideas, ganchos, textos, competencia, programar en Metricool (para revisión) | social, content-strategy, content-matrix, hook-generator, post-formatter, quote-post, content-creation, niche-research, competitive-brief, voice-builder, campaign-plan |
| disenador-portadas | Portadas de ebook, miniaturas, carruseles, anuncios | canvas-design, youtube-thumbnail, gemini-carousel, graphic-designer, image, ad-creative, brand-review |
| analista-metricas | Informes de Metricool y plan semanal | analista-metricas (propia), performance-report |

| Origen | Skills | Licencia |
|---|---|---|
| github.com/coreyhaines31/marketingskills | copywriting, copy-editing, offers, pricing, launch, emails, lead-magnets, marketing-psychology, social, content-strategy, ad-creative, image, product-marketing | MIT |
| github.com/anthropics/knowledge-work-plugins (plugin marketing, oficial de Anthropic) | brand-review, campaign-plan, competitive-brief, content-creation, draft-content, email-sequence, performance-report | Apache 2.0 |
| github.com/charlie947/social-media-skills | voice-builder, hook-generator, content-matrix, post-formatter, youtube-thumbnail, gemini-carousel, graphic-designer, niche-research, quote-post | MIT |
| github.com/anthropics/skills (oficial de Anthropic) | canvas-design | ver LICENSE.txt |
| Propia | analista-metricas | — |

Cambios hechos al instalar:
- Se borraron las carpetas `evals/` (pruebas del autor, no se usan).
- No se instaló `reels-scripting` de Charlie Hills: pide claves de Apify y Gemini, y ya tienes guionista-reels-infoproductos.
- Ninguna skill añadida ejecuta programas. `social` trae recetas de `curl` de solo lectura (Reddit, Hacker News, Bluesky) que solo se usan si se piden.

Avisos:
- Las skills de Charlie Hills están pensadas para LinkedIn y en inglés británico; los agentes las adaptan a Instagram/TikTok/Facebook/YouTube y a español.
- youtube-thumbnail, gemini-carousel y quote-post preparan *prompts* para Gemini; para generar la imagen hace falta Gemini, o se usa Canva.
