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

#let tam(t, base) = if t.len() > 170 { base * 0.74 } else if t.len() > 130 { base * 0.84 } else if t.len() > 95 { base * 0.93 } else { base }
#let fondo(t, ref, emo) = page(width: 360pt, height: 640pt, margin: 0pt, footer: none,
  fill: gradient.radial(azul2, azul3, center: (50%, 45%), radius: 95%), {
  place(top + left, dx: 14pt, dy: 14pt, rect(width: 332pt, height: 612pt, stroke: 0.7pt + oro.transparentize(20%)))
  place(center + horizon, dy: 50pt, circle(radius: 150pt, fill: gradient.radial(oro.transparentize(80%), azul2.transparentize(100%))))
  place(center + horizon, dy: 50pt, box(width: 296pt, align(center, {
    cruz(h: 44pt)
    v(12pt)
    text(size: 7.4pt, weight: 700, fill: oro-claro, tracking: 2.2pt, upper("Para cuando sientes · " + emo))
    v(16pt)
    par(leading: 0.48em, justify: false, text(font: titulo, style: "italic", weight: 600, size: tam(t, 27pt), fill: crema, "“" + t + "”"))
    v(14pt)
    adorno(w: 20%, c: oro-claro)
    v(8pt)
    text(size: 9.4pt, weight: 700, fill: oro-claro, tracking: 1.8pt, upper(ref))
  })))
  place(bottom + center, dy: -34pt, text(font: titulo, size: 10pt, style: "italic", fill: oro-claro.transparentize(25%), "Quiero estudiar la Biblia"))
})
#let tarjeta(t, ref, emo) = page(width: 360pt, height: 360pt, margin: 0pt, footer: none, fill: papel, {
  place(top + left, dx: 12pt, dy: 12pt, rect(width: 336pt, height: 336pt, stroke: 0.9pt + oro))
  place(top + left, dx: 17pt, dy: 17pt, rect(width: 326pt, height: 326pt, stroke: 0.3pt + oro.transparentize(30%)))
  place(center + horizon, box(width: 280pt, align(center, {
    text(size: 6.4pt, weight: 700, fill: oro-osc, tracking: 2pt, upper("Para cuando sientes · " + emo))
    v(10pt)
    par(leading: 0.5em, justify: false, text(font: titulo, style: "italic", weight: 600, size: tam(t, 21pt), fill: azul, "“" + t + "”"))
    v(8pt)
    adorno(w: 18%)
    v(4pt)
    text(size: 7.6pt, weight: 700, fill: oro-osc, tracking: 1.4pt, upper(ref))
  })))
  place(bottom + center, dy: -24pt, text(font: titulo, size: 9pt, style: "italic", fill: oro-osc, "Quiero estudiar la Biblia"))
})
#fondo("Cercano está Jehová á los quebrantados de corazón; Y salvará á los contritos de espíritu.", "Salmo 34:18", "Tristeza y duelo")
#fondo("Dícele Jesús: Yo soy la resurrección y la vida: el que cree en mí, aunque esté muerto, vivirá. Y todo aquel que vive y cree en mí, no morirá eternamente. ¿Crees esto?", "Juan 11:25-26", "Miedo a la muerte")
#fondo("Es por la misericordia de Jehová que no somos consumidos, porque nunca decayeron sus misericordias. Nuevas son cada mañana; grande es tu fidelidad.", "Lamentaciones 3:22-23", "Nostalgia")
#fondo("…he aquí, yo estoy con vosotros todos los días, hasta el fin del mundo. Amén.", "Mateo 28:20", "Soledad")
#fondo("¿Olvidaráse la mujer de lo que parió, para dejar de compadecerse del hijo de su vientre? Aunque se olviden ellas, yo no me olvidaré de ti.", "Isaías 49:15", "Rechazo y abandono")
#fondo("Sáname, oh Jehová, y seré sano; sálvame, y seré salvo: porque tú eres mi alabanza.", "Jeremías 17:14", "Enfermedad")
#fondo("Él sana á los quebrantados de corazón, Y liga sus heridas.", "Salmo 147:3", "Me dejó mi pareja")
#fondo("Porque yo Jehová soy tu Dios, que te ase de tu mano derecha, y te dice: No temas, yo te ayudé.", "Isaías 41:13", "Me separé de mi esposa o esposo")
#fondo("Aunque mi padre y mi madre me dejaran, Jehová con todo me recogerá.", "Salmo 27:10", "Traición")
#fondo("Sufriéndoos los unos á los otros, y perdonándoos los unos á los otros si alguno tuviere queja del otro: de la manera que Cristo os perdonó, así también hacedlo vosotros.", "Colosenses 3:13", "Necesito perdonar")
#fondo("La blanda respuesta quita la ira: Mas la palabra áspera hace subir el furor.", "Proverbios 15:1", "Enojo")
#fondo("Y sobre todas estas cosas vestíos de caridad, la cual es el vínculo de la perfección.", "Colosenses 3:14", "Amor y matrimonio")
#fondo("En amor no hay temor; mas el perfecto amor echa fuera el temor: porque el temor tiene pena. De donde el que teme, no está perfecto en el amor.", "1 Juan 4:18", "Celos de pareja")
#fondo("Gozaos con los que se gozan: llorad con los que lloran.", "Romanos 12:15", "Compasión")
#fondo("He aquí, heredad de Jehová son los hijos: Cosa de estima el fruto del vientre.", "Salmo 127:3", "Nacimiento de un hijo")
#fondo("Y todos tus hijos serán enseñados de Jehová; y multiplicará la paz de tus hijos.", "Isaías 54:13", "Preocupación por mis hijos")
#fondo("Echando toda vuestra solicitud en él, porque él tiene cuidado de vosotros.", "1 Pedro 5:7", "Ansiedad")
#fondo("No temas, que yo soy contigo; no desmayes, que yo soy tu Dios que te esfuerzo: siempre te ayudaré, siempre te sustentaré con la diestra de mi justicia.", "Isaías 41:10", "Miedo")
#fondo("¿Por qué te abates, oh alma mía, Y te conturbas en mí? Espera á Dios; porque aun le tengo de alabar Por las saludes de su presencia.", "Salmo 42:5", "Desánimo y tristeza profunda")
#fondo("Y el Dios de esperanza os llene de todo gozo y paz creyendo, para que abundéis en esperanza por la virtud del Espíritu Santo.", "Romanos 15:13", "Sin esperanza")
#fondo("Estad quietos, y conoced que yo soy Dios: Ensalzado he de ser entre las gentes, ensalzado seré en la tierra.", "Salmo 46:10", "Estrés y presión")
#fondo("Venid á mí todos los que estáis trabajados y cargados, que yo os haré descansar.", "Mateo 11:28", "Cansancio")
#fondo("Si confesamos nuestros pecados, él es fiel y justo para que nos perdone nuestros pecados, y nos limpie de toda maldad.", "1 Juan 1:9", "Culpa y arrepentimiento")
#fondo("Porque en mis ojos fuiste de grande estima, fuiste honorable, y yo te amé: daré pues hombres por ti, y naciones por tu alma.", "Isaías 43:4", "Vergüenza y baja autoestima")
#fondo("El corazón apacible es vida de las carnes: Mas la envidia, pudrimiento de huesos.", "Proverbios 14:30", "Envidia y comparación")
#fondo("Mas él da mayor gracia. Por esto dice: Dios resiste á los soberbios, y da gracia á los humildes.", "Santiago 4:6", "Orgullo y humildad")
#fondo("…yo he venido para que tengan vida, y para que la tengan en abundancia.", "Juan 10:10", "Aburrimiento y vacío")
#fondo("Has tornado mi endecha en baile; Desataste mi saco, y ceñísteme de alegría.", "Salmo 30:11", "Alivio")
#fondo("La paz os dejo, mi paz os doy: no como el mundo la da, yo os la doy. No se turbe vuestro corazón, ni tenga miedo.", "Juan 14:27", "Paz interior")
#fondo("Y luego el padre del muchacho dijo clamando: Creo, ayuda mi incredulidad.", "Marcos 9:24", "Dudas")
#fondo("Y sabemos que á los que á Dios aman, todas las cosas les ayudan á bien, es á saber, á los que conforme al propósito son llamados.", "Romanos 8:28", "Pruebas")
#fondo("Aguarda á Jehová; Esfuérzate, y aliéntese tu corazón: Sí, espera á Jehová.", "Salmo 27:14", "Paciencia y espera")
#fondo("Jehová el que hace justicia y derecho á todos los que padecen violencia.", "Salmo 103:6", "Injusticia o maltrato")
#fondo("Mi Dios, pues, suplirá todo lo que os falta conforme á sus riquezas en gloria en Cristo Jesús.", "Filipenses 4:19", "Dinero")
#fondo("Fíate de Jehová de todo tu corazón, Y no estribes en tu prudencia. Reconócelo en todos tus caminos, Y él enderezará tus veredas.", "Proverbios 3:5-6", "Decisiones y propósito")
#fondo("No os ha tomado tentación, sino humana: mas fiel es Dios, que no os dejará ser tentados más de lo que podéis llevar; antes dará también juntamente con la tentación la salida, para que podáis aguantar.", "1 Corintios 10:13", "Tentación y vicios")
#fondo("Porque yo sé los pensamientos que tengo acerca de vosotros, dice Jehová, pensamientos de paz, y no de mal, para daros el fin que esperáis.", "Jeremías 29:11", "Cumpleaños")
#fondo("Éste es el día que hizo Jehová Nos gozaremos y alegraremos en él.", "Salmo 118:24", "Alegría y celebración")
#fondo("Dad gracias en todo; porque ésta es la voluntad de Dios para con vosotros en Cristo Jesús.", "1 Tesalonicenses 5:18", "Gratitud")
#fondo("Los cielos cuentan la gloria de Dios, Y la expansión denuncia la obra de sus manos.", "Salmo 19:1", "Admiración y asombro")
#fondo("Porque siete veces cae el justo, y se torna á levantar; Mas los impíos caerán en el mal.", "Proverbios 24:16", "Fracaso")
#fondo("Todo lo puedo en Cristo que me fortalece.", "Filipenses 4:13", "Motivación y superación personal")
#tarjeta("Cercano está Jehová á los quebrantados de corazón; Y salvará á los contritos de espíritu.", "Salmo 34:18", "Tristeza y duelo")
#tarjeta("Dícele Jesús: Yo soy la resurrección y la vida: el que cree en mí, aunque esté muerto, vivirá. Y todo aquel que vive y cree en mí, no morirá eternamente. ¿Crees esto?", "Juan 11:25-26", "Miedo a la muerte")
#tarjeta("Es por la misericordia de Jehová que no somos consumidos, porque nunca decayeron sus misericordias. Nuevas son cada mañana; grande es tu fidelidad.", "Lamentaciones 3:22-23", "Nostalgia")
#tarjeta("…he aquí, yo estoy con vosotros todos los días, hasta el fin del mundo. Amén.", "Mateo 28:20", "Soledad")
#tarjeta("¿Olvidaráse la mujer de lo que parió, para dejar de compadecerse del hijo de su vientre? Aunque se olviden ellas, yo no me olvidaré de ti.", "Isaías 49:15", "Rechazo y abandono")
#tarjeta("Sáname, oh Jehová, y seré sano; sálvame, y seré salvo: porque tú eres mi alabanza.", "Jeremías 17:14", "Enfermedad")
#tarjeta("Él sana á los quebrantados de corazón, Y liga sus heridas.", "Salmo 147:3", "Me dejó mi pareja")
#tarjeta("Porque yo Jehová soy tu Dios, que te ase de tu mano derecha, y te dice: No temas, yo te ayudé.", "Isaías 41:13", "Me separé de mi esposa o esposo")
#tarjeta("Aunque mi padre y mi madre me dejaran, Jehová con todo me recogerá.", "Salmo 27:10", "Traición")
#tarjeta("Sufriéndoos los unos á los otros, y perdonándoos los unos á los otros si alguno tuviere queja del otro: de la manera que Cristo os perdonó, así también hacedlo vosotros.", "Colosenses 3:13", "Necesito perdonar")
#tarjeta("La blanda respuesta quita la ira: Mas la palabra áspera hace subir el furor.", "Proverbios 15:1", "Enojo")
#tarjeta("Y sobre todas estas cosas vestíos de caridad, la cual es el vínculo de la perfección.", "Colosenses 3:14", "Amor y matrimonio")
#tarjeta("En amor no hay temor; mas el perfecto amor echa fuera el temor: porque el temor tiene pena. De donde el que teme, no está perfecto en el amor.", "1 Juan 4:18", "Celos de pareja")
#tarjeta("Gozaos con los que se gozan: llorad con los que lloran.", "Romanos 12:15", "Compasión")
#tarjeta("He aquí, heredad de Jehová son los hijos: Cosa de estima el fruto del vientre.", "Salmo 127:3", "Nacimiento de un hijo")
#tarjeta("Y todos tus hijos serán enseñados de Jehová; y multiplicará la paz de tus hijos.", "Isaías 54:13", "Preocupación por mis hijos")
#tarjeta("Echando toda vuestra solicitud en él, porque él tiene cuidado de vosotros.", "1 Pedro 5:7", "Ansiedad")
#tarjeta("No temas, que yo soy contigo; no desmayes, que yo soy tu Dios que te esfuerzo: siempre te ayudaré, siempre te sustentaré con la diestra de mi justicia.", "Isaías 41:10", "Miedo")
#tarjeta("¿Por qué te abates, oh alma mía, Y te conturbas en mí? Espera á Dios; porque aun le tengo de alabar Por las saludes de su presencia.", "Salmo 42:5", "Desánimo y tristeza profunda")
#tarjeta("Y el Dios de esperanza os llene de todo gozo y paz creyendo, para que abundéis en esperanza por la virtud del Espíritu Santo.", "Romanos 15:13", "Sin esperanza")
#tarjeta("Estad quietos, y conoced que yo soy Dios: Ensalzado he de ser entre las gentes, ensalzado seré en la tierra.", "Salmo 46:10", "Estrés y presión")
#tarjeta("Venid á mí todos los que estáis trabajados y cargados, que yo os haré descansar.", "Mateo 11:28", "Cansancio")
#tarjeta("Si confesamos nuestros pecados, él es fiel y justo para que nos perdone nuestros pecados, y nos limpie de toda maldad.", "1 Juan 1:9", "Culpa y arrepentimiento")
#tarjeta("Porque en mis ojos fuiste de grande estima, fuiste honorable, y yo te amé: daré pues hombres por ti, y naciones por tu alma.", "Isaías 43:4", "Vergüenza y baja autoestima")
#tarjeta("El corazón apacible es vida de las carnes: Mas la envidia, pudrimiento de huesos.", "Proverbios 14:30", "Envidia y comparación")
#tarjeta("Mas él da mayor gracia. Por esto dice: Dios resiste á los soberbios, y da gracia á los humildes.", "Santiago 4:6", "Orgullo y humildad")
#tarjeta("…yo he venido para que tengan vida, y para que la tengan en abundancia.", "Juan 10:10", "Aburrimiento y vacío")
#tarjeta("Has tornado mi endecha en baile; Desataste mi saco, y ceñísteme de alegría.", "Salmo 30:11", "Alivio")
#tarjeta("La paz os dejo, mi paz os doy: no como el mundo la da, yo os la doy. No se turbe vuestro corazón, ni tenga miedo.", "Juan 14:27", "Paz interior")
#tarjeta("Y luego el padre del muchacho dijo clamando: Creo, ayuda mi incredulidad.", "Marcos 9:24", "Dudas")
#tarjeta("Y sabemos que á los que á Dios aman, todas las cosas les ayudan á bien, es á saber, á los que conforme al propósito son llamados.", "Romanos 8:28", "Pruebas")
#tarjeta("Aguarda á Jehová; Esfuérzate, y aliéntese tu corazón: Sí, espera á Jehová.", "Salmo 27:14", "Paciencia y espera")
#tarjeta("Jehová el que hace justicia y derecho á todos los que padecen violencia.", "Salmo 103:6", "Injusticia o maltrato")
#tarjeta("Mi Dios, pues, suplirá todo lo que os falta conforme á sus riquezas en gloria en Cristo Jesús.", "Filipenses 4:19", "Dinero")
#tarjeta("Fíate de Jehová de todo tu corazón, Y no estribes en tu prudencia. Reconócelo en todos tus caminos, Y él enderezará tus veredas.", "Proverbios 3:5-6", "Decisiones y propósito")
#tarjeta("No os ha tomado tentación, sino humana: mas fiel es Dios, que no os dejará ser tentados más de lo que podéis llevar; antes dará también juntamente con la tentación la salida, para que podáis aguantar.", "1 Corintios 10:13", "Tentación y vicios")
#tarjeta("Porque yo sé los pensamientos que tengo acerca de vosotros, dice Jehová, pensamientos de paz, y no de mal, para daros el fin que esperáis.", "Jeremías 29:11", "Cumpleaños")
#tarjeta("Éste es el día que hizo Jehová Nos gozaremos y alegraremos en él.", "Salmo 118:24", "Alegría y celebración")
#tarjeta("Dad gracias en todo; porque ésta es la voluntad de Dios para con vosotros en Cristo Jesús.", "1 Tesalonicenses 5:18", "Gratitud")
#tarjeta("Los cielos cuentan la gloria de Dios, Y la expansión denuncia la obra de sus manos.", "Salmo 19:1", "Admiración y asombro")
#tarjeta("Porque siete veces cae el justo, y se torna á levantar; Mas los impíos caerán en el mal.", "Proverbios 24:16", "Fracaso")
#tarjeta("Todo lo puedo en Cristo que me fortalece.", "Filipenses 4:13", "Motivación y superación personal")
