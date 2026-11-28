#!/usr/bin/env python3
"""
calibrate_voice.py — Extrae la huella estilométrica real de un autor a partir de
sus propios textos en español y genera un voice-profile.json para audit_slop_es.py.
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

from audit_slop_es import audit_text, read_document_text


def collect_files(inputs: list[str]) -> list[Path]:
    files: list[Path] = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            for ext in ("*.md", "*.mdx", "*.txt", "*.docx"):
                files.extend(sorted(p.rglob(ext)))
        elif p.is_file():
            files.append(p)
    return files


def calibrate(files: list[Path]) -> dict:
    metrics = []
    for f in files:
        res = audit_text(read_document_text(f), label=str(f), strip_quotes=True)
        if "error" not in res and res["words"] >= 100:
            metrics.append(res)

    if not metrics:
        raise ValueError("No se encontraron textos válidos con al menos 100 palabras.")

    cvs = [m["cv"] for m in metrics]
    inflesz_vals = [m["inflesz"] for m in metrics]
    means = [m["mean_len"] for m in metrics]
    mentes = [m["mente_per_100"] for m in metrics]
    puncts = [m["punct_per_100"] for m in metrics]

    med_cv = round(statistics.median(cvs), 3)
    med_inflesz = round(statistics.median(inflesz_vals), 1)
    med_mean = round(statistics.median(means), 1)
    med_mente = round(statistics.median(mentes), 2)
    med_punct = round(statistics.median(puncts), 2)

    return {
        "corpus_files": len(metrics),
        "total_words": sum(m["words"] for m in metrics),
        "author_baseline": {
            "median_words_per_sentence": med_mean,
            "median_burstiness_cv": med_cv,
            "median_inflesz": med_inflesz,
            "median_mente_per_100": med_mente,
            "median_punct_per_100": med_punct,
        },
        "thresholds": {
            "cv_min": round(max(0.38, med_cv - 0.08), 2),
            "cv_critical": round(max(0.30, med_cv - 0.16), 2),
            "inflesz_min": round(max(50.0, med_inflesz - 6.0), 1),
            "inflesz_critical": round(max(44.0, med_inflesz - 12.0), 1),
            "mente_max_per_100": round(min(1.2, max(0.5, med_mente + 0.3)), 2),
            "punct_max_per_100": round(min(1.8, max(0.8, med_punct + 0.4)), 2),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Calibra voice-profile.json desde tus propios textos.")
    parser.add_argument("inputs", nargs="+", help="Carpetas o archivos .md/.mdx/.txt del autor")
    parser.add_argument("-o", "--output", type=Path, default=Path("voice-profile.json"), help="Archivo JSON de salida")
    args = parser.parse_args()

    files = collect_files(args.inputs)
    profile = calibrate(files)
    args.output.write_text(json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Perfil calibrado con {profile['corpus_files']} textos ({profile['total_words']} palabras) -> {args.output}")
    print(json.dumps(profile, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
