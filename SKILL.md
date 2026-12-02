---
name: fulmina-slop
description: Elimina patrones predecibles de IA en textos en español combinando reglas concisas con auditoría matemática determinista (burstiness CV, INFLESZ, grasa léxica) y calibración a la voz del autor. Úsala al redactar, editar o revisar textos en español.
metadata:
  author: Manuel Prieto (manuprieto.com)
  version: "0.1.0"
  license: MIT
  inspired_by: "stop-slop (Hardik Pandya) y stop-slop-spanish (sohantanna)"
---

# fulmina-slop

Skill evolutiva para detectar y eliminar rasgos de escritura de IA en español sin depender de una autoevaluación subjetiva del modelo.

## Flujo de trabajo obligatorio

1. **Audita primero con datos reales.** Ejecuta el auditor determinista sobre el borrador antes de reescribir:
   ```bash
   python3 scripts/audit_slop_es.py <ruta-archivo>
   ```
   Si existe un perfil calibrado del autor (`voice-profile.json`), pásalo con `--profile voice-profile.json`.
2. **Corrige con criterio semántico.** El script ignora citas entrecomilladas, bloques de código y bibliografía para evitar falsos positivos, y señala las líneas exactas con problemas. Reescribe solo el texto real del autor aplicando las reglas de abajo.
3. **Vuelve a medir.** Repite la auditoría hasta alcanzar **80/100 o más** sin alertas críticas de falsos contrastes ni metatexto.

## Reglas centrales (textos en español)

1. **Entra directo al hecho.** Borra carraspeos y anuncios (*"Cabe destacar que..."*, *"En este artículo veremos..."*, *"A continuación analizaremos..."*, *"En conclusión..."*). Si quitas la primera mitad de la frase y el sentido sigue igual, bórrala.
2. **Afirma en positivo.** Elimina falsos contrastes simétricos (*"No se trata de X, sino de Y"*, *"No es A, sino B"*, *"No solo X, sino también Y"*). Di directamente qué ocurre.
3. **Sujeto concreto y voz activa.** Cambia pasivas reflejas evasivas (*"se tomó la decisión"*, *"se puede observar"*) y falsa agencia (*"los datos nos dicen"*, *"la herramienta dicta"*) por quien ejecuta la acción.
4. **Corta la grasa del español:**
   - Adverbios en *-mente* vacíos (*"realmente"*, *"completamente"*, *"simplemente"*): mantener por debajo de 1 cada 100 palabras.
   - Gerundios de consecuencia tras coma (*", logrando"*, *", permitiendo"*, *", asegurando"*) o gerundios simultáneos ilógicos (*"hablar tomando un café"*): dividir o describir la escena con lógica física real.
   - Dos puntos (`:`) y rayas (`—`) como muletilla dramática o de glosario: integrar el concepto en la frase.
5. **Alterna el ritmo (burstiness real).** Mezcla frases cortas de 3–6 palabras con oraciones explicativas largas. Rompe cualquier racha de tres frases seguidas con longitud parecida.
6. **Sustituye adjetivos vacíos por datos.** Veta palabras comodín y jerga de taller de escritura (*"crucial"*, *"robusto"*, *"vibrante"*, *"exhaustivo"*, *"vertiginoso"*, *"revolucionario"*, *"sin precedentes"*, *"prosa"*, *"inflado"*). Nombra herramientas, cifras o consecuencias medibles.
7. **Una sola variedad del español y cero calcos.** Mantén coherencia regional (sin mezclar *vos/tú* ni *ustedes/vosotros*, sin sonar a doblaje "neutro") y corrige calcos del inglés (*"hacer sentido"*, *"en base a"*, *"aplicar para"*, *"jugar un papel"*).
8. **Sin repeticiones léxicas contiguas.** No repitas el mismo sustantivo o verbo clave en frases adyacentes; usa sinónimo preciso, pronombre o reestructura.
9. **Titulares con tesis, no preguntas de relleno.** Evita H2/H3 con fórmulas de manual o pregunta retórica (*"Por qué X..."*, *"¿Por qué pasa Y?"*, *"¿Qué es Z?"*). Afirma la idea directamente en pocas palabras (*"Una skill no es suficiente"*).
10. **Cero imágenes metafóricas con piezas de relleno.** Si usas una analogía, cada elemento nombrado debe corresponder con una pieza real de lo que explicas. No montes una escena completa ni metas objetos sueltos (*"frente a la mesa completa del carpintero"*) que luego no aportan nada.
11. **Copy con voz viva, nunca ficha de catálogo.** Al presentar un producto, evento o hito, evita el tono burocrático en tercera persona, los subtítulos descriptivos literales (*"Detalles en espalda y mangas"*) y las listas frías de características. Habla en segunda persona al lector, sitúa el momento (año, edición o reto) y transmite qué significa o qué provoca en quien lo vive antes de pasar a los datos técnicos.

12. **La nota no comprueba hechos.** Confirma con el autor las costumbres y cifras que el auditor lista como aviso. Nunca le atribuyas vivencias que no haya contado.
13. **Traduce la idea, no la frase.** Al pasar a otro idioma, reescribe como lo diría un nativo. El auditor solo puntúa español.

## Referencias modulares

Cárgalas solo cuando necesites revisar casos dudosos:
- Patrones y sustituciones en español: [references/patrones-es.md](references/patrones-es.md)
- Calcos del inglés y coherencia regional: [references/calcos-y-variedades.md](references/calcos-y-variedades.md)

## Calibración a la voz del autor

Para adaptar los umbrales a la forma real de escribir de una persona en lugar de usar medias genéricas:

```bash
python3 scripts/calibrate_voice.py <carpeta-con-textos-del-autor> -o voice-profile.json
```

El perfil calcula tu media real de palabras/frase, tu coeficiente de variación ($\text{CV}$) y tu rango INFLESZ para que `audit_slop_es.py` evalúe tus borradores contra tu propia huella estilométrica.
