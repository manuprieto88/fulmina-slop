# fulmina-slop

Skill abierta y evolutiva para detectar y eliminar patrones predecibles de IA (*AI slop*) en textos en español, combinando reglas editoriales concisas con **auditoría matemática determinista**, **calibración a la voz del autor** y **evaluaciones automáticas de regresión**.

Inspirada en [stop-slop](https://github.com/hardikpandya/stop-slop) (Hardik Pandya) y [stop-slop-spanish](https://github.com/sohantanna/stop-slop-spanish) (sohantanna), pero diseñada como software verificable y medible en lugar de un prompt estático.

## Qué diferencia a `fulmina-slop`

1. **Métricas matemáticas reales en español (`scripts/audit_slop_es.py`):**
   - **Burstiness real ($\text{CV} = \sigma / \mu$):** coeficiente de variación de longitud de frase + detección de rachas de 3 o más frases uniformes.
   - **Legibilidad en castellano (INFLESZ / Szigriszt-Pazos):** detecta textos académicos o burocráticos pesados ($< 55$).
   - **Grasa específica del español:** densidad de adverbios en *-mente*, gerundios de consecuencia tras coma (*`, logrando`*, *`, permitiendo`*, *`, asegurando`*), pasivas reflejas evasivas, abuso de dos puntos (`:`) y rayas (`—`).
   - **Patrones exactos:** falsos contrastes (*«No se trata de X, sino de Y»*), carraspeo/metatexto, calcos del inglés y repeticiones léxicas en frases contiguas.
2. **Consciencia de citas y ejemplos:** ignora citas entrecomilladas (`"..."`, `«...»`, `“...”`), bloques de código, frontmatter, `<Tabs>` y `<Bibliography>` para no disparar falsos positivos cuando un artículo cita ejemplos malos a propósito.
3. **Calibración a tu propia voz (`scripts/calibrate_voice.py`):** lee tus textos escritos a mano y genera un `voice-profile.json` con tu media de palabras/frase, tu $\text{CV}$ real y tu rango INFLESZ para auditar borradores contra **tu** huella estilométrica.
4. **Revisión de estructura (`references/estructura.md`):** orden, huecos, términos con dos significados, repeticiones y títulos. El auditor aporta el esquema con `--outline`; el juicio lo pone quien lee.
5. **Suite de `evals/` desde la v0.1:** casos de prueba con aserciones automáticas para validar cada cambio en las reglas o en el algoritmo sin regresiones.

## Estructura

```text
fulmina-slop/
  SKILL.md                        # Instrucciones ligeras para el agente
  CHANGELOG.md                    # Qué cambia en cada versión
  references/
    patrones-es.md                # Patrones y reescrituras en español
    calcos-y-variedades.md        # Calcos del inglés y coherencia regional
    estructura.md                 # Revisión de estructura del texto completo
  scripts/
    audit_slop_es.py              # Auditor matemático determinista (0-100)
    calibrate_voice.py            # Extrae voice-profile.json desde tu corpus
  evals/
    cases/                        # Casos de prueba (slop puro, humano, citas)
    run_evals.py                  # Suite de regresión
```

## Uso rápido

### 1. Auditar un texto o artículo Markdown/MDX

```bash
python3 scripts/audit_slop_es.py ruta/al/articulo.mdx
```

Con salida JSON para pipelines o CI:

```bash
python3 scripts/audit_slop_es.py ruta/al/articulo.mdx --json
```

### 2. Calibrar tu voz con tus propios textos

```bash
python3 scripts/calibrate_voice.py ruta/a/tus/posts/ -o voice-profile.json
python3 scripts/audit_slop_es.py borrador.md --profile voice-profile.json
```

### 3. Ejecutar las evaluaciones de regresión

```bash
python3 evals/run_evals.py
```

## Instalación como Skill global

Clona el repositorio y enlázalo en tu carpeta de skills (compatible con Antigravity, Claude Code, Codex CLI y otros agentes compatibles con `SKILL.md`):

```bash
git clone https://github.com/manuprieto88/fulmina-slop.git
ln -s "$(pwd)/fulmina-slop" ~/.agents/skills/fulmina-slop
```

## Hoja de ruta

- **v0.2 (actual):** revisión de estructura, titulares y frases de efecto, opción `--outline`.
- **v0.1:** `SKILL.md`, referencias en español, auditor matemático determinista con filtro de citas, calibrador de voz por corpus y suite inicial de `evals/`.
- **v0.3:** evaluaciones comparativas *sin skill vs con skill* (estilo SkillsBench) en varios modelos y dominios (blog técnico, correos, propuestas, documentación).
- **v0.4:** detección de mezclas dialectales (voseo/tuteo, vosotros/ustedes) y perfil de densidad de n-gramas frente a corpus humano en español.

## Licencia

MIT. Ver [LICENSE](LICENSE).
