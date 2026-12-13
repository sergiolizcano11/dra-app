# Guardado del progreso y panel del profesor

## Cómo entra cada alumno

1. **Alias**: por ejemplo `A07`, su número de lista. La correspondencia
   alias ↔ alumno la guarda el profesor fuera de la app.
2. **Código de clase**: lo da el profesor, por ejemplo `3E-2026`. Sirve
   para agrupar por curso y año en el panel.
3. **Código personal**: al crear el dragón, la app genera uno tipo
   `DR-XXXX-XXXX` y el alumno lo apunta. Para volver a entrar en su
   dragón lo necesita. En la base de datos solo se guarda su huella
   (hash), nunca el código en claro.

No se piden nombre real, apellidos, correo ni foto. Si un alumno pierde
su código, el profesor puede localizar su alias en el panel y decidir
en clase cómo recuperarlo; no hay recuperación automática por correo
porque no se guardan correos de menores.

## Qué se guarda

Tres tablas separadas, para poder analizar sin mezclar:

| Tabla | Contenido |
|---|---|
| Dragones | Alias, clase, nombre del dragón, elemento, XP, etapa derivada, alta y última actividad |
| Respuestas | Fecha, alias, clase, misión, pregunta, respuesta dada, respuesta correcta, acierto, número de intento y XP concedido |
| Grimorio | Fecha, alias, clase y reflexión escrita |

Una misión solo da XP la primera vez que se supera. Si se falla, se
puede reintentar tras la explicación y cada intento queda registrado:
el panel muestra así el progreso real, no solo el resultado final. El
grimorio da XP una vez al día.

## Local o nube

- **Sin configurar nada**: CSV locales. Sirve para probar, pero en
  Streamlit Cloud los archivos pueden perderse al reiniciar la app.
- **Con Firebase Firestore**: cada guardado se copia a la nube y al
  arrancar se lee de allí, así el progreso sobrevive a reinicios y a
  cambiar de aparato. Es la opción recomendada para clase y tribunal.

### Activar Firebase (una sola vez)

1. Crear un proyecto Firebase propio para el dragón, con Firestore en
   una región europea. Proyecto separado del de Juegos Olímpicos:
   datos de cada app aislados y explicación más limpia ante el tribunal.
2. En Firestore → Reglas, publicar `firebase/firestore.rules`: deniega
   todo acceso directo de clientes. Solo entra el servidor de Streamlit
   con la cuenta de servicio.
3. Generar la clave privada de la cuenta de servicio (JSON) y pegarla
   **solo** en los Secrets de Streamlit, nunca en GitHub ni en un chat:

```toml
prof_password = "la-contraseña-que-elija-el-profesor"
firebase_service_account = '''
PEGA AQUÍ TODO EL JSON DESCARGADO
'''
```

4. Reiniciar la app en Streamlit (**Manage app → Reboot app**) y crear
   un alumno de prueba. En el panel del profesor debe salir
   «Guardado en la nube activo».

La clave privada es como la llave maestra de la base de datos: quien la
tenga puede saltarse las reglas. Por eso vive solo en Secrets.

## Panel del profesor

En la barra lateral, **Espace professeur**, con la contraseña de
Secrets. No hay contraseña por defecto en el código: sin
`prof_password`, el panel queda desactivado y no muestra datos.

El panel ofrece, por clase o todas:

- Alumnos, XP media, respuestas y porcentaje de acierto.
- Tabla de alumnos: dragón, elemento, etapa, XP, misiones superadas,
  intentos, aciertos, grimorio y última actividad.
- Análisis por misión ordenado por menor acierto, con el error más
  frecuente: lo que conviene repasar en clase.
- Detalle de un alumno: cada respuesta con su intento y sus entradas
  del grimorio.
- Descarga en Excel (alumnos, respuestas, grimorio y misiones) y CSV
  de respuestas para evaluar.

## Pendiente antes de usarlo con una clase real

- Crear el proyecto Firebase del dragón y configurar los dos Secrets.
- Probar en vivo: alumno de prueba, salir, reiniciar la app, recuperar
  el dragón con su código personal y verlo en el panel.
- Decidir la política de archivo al acabar el curso: descargar el Excel
  de la clase y borrar o archivar sus datos en Firestore.
