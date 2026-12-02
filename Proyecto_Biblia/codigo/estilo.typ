// ============================================================
//  Palabra de Dios para ti — diseño y maquetación
//  Paleta: azul profundo, dorado, vino (palabras de Jesús), marfil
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

#let serif = "Crimson Pro"
#let titulo = "Cormorant Garamond"

#set document(title: "Palabra de Dios para ti — Biblia Latinoamericana Textual", author: "Asociación Bíblica Latinoamericana")
#set text(font: serif, size: 10pt, fill: tinta, lang: "es", hyphenate: true, number-type: "old-style")
#set par(justify: true, leading: 0.5em, spacing: 0.32em, first-line-indent: (amount: 0.9em, all: true))
#set columns(gutter: 15pt)
#set footnote(numbering: "1")
#set footnote.entry(separator: line(length: 22%, stroke: 0.5pt + oro), gap: 0.35em, indent: 0pt, clearance: 0.6em)
#show footnote.entry: set text(size: 7.4pt, fill: gris)
#show footnote.entry: set par(first-line-indent: 0pt, leading: 0.4em)
#show footnote: set text(fill: oro-osc)

// ---------------------------------------------------------------- utilidades
#let rombo(s: 4pt, c: oro) = box(baseline: -0.6pt, rotate(45deg, square(size: s, fill: c)))
#let adorno(w: 34%, c: oro) = align(center, box(width: 100%)[
  #box(width: w, line(length: 100%, stroke: 0.5pt + c)) #h(5pt) #rombo(c: c) #h(3pt) #rombo(s: 5.5pt, c: c) #h(3pt) #rombo(c: c) #h(5pt) #box(width: w, line(length: 100%, stroke: 0.5pt + c))
])
#let espaciado(t, tr: 2.2pt) = text(tracking: tr, upper(t))

// versalitas simuladas para los nombres divinos (YAVÉ, ʼELOHIM…)
#let sc(t) = {
  let partes = t.split("-")
  for (i, p) in partes.enumerate() {
    if i > 0 { "-" }
    let cl = p.clusters()
    cl.first()
    text(size: 0.8em, tracking: 0.3pt, cl.slice(1).join(""))
  }
}
#let jw(body) = text(fill: vino, body)
#let vn(n) = text(size: 6.4pt, weight: 700, fill: oro-osc, baseline: -2.9pt, number-type: "lining", n) + h(1.6pt, weak: true)

// versículo en prosa
#let V(n, body) = par[#vn(n)#body]
// versículo poético: cada línea con sangría francesa
#let P(n, lines) = {
  for (i, l) in lines.enumerate() {
    par(justify: false, first-line-indent: 0pt, hanging-indent: 1.7em, spacing: 0.18em)[
      #if i == 0 [#h(0.2em)#vn(n)] else [#h(1em)]#l
    ]
  }
  v(0.22em)
}
// título de sección
#let sec(lvl, body) = block(above: 0.95em, below: 0.38em, sticky: true,
  par(first-line-indent: 0pt, justify: false,
    text(style: "italic", weight: 600, size: if lvl > 1 { 11pt } else { 9.8pt }, fill: azul, body)))

// ---------------------------------------------------------------- encabezados de página
#let es-cuerpo() = {
  let ini = query(<inicio-biblia>)
  ini.len() > 0 and here().page() > ini.first().location().page()
}
#let cabecera = context {
  let p = here().page()
  if not es-cuerpo() { return }
  if query(<libro-meta>).any(m => m.location().page() == p) { return }
  let antes = query(selector(<capm>).before(here()))
  let aqui = query(selector(<capm>).after(here())).filter(m => m.location().page() == p)
  let ini = if antes.len() > 0 { antes.last().value } else if aqui.len() > 0 { aqui.first().value } else { none }
  if ini == none { return }
  let fin = if aqui.len() > 0 { aqui.last().value } else { ini }
  let lib = if ini.libro == "Salmos" { "Salmos" } else { ini.libro }
  let rango = if fin.n != ini.n { str(ini.n) + "–" + str(fin.n) } else { str(ini.n) }
  let num = text(font: titulo, weight: 600, size: 11pt, fill: azul, counter(page).display())
  let tit = text(size: 7.6pt, weight: 600, fill: azul, tracking: 1.4pt, upper(lib) + " " + rango)
  set text(number-type: "lining")
  if calc.odd(p) {
    grid(columns: (1fr, auto), align(left + bottom, tit), align(right + bottom, num))
  } else {
    grid(columns: (auto, 1fr), align(left + bottom, num), align(right + bottom, tit))
  }
  v(-5pt)
  line(length: 100%, stroke: 0.45pt + oro)
}
#let fondo = context {
  if not es-cuerpo() { return }
  let p = here().page()
  if query(<libro-meta>).any(m => m.location().page() == p) { return }
  let x = if calc.odd(p) { 0.62in + 2.44in } else { 0.5in + 2.44in }
  place(top + left, dx: x, dy: 0.86in, line(length: 7.42in, angle: 90deg, stroke: 0.35pt + oro.transparentize(40%)))
}
#let pie = context {
  if not es-cuerpo() { return }
  let p = here().page()
  if query(<libro-meta>).any(m => m.location().page() == p) {
    align(center, text(font: titulo, weight: 600, size: 10pt, fill: azul, number-type: "lining", counter(page).display()))
  }
}

#set page(width: 6in, height: 9in, fill: papel, columns: 2,
  margin: (inside: 0.62in, outside: 0.5in, top: 0.74in, bottom: 0.62in),
  header: cabecera, header-ascent: 28%, footer: pie, background: fondo)

// ---------------------------------------------------------------- títulos (marcadores del PDF)
#set heading(numbering: none)
#show heading: set text(font: titulo, fill: azul)
#show heading.where(level: 3): it => none

// ---------------------------------------------------------------- libros y capítulos
#let nombre-test(t) = if t == "AT" { "Antiguo Pacto" } else { "Nuevo Pacto" }

#let libro(id, nombre, test, caps) = {
  pagebreak(weak: true)
  place(top, scope: "parent", float: true, clearance: 16pt, {
    set par(first-line-indent: 0pt, justify: false)
    [#metadata((id: id, nombre: nombre, test: test)) <libro-meta>]
    v(0.12in)
    align(center, text(size: 7.4pt, weight: 600, fill: oro-osc, espaciado(nombre-test(test), tr: 3pt)))
    v(2pt)
    align(center, block(heading(level: 2, text(size: if nombre.len() > 16 { 25pt } else { 31pt }, weight: 600, nombre))))
    v(1pt)
    adorno(w: 28%)
    if caps.len() > 1 {
      v(7pt)
      align(center, text(size: 6.6pt, fill: gris, tracking: 1.2pt, upper("Toca un capítulo para ir directo")))
      v(3pt)
      let celda(n) = link(label("b" + str(id) + "c" + str(n)), box(width: 17pt, height: 13pt, radius: 2pt,
        stroke: 0.4pt + oro.transparentize(30%), fill: marfil,
        align(center + horizon, text(size: 7pt, fill: azul, number-type: "lining", str(n)))))
      align(center, block(width: 100%, {
        set par(justify: false, leading: 3pt)
        caps.map(celda).join(h(2.5pt))
      }))
    }
    v(4pt)
  })
}
#let cap(id, nombre, n) = {
  [#heading(level: 3, outlined: false, bookmarked: true)[#nombre #n]#label("b" + str(id) + "c" + str(n))]
  [#metadata((libro: nombre, n: n)) <capm>]
  block(above: 0.85em, below: 0.4em, sticky: true, width: 100%, {
    set par(first-line-indent: 0pt, justify: false)
    if nombre == "Salmos" {
      align(center, text(size: 6.8pt, weight: 600, fill: oro-osc, tracking: 2.4pt, "SALMO"))
      v(-6pt)
    }
    align(center, text(font: titulo, size: 23pt, weight: 600, fill: oro, number-type: "lining", str(n)))
  })
}
#let finlibro() = {
  v(0.6em)
  align(center, text(fill: oro)[#rombo(s: 3pt) #h(4pt) #rombo(s: 4.5pt) #h(4pt) #rombo(s: 3pt)])
}

// ---------------------------------------------------------------- separadores de testamento
#let testamento(t) = page(columns: 1, fill: gradient.radial(azul2, azul3, center: (50%, 42%), radius: 85%),
  header: none, footer: none, background: none, margin: 0.6in, {
  if t == "AT" [#metadata("inicio") <inicio-biblia>]
  set par(first-line-indent: 0pt, justify: false)
  place(center + horizon, rect(width: 100% + 0.3in, height: 100% + 0.3in, stroke: 0.6pt + oro))
  align(center + horizon, {
    adorno(w: 22%, c: oro-claro)
    v(16pt)
    text(size: 8pt, weight: 600, fill: oro-claro, espaciado("La Santa Biblia", tr: 3.5pt))
    v(4pt)
    show heading: set text(fill: rgb("#FBF6EA"))
    heading(level: 1, text(size: 40pt, weight: 600, nombre-test(t)))
    v(10pt)
    text(font: titulo, style: "italic", size: 13pt, fill: oro-claro,
      if t == "AT" { "Génesis — Malaquías · 39 libros" } else { "Mateo — Apocalipsis · 27 libros" })
    v(16pt)
    adorno(w: 22%, c: oro-claro)
  })
  if t == "AT" { counter(page).update(0) }
})

// ================================================================ PRELIMINARES
#let cruz(h: 1.2in) = box(width: h * 0.6, height: h, {
  let t = h * 0.082
  place(center + top, rect(width: t, height: h, radius: 0.8pt, fill: gradient.linear(oro-claro, oro, angle: 90deg)))
  place(top + left, dy: h * 0.26, rect(width: h * 0.6, height: t, radius: 0.8pt, fill: gradient.linear(oro, oro-claro, oro)))
})

#let portada() = page(columns: 1, margin: 0pt, header: none, footer: none, background: none,
  fill: gradient.radial(azul2, azul3, center: (50%, 38%), radius: 90%), {
  set par(first-line-indent: 0pt, justify: false)
  place(top + left, dx: 0.28in, dy: 0.28in, rect(width: 6in - 0.56in, height: 9in - 0.56in, stroke: 0.9pt + oro))
  place(top + left, dx: 0.36in, dy: 0.36in, rect(width: 6in - 0.72in, height: 9in - 0.72in, stroke: 0.35pt + oro.transparentize(30%)))
  // resplandor detrás de la cruz
  place(top + center, dy: 1.05in, circle(radius: 1.25in, fill: gradient.radial(oro.transparentize(62%), azul2.transparentize(100%))))
  place(top + center, dy: 1.45in, cruz(h: 1.45in))
  place(top + center, dy: 3.55in, box(width: 4.6in, align(center, {
    text(size: 8.5pt, weight: 600, fill: oro-claro, espaciado("La Santa Biblia", tr: 4.2pt))
    v(14pt)
    text(font: titulo, size: 48pt, weight: 600, fill: rgb("#FBF6EA"), "Palabra de Dios")
    v(-6pt)
    text(font: titulo, size: 48pt, weight: 600, style: "italic", fill: oro-claro, "para ti")
    v(10pt)
    adorno(w: 26%, c: oro-claro)
    v(10pt)
    text(size: 11pt, fill: rgb("#EFE6D2"), tracking: 1.6pt, upper("Biblia Latinoamericana Textual"))
    v(3pt)
    text(font: titulo, style: "italic", size: 13pt, fill: oro-claro, "Antiguo y Nuevo Pacto")
  })))
  place(bottom + center, dy: -0.62in, box(width: 4.6in, align(center, {
    text(size: 7.6pt, fill: oro-claro, tracking: 1.8pt, upper("Edición digital · Índice interactivo"))
  })))
})

#let portadilla() = page(columns: 1, header: none, footer: none, background: none, margin: 0.8in, {
  set par(first-line-indent: 0pt, justify: false)
  align(center + horizon, {
    cruz(h: 0.55in)
    v(18pt)
    text(size: 8pt, weight: 600, fill: oro-osc, espaciado("La Santa Biblia", tr: 3.5pt))
    v(6pt)
    text(font: titulo, size: 34pt, weight: 600, fill: azul, "Palabra de Dios para ti")
    v(4pt)
    adorno(w: 24%)
    v(8pt)
    text(size: 11pt, fill: tinta, "Biblia Latinoamericana Textual")
    v(2pt)
    text(font: titulo, style: "italic", size: 12.5pt, fill: gris, "Traducida del texto hebreo y griego")
    v(1.4in)
    text(size: 8.5pt, fill: gris, tracking: 1pt, upper("Asociación Bíblica Latinoamericana"))
  })
})

#let derechos() = page(columns: 1, header: none, footer: none, background: none, margin: 0.75in, {
  set par(first-line-indent: 0pt, justify: false, spacing: 0.9em, leading: 0.5em)
  set text(size: 7.8pt, fill: gris, number-type: "lining")
  align(bottom, {
    text(weight: 600, fill: tinta, size: 8.6pt, "Palabra de Dios para ti · Biblia Latinoamericana Textual (BLT)")
    parbreak()
    [Texto bíblico © 2020 Asociación Bíblica Latinoamericana. Traducción: Asociación Bíblica Latinoamericana. Colaborador: Latinamerican Textual Bible Foundation, Inc. Idioma: español de América Latina.]
    parbreak()
    [Fuente del texto: #link("https://eBible.org/spapddpt/")[eBible.org/spapddpt]. Si encuentra algún error en el texto, infórmelo en spapddpt\@eBible.org.]
    parbreak()
    [El texto se publica bajo la licencia Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0): #link("https://creativecommons.org/licenses/by-sa/4.0/deed.es")[creativecommons.org/licenses/by-sa/4.0]. Esta edición se distribuye bajo la misma licencia.]
    parbreak()
    text(weight: 600, fill: tinta, "Cambios en esta edición")
    linebreak()
    [Nuevo diseño de portada, tipografía, colores y maquetación; páginas de bienvenida, índice interactivo y navegación por capítulos. El texto bíblico, las notas y el preámbulo de los traductores no han sido modificados. Esta edición no implica respaldo por parte de la Asociación Bíblica Latinoamericana.]
    parbreak()
    text(style: "italic", [“Revisar y adaptar la Palabra de Dios implica una gran responsabilidad de ser fieles a ella.” Ver Apocalipsis 22.18-19.])
  })
})

#let item(t, d) = grid(columns: (12pt, 1fr), gutter: 0pt, align(left, box(baseline: -1pt, rombo(s: 4pt))),
  [#text(weight: 600, fill: azul, t) — #d])

#let bienvenida(cita) = page(columns: 1, header: none, footer: none, background: none,
  margin: (x: 0.7in, top: 0.75in, bottom: 0.6in), {
  set par(first-line-indent: 0pt, justify: false, spacing: 0.75em, leading: 0.55em)
  align(center, {
    text(size: 7.6pt, weight: 600, fill: oro-osc, espaciado("Bienvenida", tr: 3pt))
    v(2pt)
    text(font: titulo, size: 30pt, weight: 600, fill: azul, "Te damos la bienvenida")
    v(-2pt)
    adorno(w: 24%)
  })
  v(8pt)
  set text(size: 10.4pt)
  [Tienes en tus manos la Palabra de Dios en un español claro y cercano: el de América Latina. Esta edición fue diseñada para que leer la Biblia sea un momento de paz, con letra cómoda, páginas limpias y cada libro y capítulo a un toque de distancia.]
  v(8pt)
  block(width: 100%, inset: (x: 16pt, y: 13pt), fill: marfil, radius: 3pt, stroke: (left: 2.2pt + oro), {
    set par(leading: 0.55em)
    text(font: titulo, size: 13.5pt, style: "italic", fill: azul, cita)
    v(4pt)
    align(right, text(size: 8pt, weight: 600, fill: oro-osc, tracking: 1.4pt, "JUAN 3:16"))
  })
  v(10pt)
  text(font: titulo, size: 17pt, weight: 600, fill: azul, "Cómo usar esta Biblia")
  v(2pt)
  set text(size: 9.6pt)
  item("Índice interactivo", [en la página de contenido, toca cualquier libro y llegarás directo a él.])
  item("Capítulos a un toque", [al inicio de cada libro están todos sus capítulos; toca un número para abrirlo.])
  item("Marcadores", [abre el panel de marcadores de tu lector de PDF para moverte por libros y capítulos.])
  item("Palabras en color", [lo que dicen Dios Padre y Jesús aparece en #text(fill: vino, weight: 600, "color vino").])
  item("Notas al pie", [breves aclaraciones sobre medidas, términos y traducciones literales.])
  item("Nombres de Dios", [#sc("YAVÉ"), ʼ#sc("ELOHIM") y ʼ#sc("ADONAY") se conservan como en el original; su sentido se explica en el Preámbulo.])
  v(1fr)
  align(center, text(font: titulo, style: "italic", size: 13pt, fill: oro-osc, "Que cada página te acerque más a Él."))
})

#let indice() = page(columns: 1, header: none, footer: none, background: none,
  margin: (x: 0.62in, top: 0.7in, bottom: 0.55in), {
  set par(first-line-indent: 0pt, justify: false, spacing: 0pt)
  align(center, {
    text(font: titulo, size: 28pt, weight: 600, fill: azul, "Contenido")
    v(6pt)
    adorno(w: 26%)
  })
  v(4pt)
  context {
    let libs = query(<libro-meta>)
    let pre = query(<preambulo>)
    let fila(nombre, loc) = link(loc, block(height: 11.6pt, grid(columns: (auto, 1fr, auto), column-gutter: 3pt,
      text(size: 8.8pt, fill: tinta, nombre),
      box(width: 1fr, height: 6pt, align(bottom, repeat(gap: 2.6pt, text(size: 6pt, fill: oro, "·")))),
      text(size: 8.8pt, fill: azul, weight: 600, number-type: "lining", str(counter(page).at(loc).first())))))
    let col(t) = {
      text(size: 7.4pt, weight: 600, fill: oro-osc, espaciado(nombre-test(t), tr: 2.4pt))
      v(4pt)
      for m in libs.filter(m => m.value.test == t) { fila(m.value.nombre, m.location()) }
    }
    if pre.len() > 0 {
      align(center, link(pre.first().location(), text(size: 8.6pt, style: "italic", fill: gris, "Preámbulo de los traductores")))
      v(8pt)
    }
    grid(columns: (1fr, 1fr), column-gutter: 22pt, col("AT"), col("NT"))
  }
})

// ---------------------------------------------------------------- preámbulo
#let preambulo(body) = {
  pagebreak(weak: true)
  place(top, scope: "parent", float: true, clearance: 14pt, {
    set par(first-line-indent: 0pt, justify: false)
    [#metadata("pre") <preambulo>]
    align(center, text(size: 7.4pt, weight: 600, fill: oro-osc, espaciado("De los traductores", tr: 3pt)))
    v(2pt)
    align(center, text(font: titulo, size: 30pt, weight: 600, fill: azul, "Preámbulo"))
    v(-2pt)
    adorno(w: 26%)
  })
  set text(size: 9pt)
  body
}
#let presub(t) = block(above: 0.9em, below: 0.3em, sticky: true,
  par(first-line-indent: 0pt, justify: false, text(style: "italic", weight: 600, fill: azul, t)))
#let prepar(body) = par(body)
