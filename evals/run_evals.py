#!/usr/bin/env python3
"""
run_evals.py — Suite de regresión automática para fulmina-slop.
Verifica que los cambios en audit_slop_es.py mantengan precisión sin falsos positivos.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from audit_slop_es import audit_text  # noqa: E402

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


if __name__ == "__main__":
    sys.exit(run())
