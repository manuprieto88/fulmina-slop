---
name: fulmina-slop
description: Elimina patrones predecibles de IA en textos en español y revisa su estructura (orden, huecos, términos, títulos) combinando reglas concisas con auditoría matemática determinista (burstiness CV, INFLESZ, grasa léxica) y calibración a la voz del autor. Úsala al redactar, editar o revisar textos en español.
metadata:
  author: Manuel Prieto (manuprieto.com)
  version: "0.2.0"
  license: MIT
  inspired_by: "stop-slop (Hardik Pandya) y stop-slop-spanish (sohantanna)"
---

# fulmina-slop

Skill evolutiva para detectar y eliminar rasgos de escritura de IA en español sin depender de una autoevaluación subjetiva del modelo.

## Flujo de trabajo obligatorio

1. **Revisa la estructura antes que las frases.** Lee el texto entero y aplica [references/estructura.md](references/estructura.md). Entrega los problemas encontrados y el orden propuesto. Pulir frases de una sección que sobra o está mal colocada es trabajo perdido.
2. **Audita con datos reales.** Ejecuta el auditor determinista sobre el borrador antes de reescribir (`--outline` muestra el esquema que necesita el paso 1):
   ```bash
   python3 scripts/audit_slop_es.py <ruta-archivo> --outline
   ```
   Si existe un perfil calibrado del autor (`voice-profile.json`), pásalo con `--profile voice-profile.json`.
3. **Corrige con criterio semántico.** El script ignora citas entrecomilladas, bloques de código y bibliografía para evitar falsos positivos, y señala las líneas exactas con problemas. Reescribe solo el texto real del autor aplicando las reglas de abajo.
4. **Vuelve a medir.** Repite la auditoría hasta alcanzar **80/100 o más** sin alertas críticas de falsos contrastes ni metatexto.

**La nota no aprueba un texto por sí sola.** Mide frases, no si se entiende ni si está bien ordenado. Un artículo puede sacar 88 y fallar en estructura. Al informar, da la nota y la revisión de estructura por separado, y nunca escribas para subir la nota.

## Reglas centrales (textos en español)

1. **Entra directo al hecho.** Borra carraspeos y anuncios (*"Cabe destacar que..."*, *"En este artículo veremos..."*, *"A continuación analizaremos..."*, *"En conclusión..."*). Si quitas la primera mitad de la frase y el sentido sigue igual, bórrala.
2. **Afirma en positivo.** Elimina falsos contrastes simétricos (*"No se trata de X, sino de Y"*, *"No es A, sino B"*, *"No solo X, sino también Y"*). Di directamente qué ocurre.
3. **Sujeto concreto y voz activa.** Cambia pasivas reflejas evasivas (*"se tomó la decisión"*, *"se puede observar"*) y falsa agencia (*"los datos nos dicen"*, *"la herramienta dicta"*) por quien ejecuta la acción.
4. **Corta la grasa del español:**
   - Adverbios en *-mente* vacíos (*"realmente"*, *"completamente"*, *"simplemente"*): mantener por debajo de 1 cada 100 palabras.
   - Gerundios de consecuencia tras coma (*", logrando"*, *", permitiendo"*, *", asegurando"*) o gerundios simultáneos ilógicos (*"hablar tomando un café"*): dividir o describir la escena con lógica física real.
   - Dos puntos (`:`) y rayas (`—`) como muletilla dramática o de glosario: integrar el concepto en la frase.
5. **Alterna el ritmo (burstiness real).** Alterna frases cortas que aporten un dato con oraciones explicativas largas. Rompe cualquier racha de tres frases seguidas con longitud parecida. No lo consigas con frases sueltas de efecto (*"Mala idea."*, *"Mandan los hechos."*, *"Hay condiciones."*): si al borrarla no se pierde información, bórrala.
6. **Sustituye adjetivos vacíos por datos.** Veta palabras comodín y jerga de taller de escritura (*"crucial"*, *"robusto"*, *"vibrante"*, *"exhaustivo"*, *"vertiginoso"*, *"revolucionario"*, *"sin precedentes"*, *"prosa"*, *"inflado"*). Nombra herramientas, cifras o consecuencias medibles.
7. **Una sola variedad del español y cero calcos.** Mantén coherencia regional (sin mezclar *vos/tú* ni *ustedes/vosotros*, sin sonar a doblaje "neutro") y corrige calcos del inglés (*"hacer sentido"*, *"en base a"*, *"aplicar para"*, *"jugar un papel"*).
8. **Sin repeticiones léxicas contiguas.** No repitas el mismo sustantivo o verbo clave en frases adyacentes; usa sinónimo preciso, pronombre o reestructura.
9. **Titulares que dicen qué hay en la sección.** Quien lea solo el índice debe entender de qué trata cada parte. Fuera las preguntas retóricas (*"¿Por qué pasa Y?"*) y también las frases de efecto, con personificación, antítesis o intriga (*"El chat se olvida, el repositorio recuerda"*, *"De una frase suelta a un cambio archivado"*, *"Lo que nadie pensó probar"*). Bien: *"Usamos el repositorio como fuente de verdad"*, *"Cómo se trabaja, paso a paso"*.
10. **Cero imágenes metafóricas con piezas de relleno.** Si usas una analogía, cada elemento nombrado debe corresponder con una pieza real de lo que explicas. No montes una escena completa ni metas objetos sueltos (*"frente a la mesa completa del carpintero"*) que luego no aportan nada.
11. **Copy con voz viva, nunca ficha de catálogo.** Al presentar un producto, evento o hito, evita el tono burocrático en tercera persona, los subtítulos descriptivos literales (*"Detalles en espalda y mangas"*) y las listas frías de características. Habla en segunda persona al lector, sitúa el momento (año, edición o reto) y transmite qué significa o qué provoca en quien lo vive antes de pasar a los datos técnicos.
12. **La nota no comprueba hechos.** Confirma con el autor las costumbres y cifras que el auditor lista como aviso. Nunca le atribuyas vivencias que no haya contado.
13. **Traduce la idea, no la frase.** Al pasar a otro idioma, reescribe como lo diría un nativo. El auditor solo puntúa español.
14. **Explica cada término donde aparece por primera vez**, también dentro de un diagrama. Un enlace al glosario no sustituye la explicación.
15. **No des por norma lo que es una propuesta.** Si las fases, el número de pasos o el método son los del autor, dilo (*"El que describo aquí tiene ocho pasos"*).
16. **En copy de venta, palabras del cliente, no del ingeniero.** Nombra lo que la persona consigue, no el formato ni el mecanismo (*"Localización en mapa"*, nunca *"Mapa GPX y geocodificación"*). Fuera formatos de archivo (GPX, CSV, GeoJSON), librerías (Leaflet), jerga de oficio (*trazado*, *manifiesto de carga*, *rooming*, *flota*) y anglicismos de producto. Usa el nombre de área que usa el cliente (*Logística*) y términos genéricos que no excluyan (*vehículos de empresa*, no *furgonetas*). Prueba: si el cliente no lo diría en una llamada, cámbialo. La jerga solo cabe en páginas para técnicos. El auditor la lista como aviso.
17. **No vendas lo que no existe.** Antes de reescribir una feature, comprueba en el código o con el autor que funciona. Si está a medias, describe solo la parte que existe.

## Referencias modulares

- Revisión de estructura (obligatoria en artículos y documentos largos): [references/estructura.md](references/estructura.md)

Las demás, solo para casos dudosos:
- Patrones y sustituciones en español: [references/patrones-es.md](references/patrones-es.md)
- Calcos del inglés y coherencia regional: [references/calcos-y-variedades.md](references/calcos-y-variedades.md)

## Calibración a la voz del autor

Para adaptar los umbrales a la forma real de escribir de una persona en lugar de usar medias genéricas:

```bash
python3 scripts/calibrate_voice.py <carpeta-con-textos-del-autor> -o voice-profile.json
```

El perfil calcula tu media real de palabras/frase, tu coeficiente de variación ($\text{CV}$) y tu rango INFLESZ para que `audit_slop_es.py` evalúe tus borradores contra tu propia huella estilométrica.
