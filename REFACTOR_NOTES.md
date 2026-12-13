# Reestructuración del dragón en módulos (rama `refactor/modular-dragon`)

La app hacía lo mismo que antes, pero casi todo estaba en un solo archivo
(`app.py`, 495 líneas). Ahora cada parte vive en su propio módulo, para
que si falla algo se toque solo esa parte.

## Mapa de los módulos

| Parte | Archivo | Qué contiene |
|---|---|---|
| Textos | `data/translations.py` | Textos en francés, español e inglés |
| Preguntas | `data/questions.py` | Las 10 misiones del Gremio y el código secreto |
| Guardado | `data/storage.py` | Leer y guardar los CSV (`dragones_db.csv`, `grimorio_db.csv`) |
| Juego | `core/game.py` | XP, evolución del dragón y `ganar_xp()` |
| Voz | `core/audio.py` | Texto a voz (gTTS) |
| Imágenes | `ui/images.py` | Carga de los PNG del huevo y el bebé |
| Apariencia | `ui/styles.py` | CSS: colores, botones, barra de XP y animación |
| Orquestador | `app.py` | Solo las pantallas (login, incubadora, guarida, gremio, grimorio) |

## Qué no se ha tocado

- `main` sigue intacta. Todo está en la rama `refactor/modular-dragon`.
- El comportamiento visible es el mismo: mismo login, mismas preguntas,
  mismos XP (20 por misión, 100 el código secreto, 10 el grimorio),
  mismas etapas de evolución y mismo guardado en CSV.
- `requirements.txt` no cambia.
- Los archivos de Firebase (`data/database.py` y `core/state_manager.py`)
  siguen en el repositorio, pero **app.py nunca los usa**: guardan los
  datos en la nube con otro modelo de usuario distinto al de los CSV.
  No se han mezclado con esta versión. Si algún día se quiere guardar
  en la nube, ese cambio se haría solo en `data/storage.py`.
- El `ui/styles.py` anterior pertenecía a esa versión de Firebase y
  tampoco lo usaba `app.py`; se ha sustituido por el estilo real de la
  app. El contenido antiguo sigue visible en la rama `main`.
- El `ui/components.py` anterior tampoco se usa y no se ha tocado.

## Imágenes y movimiento

- Se conservan los PNG reales del huevo y el bebé (fuego, agua y planta).
- El CSS los hace flotar suavemente (suben y bajan con un leve balanceo)
  y hay una clase `dragon-evolve` que añade un brillo corto al evolucionar.
  No se usan GIF: el movimiento lo hace el CSS y pesa mucho menos.
- **Pendiente:** las etapas de 300 XP en adelante (joven, adulto y
  legendario) todavía se muestran con emoticonos (🦖, 🐲, 🐉) porque no
  hay imágenes reales para ellas. Cuando Sergio añada esos PNG, solo hay
  que cambiar `get_dragon_visual()` en `core/game.py`.

## Revisión del carácter "2€"

Se revisó la opción de la misión de números: en `main` ya está bien
escrita como "2€" (sin caracteres extraños), así que no hizo falta
corregir nada.

## Cómo probarlo antes de fusionar

```bash
git checkout refactor/modular-dragon
streamlit run app.py
```

Comprobar: entrar con un nombre, crear el dragón, responder una misión
(la correcta suma 20 XP), escribir en el grimorio (+10 XP) y salir y
volver a entrar: el progreso debe seguir ahí, como antes.

Verificado en local antes de subir: todos los archivos `.py` compilan
(`python -m py_compile`) y una prueba automática comprobó que `app.py`
se ejecuta, que las 10 misiones son válidas, que el CSV guarda y carga
bien y que la evolución huevo → bebé → joven → adulto → legendario es
la misma que en `main`.

## Actualización visual e imágenes completas (13 de diciembre de 2026)

- Las cinco etapas tienen imagen real para las tres familias:
  huevo, bebé, joven, adulto y legendario de fuego, agua y planta.
  Ya no se usan emoticonos para joven, adulto ni legendario.
- Las nueve ilustraciones nuevas (`joven_*.svg`, `adulto_*.svg` y
  `legendario_*.svg`) siguen el estilo de los bebés originales y
  diferencian cada familia en algo más que el color: lava y brasas
  en fuego; olas, burbujas, coral y perlas en agua; hojas, ramas y
  flores en planta. Llevan la imagen optimizada incrustada en el SVG
  para que Streamlit las cargue sin enlaces externos.
- Fondo nuevo de hábitat al atardecer (degradado azul-violeta,
  estrellas y montañas con CSS), tarjetas tipo guarida claras con
  borde dorado y textos oscuros fuertes en tarjetas, campos,
  opciones y barra lateral, también sin pulsar ni seleccionar.
- El dragón se muestra más grande, adaptable al móvil, flotando
  suavemente. Cuando la etapa cambia desde la última visita a la
  guarida, se añade un brillo dorado de evolución y globos.
- La guarida indica cuántos XP faltan para la siguiente evolución.
- No cambian las misiones, los XP, las etapas, el guardado CSV ni
  `main`: todo sigue en la rama `refactor/modular-dragon` para que
  Sergio lo pruebe en Streamlit antes de decidir si se fusiona.

## Dragón vivo, seguimiento y panel del profesor (13 de diciembre de 2026)

- El dragón ya no solo flota: respira, se balancea como si moviera la
  cabeza, desprende partículas de su elemento (brasas, burbujas u
  hojas) y cada pocos segundos agacha la cabeza y lanza un soplo de
  fuego, agua u hojas. El huevo se mece y desprende partículas, sin
  soplo. Todo con CSS, sin GIF, y se desactiva si el aparato pide
  reducir el movimiento.
- Entrada por alias (número de lista), código de clase y código
  personal de recuperación generado al crear el dragón. Solo se guarda
  la huella del código, sin nombres reales ni correos de menores.
- Cada respuesta queda registrada con fecha, misión, respuesta,
  acierto, intento y XP. Una misión solo da XP la primera vez que se
  supera; fallar permite reintentar tras la explicación. El grimorio
  da XP una vez al día.
- Panel del profesor en la barra lateral, protegido por la contraseña
  `prof_password` de los Secrets de Streamlit (sin contraseña por
  defecto): métricas, tabla de alumnos, análisis por misión con el
  error más frecuente, detalle por alumno y descargas en Excel y CSV.
- Guardado local en CSV y copia opcional a Firebase Firestore si se
  configura `firebase_service_account` en Secrets. Ver
  `docs/GUARDADO_Y_PROFESOR.md` y `firebase/firestore.rules`.
- `main` sigue intacta; todo va en `refactor/modular-dragon` para que
  Sergio lo pruebe antes de fusionar.

## Dragón integrado en el hábitat (13 de diciembre de 2026)

- Sergio prefiere que el huevo y el dragón no se vean como una imagen
  en una tarjeta, sino integrados en el hábitat, y algo más pequeños.
- Se generaron versiones `*_sin_fondo.svg` de las 15 imágenes con el
  fondo retirado y transparencia; los originales de Sergio y las
  ilustraciones de joven/adulto/legendario se conservan intactos.
- La escena ya no tiene fondo blanco, borde ni marco: solo el dragón
  con sombra suave en el suelo, resplandor de su elemento y tamaño
  reducido (275 px máximo).

## Mejoras propuestas, sin aplicar (13 de diciembre de 2026)

Ordenadas por impacto para clase y tribunal:

1. **Contenido por cursos y unidades**: hoy hay 10 misiones sueltas de
   temas mezclados. Pasar a bancos por curso (1º-4º ESO, Bachillerato)
   y unidad del libro, con nivel, competencia y explicación; el
   profesor activa qué unidad ve cada clase.
2. **Economía de XP alcanzable**: 10 misiones x 20 XP + código secreto
   no llegan ni a joven de forma sostenida y el legendario (1000 XP)
   es inalcanzable. Sesiones de 5 preguntas, repaso espaciado de
   fallos y misiones semanales para que la evolución dure el curso.
3. **Boutique con escamas** separadas del XP, como en la versión aula:
   personalizar sin frenar la evolución.
4. **Mural diario** de cómo se sienten y qué han aprendido, visible
   para el profesor por clase y fecha.
5. **Panel del profesor completo**: crear/activar misiones sin tocar
   código, restablecer el código personal de un alumno, archivar o
   reiniciar una clase con copia previa y modo demostración para el
   tribunal dentro de la zona del profesor.
6. **Motivación sin ranking público**: rachas, medallas por unidad y
   objetivo semanal de clase; evitar clasificaciones entre menores.
7. **Robustez**: guardar por alumno en Firestore en vez de sincronizar
   tablas enteras (dos alumnos a la vez pueden pisarse), retirar el
   código secreto del repositorio a Secrets, borrar módulos muertos
   (`data/database.py`, `core/state_manager.py`, `ui/components.py`),
   tests automáticos y versiones fijadas en requirements.
8. **Accesibilidad y móvil**: contraste, botones grandes, textos
   completos en francés/español/inglés sin frases sueltas en código y
   voz de preguntas dentro de cada misión, no escondida en la barra
   lateral.

## Mejoras aplicadas: dragón Tamagotchi (13 de diciembre de 2026)

Sergio aprobó todas las mejoras propuestas y pidió pensar el dragón
como un Tamagotchi que crece al alimentarlo con experiencia y
fortalece áreas con las actividades, con contenido propio por cursos
y unidades independiente de la app de JJOO.

- **Contenido por cursos y unidades**: 6 cursos (1º-4º ESO y
  1º-2º Bachillerato) x 2 unidades x 5 preguntas = 60 preguntas de
  francés con área (vocabulaire, grammaire, compréhension, culture),
  explicación y XP. Fuera el contenido mezclado de JJOO/ODS/mates.
  El profesor configura curso, unidad activa y objetivo semanal por
  código de clase; sin configurar, 1º ESO unidad 1.
- **Tamagotchi y XP alcanzable**: umbrales 60/180/420/800, sesiones
  de unidad, repaso de fallos con 10 XP, barras de áreas fortalecidas
  en la guarida, racha de días, medallas por unidad y objetivo
  semanal de clase. Sin ranking público.
- **Boutique**: escamas separadas del XP (se ganan al acertar),
  8 accesorios equipables que se ven sobre el dragón y 5 colores.
- **Mural diario**: cómo se siente hoy + qué ha aprendido, visible
  para el profesor por clase; conserva las entradas del grimorio.
- **Panel completo**: ranking solo para el profesor, configuración
  por clase, restablecer código personal, archivar clase con copia
  previa y modo demostración para el tribunal con datos de ejemplo.
- **Robustez**: Firestore escribe solo documentos cambiados, código
  secreto en Secrets (`secret_code`, desactivado si no está),
  módulos muertos retirados, tests en `tests/` y requirements con
  rangos. Compatibilidad con alumnos antiguos sin campos nuevos.
- `main` sigue intacta; todo en `refactor/modular-dragon`.

## Segunda ronda: escena viva y herramientas del profesor (13 dic 2026)

Sergio pidió seguir pensando mejoras visuales y técnicas para
sorprenderse al despertar, sin pedirle accesos.

- **Escena viva**: la guarida es un hábitat con cielo, suelo y sol o
  luna según la familia (lava, mar, bosque) y el momento del día en
  hora de España (mañana, día, atardecer, noche con estrellas). El
  dragón saluda en un bocadillo según los días sin venir, con hambre
  de aprender sin castigar, y la evolución tiene ceremonia con
  brillo y texto de celebración.
- **Mapa del viaje**: nodos de las unidades del curso con medalla,
  unidad actual y próximas, con progreso de misiones.
- **Entrada y adopción visuales**: los tres huevos meciéndose en la
  entrada y tarjetas de familia con su huevo y descripción al adoptar.
- **Boutique con vista previa en vivo** de accesorios y colores antes
  de comprar, y conjuntos completos con descuento.
- **Diploma del dragón en PDF** descargable desde la guarida, con
  alias, dragón, etapa, medallas y fecha, sin datos personales.
- **Repaso espaciado con fechas**: los fallos vuelven en 1, 3 y 7
  días; opciones barajadas de forma estable por alumno para no
  memorizar la posición de la respuesta.
- **Editor de preguntas del profesor**: añadir preguntas propias por
  curso/unidad/área desde el panel, activar/desactivar, importar y
  exportar CSV con plantilla; se guardan en la base de datos
  (`preguntas_profesor_db.csv` / colección `dragon_custom_questions`)
  y salen en las misiones de la clase sin tocar código.
- **Analíticas con gráficos**: % de acierto por semana, mural
  emocional agregado, alumnos inactivos más de 7 días y copia de
  seguridad completa en JSON.
- **Rendimiento**: ya no se incrustan las 15 imágenes en cada
  recarga; cada escena lleva solo la suya, cacheada en el servidor.
- **Accesibilidad**: tamaño de letra ajustable en la barra lateral,
  foco visible y movimiento reducido respetado también en lo nuevo.
- Tests ampliados a 15 y AppTest de todas las pantallas, incluido el
  modo demostración, con datos antiguos sin campos nuevos.
