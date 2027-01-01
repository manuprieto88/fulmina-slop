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

Evitar como muletillas sin respaldo técnico o jerga artificial: *crucial, fundamental, esencial, robusto, vibrante, exhaustivo, vertiginoso, revolucionario, sin precedentes, catastrófico, fascinante, extraordinario, disruptivo, invaluable, contenido sintético, plástico verbal, prosa, inflado/a, ruido*.

## 7. Titulares de manual o pregunta retórica

Los modelos abusan de subtítulos en forma de pregunta o plantilla (*«Por qué...»*, *«¿Qué es...?»*, *«Cómo funciona...»*) cuando en realidad ya tienen una conclusión clara.

- Mal: *«## Por qué una skill estática se aprueba a sí misma»*
- Bien: *«## Una skill no es suficiente»*

- Mal: *«## ¿Por qué los LLMs repiten estructuras?»*
- Bien: *«## El algoritmo siempre elige el camino promedio»*

## Copy promocional y de eventos (evitar tono institucional rancio)

En anuncios, popups y presentaciones de carreras o eventos deportivos, evita las fórmulas burocráticas en tercera persona (*«la camiseta técnica oficial del 7 de febrero:»*). Habla directamente al participante en segunda persona (*«te pondrás»*, *«te enfrentarás»*), nombra el año y la edición, y pon el foco en el reto:

- Mal: *«Ya está aquí la camiseta técnica oficial del 7 de febrero: diseño amarillo con curvas topográficas...»*
- Bien: *«Ya está aquí la camiseta que te pondrás este año 2027 para enfrentarte al reto más esperado: la XIX Carrera del Ebro.»*

Evita también enumeraciones frías tipo ficha de catálogo (*«Diseño amarillo con curvas topográficas, escudo en la espalda y detalle en manga»*). Cuenta qué se entrelaza en la prenda y qué significa para quien la viste:

- Mal: *«Diseño amarillo con curvas topográficas, escudo de la Brigada en la espalda y detalle en manga.»*
- Bien: *«Este año vestimos de amarillo. Las líneas que marcan la topografía del terreno y el león se entremezclan para dejar paso a un diseño especial pensado para recordarte esta fecha.»*

## 8. Vocabulario natural del autor y titulares sin pose artificial

- **Léxico real del sector (España):** usa *cartel* (nunca *póster* para una carrera o evento).
- **Titulares y subtítulos sin pose editorial:** evita construcciones artificiosas tipo *«tres piezas clave vistas desde la meta»* o enumeraciones grandilocuentes que nadie escribiría de forma natural. Usa titulares directos y en primera persona real (*«Mi forma de preparar una página web para un evento»*).
- **Precisión al describir problemas web:** si hablas de un PDF en una web de evento, el problema real es tener que *cargar el PDF* (tarda en bajar, nadie lo carga en el móvil y no posiciona en Google), no «ampliar un PDF».
- **Coloquialismos imprecisos y términos del dominio:** evita verbos vagos tipo *meter*/*metiendo* en copy técnico o comercial (*«¿Estás añadiendo IA en tu producto?»*, no *«¿Estás metiendo IA...?»*). Conserva el término técnico real (*skill*, *linter*) sin cambiarlo por sinónimos genéricos (*disciplina*), y describe el efecto real (*«el modelo acaba saltándose reglas que estaban al principio»*) en vez de metáforas blandas (*«las instrucciones se diluyen»*).

## 9. Titulares y frases de efecto

El extremo contrario al titular de manual: la frase ingeniosa que obliga a adivinar.

- Mal: *«## El chat se olvida, el repositorio recuerda»*
- Bien: *«## Usamos el repositorio como fuente de verdad»*

- Mal: *«## Tres puertas que dicen que no»*
- Bien: *«## Qué comprueban los gates»*

Lo mismo dentro del párrafo, con frases de dos o tres palabras que solo marcan ritmo.

- Mal: *«Al cerrar el cambio toca la retrospectiva. Mandan los hechos. Importa saber qué detectó cada control.»*
- Bien: *«Al cerrar el cambio, la retrospectiva repasa qué detectó cada control.»*

## 10. Copy de producto: palabras del cliente

Una web de producto vende lo que la persona consigue. El formato del archivo, la librería o el nombre técnico del proceso se quedan en la documentación.

| Mal (ingeniero) | Bien (cliente) |
| :--- | :--- |
| Mapa GPX y geocodificación | Localización y seguimiento en mapa |
| Capas de trazados GPX | Ves en el mapa cada punto con el estado de sus tareas |
| Buscador con geocodificación y ajuste manual del pin | Escribes una dirección y colocas el punto exacto con el dedo |
| Nave, furgonetas y paradas | Logística de materiales y vehículos |
| Manifiesto de carga por vehículo | Lista de carga por vehículo |
| Gestión de flota | Vehículos de la empresa |
| Control de rooming VIP | Habitaciones de invitados VIP |
| Importación CSV con validación previa | Subes tu listado y revisas los errores antes de guardar |

Reglas:

- **Resultado antes que mecanismo.** *"Buscas una dirección"* en lugar de *"geocodificación"*.
- **Nombre de área del cliente.** Si el cliente dice *Logística*, el titular dice *Logística*, y dentro se habla de materiales y vehículos.
- **Genérico que no excluya.** *Vehículos de empresa* abarca furgonetas, camiones y turismos. Un ejemplo concreto (*Furgoneta 2*) solo vale dentro de una escena de demostración.
- **Jerga técnica solo para técnicos.** En una página de instalación o código abierto, *Leaflet* o *CSV* son correctos.
- **Concordancia al cambiar el sustantivo.** Al pasar de *furgoneta* a *vehículo*, revisa los adjetivos de los datos de ejemplo (*Cargada* pasa a *Cargado*).
- **Comprueba que la función existe.** Si el código no permite subir un archivo, la web no lo promete.
