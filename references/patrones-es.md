# Patrones de AI Slop en español

Guía de consulta rápida para la fase de reescritura manual tras ejecutar `scripts/audit_slop_es.py`.

## 1. Falsos contrastes simétricos

La IA inventa una oposición artificial para simular profundidad.

- Mal: *«No se trata de elegir una herramienta, sino de cambiar la cultura.»*
- Bien: *«El cambio real está en cómo trabaja el equipo, no en cambiar de aplicación.»* (o mejor aún, sin negación: *«Cualquier tablero fracasa si el equipo no acuerda cómo priorizar.»*)

- Mal: *«Cuando la herramienta manda, la agilidad deja de ser un medio y se convierte en burocracia.»*
- Bien: *«En cuanto el tablero marca el ritmo, el equipo trabaja para rellenar tickets y no para sacar software.»*

## 2. Gerundios de consecuencia (calco muy frecuente en LLMs)

En español, el gerundio de posterioridad (*", logrando así..."*, *", permitiendo que..."*, *", asegurando que..."*) delata casi de inmediato una estructura traducida del inglés (`-ing` clauses).

- Mal: *«El modelo promedia el lenguaje, evitando cualquier giro arriesgado.»*
- Bien: *«El modelo promedia el lenguaje y evita cualquier giro arriesgado.»*

- Mal: *«Pasa el texto por el script, asegurando que no se cuelen tics.»*
- Bien: *«Pasa el texto por el script para evitar que se cuelen tics.»*

Vigilar también los **gerundios simultáneos ilógicos y clichés de cafetería** que los modelos meten para sonar cercanos cuando físicamente no cuadran:

- Mal: *«Cuando hablas tomando un café con alguien...»* (no hablas mientras tragas)
- Bien: *«Cuando le cuentas algo a alguien en persona...»*

## 3. Acumulación de adverbios en `-mente`

Los LLMs apilan adverbios terminados en *-mente* para dar énfasis vacío.

- Mal: *«Usarla es perfectamente válido; el problema es delegar todo completamente o directamente el criterio.»*
- Bien: *«Usarla sirve para ordenar ideas; el problema empieza cuando le cedes el criterio.»*

## 4. Pasiva refleja evasiva y falsa agencia

Esconder a quien actúa vuelve el texto burocrático.

- Mal: *«Se tomó la decisión de migrar el servidor.»*
- Bien: *«Decidimos migrar el servidor.»* / *«Migré el servidor el martes.»*

- Mal: *«Los datos nos dicen que el usuario abandona.»*
- Bien: *«Cuatro de cada diez usuarios cierran la página antes de llegar al formulario.»*

## 5. Carraspeo verbal (metatexto)

Anunciar lo que se va a explicar en vez de explicarlo.

- Borrar directamente: *«Cabe destacar que...»*, *«Es importante señalar que...»*, *«En este artículo analizaremos...»*, *«A continuación veremos...»*, *«En conclusión...»*, *«Hoy en día...»*.

## 6. Lista negra léxica (sustituir por hechos o cifras)

Evitar como muletillas sin respaldo técnico o jerga artificial: *crucial, fundamental, esencial, robusto, vibrante, exhaustivo, vertiginoso, revolucionario, sin precedentes, catastrófico, fascinante, extraordinario, disruptivo, invaluable, contenido sintético, plástico verbal, prosa, inflado/a*.

## 7. Titulares de manual o pregunta retórica

Los modelos abusan de subtítulos en forma de pregunta o plantilla (*«Por qué...»*, *«¿Qué es...?»*, *«Cómo funciona...»*) cuando en realidad ya tienen una conclusión clara.

- Mal: *«## Por qué una skill estática se aprueba a sí misma»*
- Bien: *«## Una skill no es suficiente»*

- Mal: *«## ¿Por qué los LLMs repiten estructuras?»*
- Bien: *«## El algoritmo siempre elige el camino promedio»*
