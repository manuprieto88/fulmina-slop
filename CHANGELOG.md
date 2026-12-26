# Registro de cambios

## 0.2.0 (2026-12-26)

### Añadido

- **Revisión de estructura** (`references/estructura.md`): 12 preguntas sobre orden, huecos, términos con dos significados, repeticiones y títulos. Se hace antes de pulir frases y se informa aparte de la nota.
- **Titulares efectistas:** el auditor penaliza los que buscan intriga, antítesis o personificación en lugar de decir qué contiene la sección.
- **Frases sueltas de efecto:** penaliza el abuso de frases de una a tres palabras dentro de un párrafo. Tolera una por cada 500 palabras y no cuenta listas, tablas, etiquetas en negrita ni respuestas «Sí.» o «No.».
- **Opción `--outline`:** muestra el esquema con las palabras de cada sección y los pasos de diagramas Mermaid que no aparecen en ningún título.
- Reglas para explicar cada término donde aparece por primera vez y para no presentar como norma lo que es una propuesta del autor.
- Casos de prueba `05_estructura_y_efecto.md` y `04_mdx_componentes.md`, con comprobaciones de extracción.
- Lectura del texto visible en componentes MDX, tarjetas y tablas. El ritmo se mide solo en párrafos.
- Avisos, sin restar puntos, de cifras y costumbres del autor que conviene confirmar.
- Reglas para analogías, copy con voz viva y traducción de ideas.

### Corregido

- La regla de «titulares con tesis» empujaba a escribir títulos ingeniosos que no se entendían. Ahora pide que el título diga qué hay en la sección.
- La regla de ritmo pedía frases de 3 a 6 palabras y generaba frases vacías. Ahora una frase corta tiene que aportar un dato.
- Falsos positivos en «jugar» y contrastes contados dos veces.
- La nota ya no se presenta como aprobado suficiente: mide frases, no si el texto se entiende.

### Al actualizar

Un texto con titulares o frases de efecto puede bajar de nota respecto a 0.1.0.

## 0.1.0

- `SKILL.md`, referencias en español, auditor determinista con filtro de citas, calibrador de voz por corpus y primeras pruebas de regresión.
