# -*- coding: utf-8 -*-
"""Contenido nuevo de la guía (v2): pasajes añadidos y explicación sencilla de cada pasaje.

EXTRA: pasajes que se añaden a los estados que tenían menos de 4 (texto: Reina-Valera 1909, fuente SpaRV).
SENCILLO: "En palabras sencillas", una frase clara para entender cada pasaje sin conocimientos previos.
"""

EXTRA = {
    'cansancio': ['2 Corintios 4:16'],
    'gratitud': ['Salmo 107:1'],
    'separacion': ['2 Corintios 1:3-4'],
    'enojo': ['Proverbios 16:32'],
    'perdon': ['Mateo 18:21-22'],
    'desanimo': ['Salmo 3:3', 'Salmo 143:7-8'],
    'esperanza': ['Romanos 5:3-5'],
    'dinero': ['Mateo 6:31-33'],
    'enfermedad': ['2 Corintios 12:9'],
    'estres': ['Marcos 6:31'],
    'envidia': ['Gálatas 5:26'],
    'verguenza': ['Sofonías 3:17'],
    'alegria': ['Nehemías 8:10'],
    'amor': ['Cantares 8:6-7', 'Colosenses 3:14'],
    'paz': ['Salmo 29:11', 'Juan 16:33'],
    'decisiones': ['Isaías 30:21'],
    'injusticia': ['Salmo 103:6', 'Salmo 9:9'],
    'rechazo': ['Isaías 53:3'],
    'hijos': ['Jeremías 31:16-17', 'Isaías 44:3'],
    'fracaso': ['Lucas 5:4-6'],
    'paciencia': ['Habacuc 2:3', 'Romanos 12:12'],
    'celos': ['Filipenses 4:8'],
    'alivio': ['Salmo 126:5-6'],
    'asombro': ['Romanos 11:33'],
    'aburrimiento': ['Juan 10:10'],
}

SENCILLO = {
    # Tristeza y duelo
    'Salmo 23:1-6': 'Dios te cuida como un pastor a sus ovejas. Aun en el momento más oscuro, no caminas solo.',
    'Salmo 34:18': 'Cuando tienes el corazón roto, Dios no se aleja: se acerca.',
    'Mateo 5:4': 'Jesús promete consuelo a quien llora. Tu llanto no pasa desapercibido.',
    'Juan 14:1-3': 'Jesús prepara un hogar para los suyos. La muerte no es el final de la historia.',
    '1 Tesalonicenses 4:13-14': 'Puedes llorar, pero con esperanza: quienes mueren en Cristo volverán a la vida con él.',
    'Apocalipsis 21:4': 'Llegará el día en que Dios mismo secará tus lágrimas y ya no habrá muerte ni dolor.',
    # Nostalgia
    'Salmo 77:5-12': 'Quien escribe extraña el pasado y se siente lejos de Dios, pero decide recordar todo lo bueno que Él ya hizo.',
    'Salmo 137:1-4': 'El pueblo, lejos de su tierra, lloraba al recordarla. Extrañar está permitido.',
    'Eclesiastés 3:1-8': 'La vida tiene etapas: hay tiempo para llorar y tiempo para reír. Lo que ahora vives también es una etapa.',
    'Lamentaciones 3:21-23': 'Aun en medio de la pérdida, cada mañana Dios te ofrece su amor de nuevo.',
    'Filipenses 3:13-14': 'Pablo no vive atado al pasado: mira hacia adelante, hacia lo que Dios todavía tiene para él.',
    # Traición
    'Salmo 55:12-14': 'Duele más cuando la herida viene de alguien cercano. Dios entiende ese dolor.',
    'Salmo 27:10': 'Aunque las personas que más amas te fallen, Dios no te suelta.',
    'Génesis 50:20': 'José fue traicionado por sus hermanos, pero Dios convirtió ese mal en algo bueno.',
    'Mateo 26:47-50': 'Jesús también fue traicionado por un amigo, con un beso. Sabe lo que sientes.',
    'Lucas 23:34': 'Desde la cruz, Jesús pidió perdón para quienes lo lastimaban.',
    'Romanos 12:17-21': 'No respondas al mal con más mal. Deja la justicia en manos de Dios y vence con el bien.',
    # Cumpleaños
    'Salmo 139:13-16': 'Dios te formó con cuidado desde antes de nacer. Tu vida no es un accidente.',
    'Salmo 90:12': 'Pide sabiduría para aprovechar bien cada día que te queda.',
    'Salmo 103:1-5': 'Una invitación a agradecer todo lo bueno que Dios te ha dado.',
    'Números 6:24-26': 'Una bendición antigua: que Dios te cuide, te sonría y te dé paz.',
    'Jeremías 29:11': 'Dios tiene pensamientos de bien para ti y un futuro con esperanza.',
    # Nacimiento de un hijo
    'Salmo 127:3': 'Los hijos son un regalo de Dios.',
    'Salmo 139:13-14': 'Dios formó a tu bebé con cuidado y de manera maravillosa.',
    '1 Samuel 1:27-28': 'Ana oró por un hijo, Dios se lo concedió y ella se lo dedicó a Dios con gratitud.',
    'Lucas 1:57-58': 'Cuando nació Juan, vecinos y familia se alegraron con Elisabet. Un nacimiento se celebra en comunidad.',
    'Proverbios 22:6': 'Lo que enseñas a un niño lo acompaña toda la vida.',
    # Ansiedad
    'Filipenses 4:6-7': 'No cargues con la preocupación: díselo a Dios y su paz cuidará tu mente y tu corazón.',
    '1 Pedro 5:7': 'Entrega a Dios lo que te angustia, porque a Él le importas.',
    'Mateo 6:25-34': 'Si Dios cuida de las aves y las flores, también cuidará de ti. Vive un día a la vez.',
    'Salmo 94:19': 'Cuando los pensamientos se amontonan, el consuelo de Dios alegra el alma.',
    # Miedo
    'Isaías 41:10': 'No tengas miedo: Dios está contigo, te da fuerza y te sostiene.',
    'Josué 1:9': 'Dios te pide valor porque Él va contigo a dondequiera que vayas.',
    'Salmo 56:3-4': 'Cuando tengo miedo, decido confiar en Dios.',
    '2 Timoteo 1:7': 'Dios no te dio un espíritu de miedo, sino de fuerza, amor y buen juicio.',
    # Soledad
    'Salmo 25:16-18': 'Alguien que se sentía solo le pide a Dios que lo mire y lo acompañe. Tú también puedes hacerlo.',
    'Deuteronomio 31:8': 'Dios va delante de ti y nunca te deja.',
    'Salmo 68:6': 'Dios da una familia a quien está solo.',
    'Mateo 28:20': 'Jesús promete estar contigo todos los días, hasta el fin.',
    # Cansancio
    'Mateo 11:28-30': 'Jesús invita a los cansados a ir a Él para encontrar descanso.',
    'Isaías 40:29-31': 'Cuando te quedas sin fuerzas, Dios renueva las de quien confía en Él.',
    'Salmo 121:1-8': 'Tu ayuda viene de Dios, que no se duerme y te cuida de día y de noche.',
    '2 Corintios 4:16': 'Aunque por fuera te desgastes, por dentro Dios te renueva cada día.',
    # Gratitud
    'Salmo 100:1-5': 'Una invitación a alegrarte y dar gracias porque Dios es bueno y fiel.',
    'Salmo 136:1': 'Da gracias a Dios: su amor dura para siempre.',
    '1 Tesalonicenses 5:18': 'En toda situación hay algo por lo que dar gracias.',
    'Salmo 107:1': 'Dios es bueno y su misericordia no se acaba.',
    # Dudas
    'Marcos 9:24': '"Creo, pero ayúdame en mi falta de fe": se puede orar con dudas.',
    'Juan 20:24-29': 'Tomás dudó, y Jesús no lo rechazó: se le acercó y le mostró sus heridas.',
    'Salmo 13:1-6': 'El salmista pregunta "¿hasta cuándo?" y termina confiando. Puedes hablarle a Dios con sinceridad.',
    'Hebreos 11:1': 'La fe es confiar en lo que todavía no ves.',
    # Me dejó mi pareja
    'Salmo 147:3': 'Dios sana los corazones rotos y venda sus heridas.',
    'Isaías 43:1-2': 'Dios te llama por tu nombre y promete acompañarte cuando pases por aguas profundas.',
    'Salmo 30:5': 'El llanto puede durar una noche, pero en la mañana vuelve la alegría.',
    'Jeremías 31:3': 'Dios te ama con un amor que no se termina.',
    # Separación
    'Salmo 55:22': 'Entrega tu carga a Dios: Él te sostendrá.',
    'Isaías 54:4': 'No tienes que vivir con vergüenza: Dios te ofrece un nuevo comienzo.',
    'Isaías 41:13': 'Dios te toma de la mano y te dice: no temas, yo te ayudo.',
    '2 Corintios 1:3-4': 'Dios te consuela en tu dolor, y con el tiempo podrás consolar a otros.',
    # Enojo
    'Efesios 4:26-27': 'Enojarse no es pecado, pero no dejes que el enojo dure y te domine.',
    'Proverbios 15:1': 'Una respuesta amable calma la pelea; una palabra dura la enciende.',
    'Santiago 1:19-20': 'Escucha más, habla menos y tarda en enojarte.',
    'Proverbios 16:32': 'Vale más quien controla su enojo que quien conquista una ciudad.',
    # Culpa
    '1 Juan 1:9': 'Si reconoces tus errores ante Dios, Él te perdona y te limpia.',
    'Salmo 32:1-2': 'Qué alivio es saberse perdonado.',
    'Salmo 103:12': 'Dios aleja tus pecados de ti tanto como el oriente está del occidente.',
    'Romanos 8:1': 'Quien está en Cristo ya no está condenado.',
    # Perdonar
    'Efesios 4:31-32': 'Suelta la amargura y perdona, como Dios te perdonó a ti.',
    'Colosenses 3:13': 'Sopórtense y perdónense unos a otros, como el Señor los perdonó.',
    'Mateo 6:14-15': 'Perdonar a otros va de la mano con recibir el perdón de Dios.',
    'Mateo 18:21-22': 'Pedro preguntó cuántas veces perdonar; Jesús le respondió: siempre.',
    # Desánimo
    'Salmo 42:5': 'El salmista le habla a su propia alma triste y la anima a esperar en Dios.',
    'Salmo 40:1-2': 'Dios escuchó, sacó al salmista del pozo y puso sus pies sobre roca firme.',
    'Salmo 3:3': 'Dios es tu escudo y quien te levanta la cabeza cuando estás abatido.',
    'Salmo 143:7-8': 'Cuando el espíritu desfallece, pide oír cada mañana el amor de Dios.',
    # Sin esperanza
    'Romanos 15:13': 'Dios es fuente de esperanza y puede llenarte de alegría y paz.',
    'Lamentaciones 3:25-26': 'Es bueno esperar en silencio la ayuda de Dios: Él es bueno con quien lo busca.',
    'Salmo 31:24': 'Ten valor: Dios fortalece el corazón de quien espera en Él.',
    'Romanos 5:3-5': 'El sufrimiento puede producir paciencia, carácter y una esperanza que no defrauda.',
    # Dinero
    'Filipenses 4:19': 'Dios suplirá lo que de verdad necesitas.',
    'Salmo 37:25': 'Quien escribe, ya anciano, nunca vio al justo abandonado.',
    'Proverbios 16:3': 'Pon tus planes y tu trabajo en manos de Dios.',
    'Mateo 6:31-33': 'Busca primero a Dios; Él sabe lo que necesitas para vivir.',
    # Enfermedad
    'Salmo 41:3': 'Dios sostiene a quien está enfermo en su cama.',
    'Jeremías 17:14': 'Una oración sencilla: sáname, Señor, y seré sanado.',
    'Santiago 5:15': 'La oración hecha con fe ayuda al enfermo, y Dios lo levanta.',
    '2 Corintios 12:9': 'Cuando eres débil, la fuerza de Dios se nota más en ti.',
    # Estrés
    'Salmo 46:1-2': 'Dios es tu refugio y tu fuerza, aunque todo tiemble a tu alrededor.',
    'Salmo 46:10': 'Detente, respira y recuerda que Dios está en control.',
    'Isaías 26:3': 'Dios guarda en paz a quien confía en Él.',
    'Marcos 6:31': 'Jesús invitó a sus amigos, agotados, a apartarse y descansar un poco.',
    # Envidia
    'Salmo 37:1': 'No te amargues mirando a quienes parecen tener éxito haciendo el mal.',
    'Proverbios 14:30': 'Un corazón en paz da vida; la envidia consume por dentro.',
    '1 Timoteo 6:6': 'Estar contento con lo que tienes es una gran riqueza.',
    'Gálatas 5:26': 'No vivas compitiendo ni comparándote con los demás.',
    # Vergüenza
    'Isaías 43:4': 'A los ojos de Dios eres valioso y amado.',
    '1 Samuel 16:7': 'La gente mira las apariencias; Dios mira el corazón.',
    'Efesios 2:10': 'Eres obra de Dios, hecho con un propósito.',
    'Sofonías 3:17': 'Dios se alegra por ti con cantos.',
    # Tentación
    '1 Corintios 10:13': 'Ninguna tentación es más fuerte que tú con la ayuda de Dios: siempre hay una salida.',
    'Santiago 4:7': 'Acércate a Dios y resiste el mal: el mal huirá de ti.',
    'Filipenses 4:13': 'Con la fuerza que Cristo te da, puedes enfrentarlo.',
    'Gálatas 6:9': 'No te canses de hacer el bien: a su tiempo verás el fruto.',
    # Alegría
    'Salmo 118:24': 'Hoy es un día que Dios hizo: disfrútalo.',
    'Filipenses 4:4': 'Alégrate en el Señor siempre.',
    'Salmo 126:3': 'Dios ha hecho grandes cosas por nosotros, y eso nos alegra.',
    'Nehemías 8:10': 'La alegría que viene de Dios te da fuerza.',
    # Amor y matrimonio
    '1 Corintios 13:4-7': 'Así es el amor verdadero: paciente, bondadoso, sin envidia ni orgullo, y siempre espera.',
    'Eclesiastés 4:9-10': 'Dos son mejor que uno: si uno cae, el otro lo levanta.',
    'Cantares 8:6-7': 'El amor verdadero es fuerte como la muerte y ni las muchas aguas lo apagan.',
    'Colosenses 3:14': 'El amor ("caridad" en esta traducción) es lo que mantiene todo unido.',
    # Paz interior
    'Juan 14:27': 'Jesús te deja una paz distinta a la del mundo: que tu corazón no tenga miedo.',
    'Salmo 4:8': 'Puedes acostarte y dormir tranquilo, porque Dios te cuida.',
    'Salmo 29:11': 'Dios da fuerza y bendice con paz a su pueblo.',
    'Juan 16:33': 'En el mundo habrá problemas, pero Jesús venció al mundo.',
    # Decisiones
    'Proverbios 3:5-6': 'Confía en Dios más que en tu propia opinión, y Él enderezará tu camino.',
    'Salmo 32:8': 'Dios promete enseñarte el camino y aconsejarte.',
    'Santiago 1:5': 'Si te falta sabiduría, pídesela a Dios: Él la da con generosidad.',
    'Isaías 30:21': 'Cuando dudes entre dos caminos, escucharás: "Este es el camino, anda por él".',
    # Injusticia
    'Mateo 5:10-12': 'Quien sufre por hacer lo correcto no está olvidado: Dios lo ve y lo recompensa.',
    'Salmo 37:5-6': 'Pon tu causa en manos de Dios: Él hará brillar la verdad.',
    'Salmo 103:6': 'Dios hace justicia a todos los que sufren violencia.',
    'Salmo 9:9': 'Dios es refugio para el oprimido en tiempos difíciles.',
    # Rechazo
    'Isaías 49:15': 'Aunque una madre olvidara a su hijo, Dios no te olvidaría.',
    'Juan 6:37': 'Jesús no rechaza a nadie que se acerca a Él.',
    'Romanos 8:38-39': 'Nada puede separarte del amor de Dios.',
    'Isaías 53:3': 'Jesús también fue despreciado y rechazado. Conoce ese dolor.',
    # Pruebas
    'Santiago 1:2-4': 'Las pruebas pueden hacerte más fuerte y más paciente.',
    'Romanos 8:28': 'Dios puede usar todo, incluso lo malo, para tu bien.',
    '2 Corintios 4:8-9': 'Atribulados, pero no aplastados; derribados, pero no destruidos.',
    'Salmo 34:19': 'Quien sigue a Dios tendrá problemas, pero Dios lo librará de todos.',
    # Preocupación por mis hijos
    'Isaías 54:13': 'Dios promete enseñar a tus hijos y darles paz.',
    'Lucas 15:20': 'El padre esperaba al hijo perdido y corrió a abrazarlo cuando volvió.',
    'Jeremías 31:16-17': 'No llores más: hay esperanza, tus hijos volverán.',
    'Isaías 44:3': 'Dios promete derramar su Espíritu y su bendición sobre tus hijos.',
    # Fracaso
    'Proverbios 24:16': 'El justo puede caer siete veces, y vuelve a levantarse.',
    'Miqueas 7:8': 'Aunque caí, me levantaré; aunque esté en oscuridad, Dios es mi luz.',
    'Salmo 37:23-24': 'Aunque tropieces, no quedarás en el suelo: Dios te sostiene de la mano.',
    'Lucas 5:4-6': 'Pedro pescó toda la noche sin nada; con Jesús, las redes se llenaron.',
    # Paciencia
    'Salmo 27:14': 'Espera en Dios, ten valor y no te rindas.',
    'Salmo 37:7': 'Calla ante Dios y espera con paciencia.',
    'Habacuc 2:3': 'Lo que Dios prometió llegará a su tiempo, aunque parezca tardar.',
    'Romanos 12:12': 'Alégrate en la esperanza, aguanta en la prueba y no dejes de orar.',
    # Motivación
    'Isaías 40:31': 'Quien espera en Dios recupera fuerzas, como el águila que vuela alto.',
    'Colosenses 3:23': 'Haz todo con ganas, como si lo hicieras para Dios.',
    'Eclesiastés 9:10': 'Lo que te toque hacer, hazlo con todas tus fuerzas.',
    'Salmo 37:4': 'Disfruta de Dios, y Él cumplirá los deseos de tu corazón.',
    # Compasión
    'Mateo 9:36': 'Jesús sintió compasión al ver a la gente cansada y sin rumbo.',
    'Romanos 12:15': 'Alégrate con los que están alegres y llora con los que lloran.',
    'Gálatas 6:2': 'Ayuden a llevar las cargas de los demás.',
    'Lucas 6:36': 'Sean compasivos, como su Padre es compasivo.',
    # Orgullo
    'Proverbios 16:18': 'El orgullo va antes de la caída.',
    'Santiago 4:6': 'Dios se opone al orgulloso y ayuda al humilde.',
    'Filipenses 2:3': 'Considera a los demás como más importantes que tú.',
    '1 Pedro 5:6': 'Humíllate ante Dios y Él te levantará a su tiempo.',
    # Miedo a la muerte
    'Juan 11:25-26': 'Jesús es la resurrección y la vida: quien cree en Él vivirá aunque muera.',
    '1 Corintios 15:55': 'La muerte ya no tiene la última palabra.',
    'Filipenses 1:21': 'Para Pablo, vivir es Cristo y morir es ganancia, porque estará con Él.',
    'Salmo 116:15': 'La muerte de quienes aman a Dios es valiosa para Él.',
    # Celos
    'Proverbios 27:4': 'Los celos pueden ser más destructivos que la ira.',
    'Salmo 139:23-24': 'Pídele a Dios que revise tu corazón y te guíe.',
    '1 Juan 4:18': 'El amor verdadero echa fuera el miedo.',
    'Filipenses 4:8': 'Llena tu mente de lo que es verdadero, bueno y digno.',
    # Alivio
    'Salmo 30:11': 'Dios cambió el llanto en baile y la tristeza en alegría.',
    'Salmo 116:7': 'Alma mía, descansa: Dios te ha tratado bien.',
    'Salmo 34:4': 'Busqué a Dios, me respondió y me libró de mis miedos.',
    'Salmo 126:5-6': 'Los que sembraron con lágrimas cosecharán con alegría.',
    # Asombro
    'Salmo 8:3-4': 'Al ver el cielo y las estrellas, el salmista se asombra de que Dios se acuerde de nosotros.',
    'Salmo 19:1': 'El cielo cuenta la grandeza de Dios.',
    'Salmo 104:24': 'Qué variadas y sabias son las obras de Dios.',
    'Romanos 11:33': 'La sabiduría de Dios es tan profunda que no la terminamos de entender.',
    # Aburrimiento
    'Eclesiastés 3:12-13': 'Disfrutar la comida, el trabajo y hacer el bien es un regalo de Dios.',
    'Salmo 90:14': 'Pide que el amor de Dios te llene cada mañana para vivir con alegría.',
    'Salmo 16:11': 'Junto a Dios hay una alegría completa.',
    'Juan 10:10': 'Jesús vino a darte una vida plena, no una vida vacía.',
}
