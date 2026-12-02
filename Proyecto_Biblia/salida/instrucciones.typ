// ============================================================
//  Quiero estudiar la Biblia — guía por estados del corazón (v2)
//  Misma paleta que la Biblia: azul profundo, dorado, vino, marfil
// ============================================================
#let azul = rgb("#1B2A4A")
#let azul2 = rgb("#24375E")
#let azul3 = rgb("#111B31")
#let oro = rgb("#B08A3E")
#let oro-osc = rgb("#8E6B26")
#let oro-claro = rgb("#E2C98C")
#let vino = rgb("#8C1D2C")
#let tinta = rgb("#26221D")
#let gris = rgb("#6B6257")
#let papel = rgb("#FFFCF5")
#let marfil = rgb("#F6EFDF")
#let crema = rgb("#FBF6EA")
#let serif = "Crimson Pro"
#let titulo = "Cormorant Garamond"

#set document(title: "Quiero estudiar la Biblia — Una guía para cada estado del corazón")
#set text(font: serif, size: 11pt, fill: tinta, lang: "es", hyphenate: false)
#set par(justify: false, leading: 0.6em, spacing: 0.75em)

#let rombo(s: 4pt, c: oro) = box(baseline: -0.6pt, rotate(45deg, square(size: s, fill: c)))
#let adorno(w: 30%, c: oro) = align(center, box(width: 100%)[
  #box(width: w, line(length: 100%, stroke: 0.5pt + c)) #h(5pt) #rombo(c: c) #h(3pt) #rombo(s: 5.5pt, c: c) #h(3pt) #rombo(c: c) #h(5pt) #box(width: w, line(length: 100%, stroke: 0.5pt + c))
])
#let etiqueta(t, c: oro-osc, tr: 2.4pt, s: 7.6pt) = text(size: s, weight: 600, fill: c, tracking: tr, upper(t))

// pie de página: volver al índice + número
#let pie = context {
  let p = here().page()
  if p <= 1 { return }
  set text(size: 8pt, fill: gris)
  grid(columns: (1fr, auto),
    link(<indice>)[#text(fill: oro-osc, "←") Volver al índice],
    text(font: titulo, weight: 600, size: 10pt, fill: azul, str(p)))
}
#set page(width: 6in, height: 9in, fill: papel, margin: (x: 0.62in, top: 0.62in, bottom: 0.7in), footer: pie, footer-descent: 40%)

// ---------------------------------------------------------------- portada
#let cruz(h: 1.2in) = box(width: h * 0.6, height: h, {
  let t = h * 0.082
  place(center + top, rect(width: t, height: h, radius: 0.8pt, fill: gradient.linear(oro-claro, oro, angle: 90deg)))
  place(top + left, dy: h * 0.26, rect(width: h * 0.6, height: t, radius: 0.8pt, fill: gradient.linear(oro, oro-claro, oro)))
})
#let rayos(r1, r2, n: 28) = for k in range(n) {
  let a = k * 360deg / n
  let largo = if calc.even(k) { r2 } else { r2 * 0.72 }
  place(center + horizon, rotate(a, line(start: (r1, 0pt), end: (largo, 0pt), stroke: 0.6pt + oro.transparentize(55%))))
}
#let portada(n-est, n-pas, n-his) = page(margin: 0pt, footer: none,
  fill: gradient.radial(azul2, azul3, center: (50%, 33%), radius: 90%), {
  place(top + left, dx: 0.28in, dy: 0.28in, rect(width: 6in - 0.56in, height: 9in - 0.56in, stroke: 0.9pt + oro))
  place(top + left, dx: 0.36in, dy: 0.36in, rect(width: 6in - 0.72in, height: 9in - 0.72in, stroke: 0.35pt + oro.transparentize(30%)))
  place(top + left, dx: 3in, dy: 2.2in, box(width: 0pt, height: 0pt, rayos(0.75in, 1.75in)))
  place(top + center, dy: 1.05in, circle(radius: 1.15in, fill: gradient.radial(oro.transparentize(58%), azul2.transparentize(100%))))
  place(top + center, dy: 1.5in, cruz(h: 1.35in))
  place(top + left, dx: 0.75in, dy: 4.15in, box(width: 4.5in, {
    box(width: 1.1in, line(length: 100%, stroke: 1pt + oro))
    v(4pt)
    block(spacing: 0pt, text(font: titulo, size: 46pt, weight: 600, fill: crema, top-edge: "ascender", bottom-edge: "descender", "Quiero estudiar"))
    block(spacing: 0pt, text(font: titulo, size: 46pt, weight: 600, style: "italic", fill: oro-claro, top-edge: "ascender", bottom-edge: "descender", "la Biblia"))
    v(12pt)
    text(font: titulo, size: 16pt, style: "italic", fill: rgb("#EFE6D2"), "Una guía breve para cada estado del corazón")
  }))
  place(bottom + left, dx: 0.75in, dy: -0.72in, box(width: 4.5in, {
    set text(size: 8pt, fill: oro-claro, tracking: 1.2pt)
    upper[#n-est estados del corazón #h(4pt)·#h(4pt) #n-pas pasajes #h(4pt)·#h(4pt) #n-his historias bíblicas]
    linebreak()
    text(size: 7.4pt, fill: rgb("#C9BFA9"), tracking: 1pt, upper("Reina-Valera 1909"))
  }))
})

// ---------------------------------------------------------------- títulos de página
#let titulo-pag(sup, t, sub: none) = {
  etiqueta(sup)
  v(-2pt)
  text(font: titulo, size: 30pt, weight: 600, fill: azul, t)
  if sub != none { v(-6pt); text(style: "italic", fill: gris, size: 11pt, sub) }
  v(-2pt)
  line(length: 22%, stroke: 0.8pt + oro)
  v(4pt)
}

// paso numerado
#let paso(n, t, d) = grid(columns: (24pt, 1fr), column-gutter: 6pt,
  box(width: 20pt, height: 20pt, radius: 10pt, fill: azul, align(center + horizon, text(font: titulo, weight: 700, size: 12pt, fill: oro-claro, str(n)))),
  [#text(weight: 600, fill: azul, t) #linebreak() #text(size: 10.4pt, d)])

// botón de emoción (índice)
#let chip(id, t) = link(label("e-" + id), box(width: 100%, inset: (x: 8pt, y: 6pt), radius: 5pt, fill: crema,
  stroke: 0.5pt + oro.transparentize(35%), text(size: 9.4pt, fill: azul, t)))

// ---------------------------------------------------------------- estados
#let vnum(n) = text(size: 7pt, weight: 700, fill: oro-osc, baseline: -3pt, str(n)) + h(1.5pt)
#let pasaje(ref, cuerpo, sencillo) = block(breakable: true, above: 1.1em, below: 0.4em, {
  text(size: 8.4pt, weight: 700, fill: oro-osc, tracking: 1pt, upper(ref))
  v(-3pt)
  block(inset: (left: 0pt), par(leading: 0.62em, text(size: 11.4pt, cuerpo)))
  v(-1pt)
  block(width: 100%, inset: (x: 10pt, y: 7pt), radius: (right: 4pt), fill: marfil, stroke: (left: 2pt + oro), {
    text(size: 6.8pt, weight: 700, fill: oro-osc, tracking: 1.4pt, "EN PALABRAS SENCILLAS")
    v(-4pt)
    text(size: 10.2pt, style: "italic", fill: azul, sencillo)
  })
})
#let seccion(t, sub: none) = block(above: 1.4em, below: 0.6em, sticky: true, {
  grid(columns: (auto, 1fr), column-gutter: 8pt, align: horizon,
    text(font: titulo, size: 17pt, weight: 600, fill: azul, t),
    line(length: 100%, stroke: 0.5pt + oro.transparentize(30%)))
  if sub != none { v(-2pt); text(size: 9.4pt, style: "italic", fill: gris, sub) }
})
#let historia(t, ref, h, a) = block(breakable: false, width: 100%, above: 0.9em, below: 0.4em, inset: 12pt, radius: 5pt,
  fill: crema, stroke: 0.5pt + oro.transparentize(40%), {
  text(font: titulo, size: 14.5pt, weight: 600, fill: azul, t)
  v(-6pt)
  text(size: 8pt, fill: oro-osc, weight: 600, tracking: 0.8pt)[LÉELO EN #upper(ref)]
  v(-2pt)
  par(leading: 0.6em, text(size: 10.6pt, h))
  v(-2pt)
  grid(columns: (auto, 1fr), column-gutter: 6pt, rombo(s: 4.5pt, c: vino),
    text(size: 10.4pt, weight: 600, fill: vino, [Lo que aprendemos: #text(weight: 400, a)]))
})
#let emocion(id, cat, t, f) = {
  pagebreak(weak: true)
  [#metadata(id) #label("e-" + id)]
  etiqueta(cat)
  v(-3pt)
  text(font: titulo, size: 31pt, weight: 600, fill: azul, t)
  v(-6pt)
  text(size: 11.4pt, style: "italic", fill: gris, f)
  v(-2pt)
  line(length: 22%, stroke: 0.8pt + oro)
}
#let cierre(estudio, rel) = block(above: 1.3em, breakable: false, width: 100%, inset: 12pt, radius: 5pt, fill: azul, {
  set text(fill: crema)
  text(size: 7pt, weight: 700, fill: oro-claro, tracking: 1.6pt, "QUIERO ESTUDIAR MÁS")
  v(-3pt)
  text(size: 11pt, estudio)
  if rel.len() > 0 {
    v(4pt)
    text(size: 7pt, weight: 700, fill: oro-claro, tracking: 1.6pt, "TAMBIÉN TE PUEDE AYUDAR")
    v(-2pt)
    rel.map(((id, t)) => link(label("e-" + id), box(inset: (x: 7pt, y: 4pt), radius: 9pt, stroke: 0.5pt + oro-claro,
      text(size: 8.8pt, fill: crema, t)))).join(h(4pt))
  }
})

// ---------------------------------------------------------------- parte 2 y 3
#let ficha(libro, trata, mensaje, empezar) = block(breakable: false, width: 100%, above: 0.5em, below: 0.5em, {
  [#metadata(libro) #label("l-" + libro)]
  grid(columns: (1.15in, 1fr), column-gutter: 10pt,
    text(font: titulo, size: 15pt, weight: 600, fill: azul, libro),
    {
      set text(size: 9.8pt)
      set par(leading: 0.5em, spacing: 0.35em)
      [#text(weight: 600, fill: oro-osc, "De qué trata: ")#trata]
      parbreak()
      [#text(weight: 600, fill: oro-osc, "Mensaje central: ")#text(style: "italic", fill: azul, mensaje)]
      parbreak()
      [#text(weight: 600, fill: oro-osc, "Por dónde empezar: ")#empezar]
    })
  v(2pt)
  line(length: 100%, stroke: 0.35pt + oro.transparentize(50%))
})
#let dia(n, lectura) = block(above: 0.6em, below: 0.6em, grid(columns: (16pt, 50pt, 1fr), column-gutter: 8pt, align: horizon,
  box(width: 13pt, height: 13pt, radius: 2pt, stroke: 1pt + oro),
  text(font: titulo, weight: 700, size: 14pt, fill: azul, n),
  text(size: 11.5pt, lectura)))

// ---------------------------------------------------------------- v3: oración, paso práctico, versículo para llevar
#let oracion(t) = block(breakable: false, width: 100%, above: 1.2em, below: 0.5em, inset: (x: 16pt, y: 14pt), radius: 6pt,
  fill: gradient.linear(azul2, azul, angle: 90deg), {
  align(center, {
    text(size: 7pt, weight: 700, fill: oro-claro, tracking: 2pt, "UNA ORACIÓN PARA HOY")
    v(-2pt)
    rombo(s: 3.5pt, c: oro-claro)
  })
  v(2pt)
  par(leading: 0.62em, text(font: titulo, style: "italic", weight: 600, size: 13.8pt, fill: crema, t))
})
#let paso-hoy(t) = block(breakable: false, width: 100%, above: 0.9em, below: 0.4em, inset: 12pt, radius: 6pt,
  fill: marfil, stroke: (left: 3pt + oro), grid(columns: (26pt, 1fr), column-gutter: 8pt,
  box(width: 22pt, height: 22pt, radius: 11pt, fill: oro, align(center + horizon, text(size: 11pt, weight: 700, fill: papel, "✓"))),
  [#text(size: 7pt, weight: 700, fill: oro-osc, tracking: 1.6pt, "UN PASO PARA HOY") #v(-6pt) #text(size: 10.8pt, t)]))
#let llevar(img, ref) = block(breakable: false, width: 100%, above: 0.9em, below: 0.4em, grid(columns: (1.55in, 1fr), column-gutter: 12pt, align: horizon,
  box(radius: 4pt, clip: true, stroke: 0.4pt + oro.transparentize(40%), image(img, width: 100%)),
  {
    text(size: 7pt, weight: 700, fill: oro-osc, tracking: 1.6pt, "EL VERSÍCULO PARA LLEVAR CONTIGO")
    v(-4pt)
    text(font: titulo, size: 15pt, weight: 600, fill: azul, ref)
    v(-4pt)
    text(size: 9.8pt, fill: gris)[Apréndelo de memoria y repítelo durante el día. Esta tarjeta y su fondo para el celular vienen en tus #link(<regalos>)[#underline("regalos")].]
  }))

// ---------------------------------------------------------------- v3: cómo acompañar
#let acompanar(t, intro, decir, evitar, hacer, ref, versiculo, estado-id, estado-t) = {
  block(above: 1.6em, below: 0.9em, sticky: true, text(font: titulo, size: 21pt, weight: 600, fill: azul, top-edge: "ascender", bottom-edge: "descender")[A alguien que #t])
  par(text(style: "italic", fill: gris, size: 10.6pt, intro))
  v(4pt)
  grid(columns: (1fr, 1fr), column-gutter: 8pt,
    block(width: 100%, inset: 10pt, radius: 5pt, fill: rgb("#EEF3EA"), {
      text(size: 7pt, weight: 700, fill: rgb("#3E6B3A"), tracking: 1.4pt, "QUÉ DECIR")
      v(-4pt)
      set text(size: 9.8pt)
      for d in decir [#d \ ]
    }),
    block(width: 100%, inset: 10pt, radius: 5pt, fill: rgb("#F7EBEA"), {
      text(size: 7pt, weight: 700, fill: vino, tracking: 1.4pt, "QUÉ EVITAR")
      v(-4pt)
      set text(size: 9.8pt)
      for d in evitar [#d \ ]
    }))
  v(4pt)
  [#text(weight: 600, fill: azul, "Qué hacer: ")#hacer]
  v(2pt)
  block(width: 100%, inset: (x: 10pt, y: 7pt), radius: (right: 4pt), fill: marfil, stroke: (left: 2pt + oro), {
    text(size: 6.8pt, weight: 700, fill: oro-osc, tracking: 1.4pt)[VERSÍCULO PARA REGALARLE · #upper(ref)]
    v(-4pt)
    text(style: "italic", fill: azul, size: 10.4pt, versiculo)
  })
  text(size: 9.4pt)[Más pasajes en #link(label("e-" + estado-id))[#underline(estado-t)].]
}

#set page(footer: none)
#titulo-pag("Gracias por tu compra", "Cómo abrir tu libro")
Tu compra incluye tres partes. Puedes usar las que prefieras:
#v(6pt)
#paso(1, "El libro interactivo (Libro_interactivo….html)", [Ábrelo con #text(weight: 600, fill: azul, "Chrome, Safari o Edge"). Escribe cómo te sientes, escucha los versículos y las oraciones con el botón ▶ y guarda los fondos para tu celular. Funciona #text(weight: 600, fill: azul, "sin internet").])
#v(4pt)
#block(inset: (left: 30pt), text(size: 10pt)[
  - #text(weight: 600, "En computadora:") doble clic sobre el archivo.
  - #text(weight: 600, "En Android:") descárgalo y ábrelo con Chrome (desde «Descargas», toca el archivo y elige Chrome).
  - #text(weight: 600, "En iPhone:") guárdalo en «Archivos», tócalo y, si solo ves el texto, usa Compartir → «Abrir en Safari». Si prefieres, usa el PDF.
  - Para tenerlo como una app, ábrelo en el navegador y elige «Añadir a pantalla de inicio».])
#v(4pt)
#paso(2, "La guía en PDF", [Ábrela con cualquier lector de PDF. Toca una emoción en el índice para saltar directo a sus versículos; «Volver al índice» te regresa.])
#v(4pt)
#paso(3, "Tus regalos", [En la carpeta «Regalos» están los 42 fondos de pantalla y las 42 tarjetas. Pon de fondo el de lo que sientes hoy y comparte las tarjetas por WhatsApp.])
#v(12pt)
#block(width: 100%, inset: 11pt, radius: 4pt, fill: marfil, stroke: (left: 2pt + vino), text(size: 9.6pt, fill: gris)[
  Este libro acompaña; no sustituye la ayuda de un profesional. Si estás en peligro o piensas en hacerte daño, abre la sección «Ayuda inmediata» y llama ya.])
#v(1fr)
#align(center, text(font: titulo, style: "italic", size: 14pt, fill: oro-osc, "Que cada página te acerque más a Él."))
