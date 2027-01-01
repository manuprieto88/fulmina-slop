#!/usr/bin/env python3
"""
run_evals.py — Suite de regresión automática para fulmina-slop.
Verifica que los cambios en audit_slop_es.py mantengan precisión sin falsos positivos.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from audit_slop_es import audit_text, extract_blocks  # noqa: E402

CASES_DIR = Path(__file__).resolve().parent / "cases"


def run() -> int:
    tests = [
        (
            "01_ai_slop_puro.md",
            lambda r: r["score"] < 55
            and len(r["false_contrasts"]) >= 2
            and len(r["metatext_hits"]) >= 3
            and len(r["gerund_hits"]) >= 2
            and len(r["calque_hits"]) >= 2
            and len(r["heading_hits"]) >= 1,
            "Debe suspender (<55) y detectar falsos contrastes, metatexto, gerundios, calcos y titulares formulaicos.",
        ),
        (
            "02_humano_directo.md",
            lambda r: r["score"] >= 85
            and len(r["false_contrasts"]) == 0
            and len(r["metatext_hits"]) == 0
            and len(r["gerund_hits"]) == 0,
            "Debe aprobar (>=85) sin falsos positivos.",
        ),
        (
            "03_post_con_citas.md",
            lambda r: r["score"] >= 85
            and len(r["false_contrasts"]) == 0
            and len(r["metatext_hits"]) == 0
            and len(r["blacklist_hits"]) == 0,
            "Debe ignorar ejemplos citados entre comillas/viñetas y aprobar (>=85).",
        ),
        (
            "05_estructura_y_efecto.md",
            lambda r: len(r["effect_headings"]) == 2
            and len(r["fragment_hits"]) == 4
            and r["structure"]["diagram_steps_without_heading"] == ["Análisis", "Aprobación"],
            "Debe detectar titulares y frases de efecto, y los pasos del diagrama sin sección, sin marcar 'Cómo se trabaja'.",
        ),
        (
            "06_copy_producto_jerga.md",
            lambda r: {w.lower() for _, w in r["jargon_notes"]}
            >= {"gpx", "geocodificación", "trazados", "pin", "manifiesto de carga", "flota", "csv"},
            "Debe avisar de la jerga de ingeniero en copy de venta.",
        ),
    ]

    failures = 0
    for filename, check, expectation in tests:
        path = CASES_DIR / filename
        res = audit_text(path.read_text(encoding="utf-8"), label=filename, strip_quotes=True)
        ok = check(res)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {filename} -> score={res['score']}/100 | CV={res['cv']} | INFLESZ={res['inflesz']}")
        if not ok:
            failures += 1
            print(f"       Esperado: {expectation}")
            print(f"       Penalizaciones: {res['deductions']}")
            print(f"       Hits: FC={res['false_contrasts']} META={res['metatext_hits']} BL={res['blacklist_hits']} GER={res['gerund_hits']} CAL={res['calque_hits']}")

    print(f"\nResultado: {len(tests) - failures}/{len(tests)} evals superados.")
    return 1 if failures else 0


def run_unit() -> int:
    """Regresiones de extracción MDX y de patrones sueltos."""
    raw = (CASES_DIR / "04_mdx_componentes.md").read_text(encoding="utf-8")
    res = audit_text(raw, label="04")
    blocks = extract_blocks(raw)
    para = " ".join(t for _, t, k in blocks if k == "para")

    def fc(text: str) -> int:
        return len(audit_text(text)["false_contrasts"])

    def calques(text: str) -> int:
        return len(audit_text(text)["calque_hits"])

    checks = [
        ("lee detail de FlowStep", len(res["metatext_hits"]) == 1),
        ("lee question de FaqItem", any(w == "fundamental" for _, w in res["blacklist_hits"])),
        ("no lee props técnicas", not any(t == "cdn" for _, t, _ in blocks)),
        ("ignora el separador de tabla", res["colons"] == 0),
        ("separa las celdas", any(k == "cell" and t == "Pedir la página dos veces" for _, t, k in blocks)),
        ("las tarjetas no son párrafos", "copia vieja" not in para and "Tarjeta" not in para),
        ("el ritmo mide solo párrafos", res["rhythm_sentences"] == 3),
        ("falso contraste con 'es'", fc("Esto no es magia, sino trabajo diario de una persona.") == 1),
        ("falso contraste con 'para'", fc("La IA no escribe para comunicar; escribe para no equivocarse.") == 1),
        ("no duplica un mismo contraste", fc("No se trata de inventar pantallas, sino de cumplir contratos.") == 1),
        ("negación normal no salta", fc("La página no es pública y nadie más puede verla.") == 0),
        ("jugar al fútbol no es calco", calques("Los domingos quiere jugar al fútbol con su equipo.") == 0),
        ("jugar un papel sí es calco", calques("La caché suele jugar un papel importante en la web.") == 1),
        ("juega un papel sí es calco", calques("La caché juega un papel importante en la web.") == 1),
    ]
    claim = audit_text("Desde entonces, lo primero que reviso es la caché. Bajó de 119 a 0,5 segundos.")
    plain = audit_text("La caché guarda la página. El servidor descansa y el móvil la recibe antes.")
    checks += [
        ("avisa de costumbres", len(claim["habit_notes"]) == 2),
        ("lista cifras", [f for _, f in claim["figure_notes"]] == ["119", "0,5"]),
        ("sin avisos en texto normal", not plain["habit_notes"] and not plain["figure_notes"]),
    ]
    checks.append(("ignora el alt de las imágenes", extract_blocks("![Un texto alternativo bastante largo](/a.webp)") == []))
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    failed = sum(1 for _, ok in checks if not ok)
    print(f"Resultado: {len(checks) - failed}/{len(checks)} comprobaciones superadas.")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() + run_unit() else 0)
