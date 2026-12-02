#!/usr/bin/env python3
"""
calibrate_voice.py — Extrae la huella estilométrica real de un autor a partir de
sus propios textos en español y genera un voice-profile.json para audit_slop_es.py.
"""

import argparse
from collections import Counter
import json
import re
import statistics
import sys
from pathlib import Path

from audit_slop_es import audit_text, extract_blocks, read_document_text, split_sentences

INITIAL_CONNECTORS = [
    "pero", "aunque", "además", "porque", "entonces", "así que",
    "sin embargo", "no obstante", "por consiguiente", "por eso",
]

FIRST_PERSON_MARKERS = [
    r"\bcreo\s+que\b",
    r"\bno\s+sé\s+si\b",
    r"\bdiría\s+que\b",
    r"\bhe\s+aprendido\b",
    r"\bme\s+propuse\b",
    r"\btengo\s+que\b",
    r"\bme\s+encuentro\b",
    r"\bme\s+considero\b",
]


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


def extract_voice_signature(raw_texts: list[str]) -> dict:
    total_paras = 0
    single_sent_paras = 0
    total_sents = 0
    short_punches = 0
    long_flows = 0
    questions_in_body = 0
    parens_count = 0
    em_dash_count = 0
    total_words = 0
    fp_hits = 0
    connector_counts: Counter[str] = Counter()

    for raw in raw_texts:
        prose_lines = [(n, t) for n, t, k in extract_blocks(raw, strip_quotes=True) if k == "para"]
        total_paras += len(prose_lines)
        for _, p_text in prose_lines:
            parens_count += p_text.count("(")
            em_dash_count += p_text.count("—")
            for pat in FIRST_PERSON_MARKERS:
                fp_hits += len(re.findall(pat, p_text, re.IGNORECASE))
            p_sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", p_text) if len(s.split()) >= 2]
            if len(p_sents) == 1:
                single_sent_paras += 1

        sents = split_sentences(prose_lines)
        for _, s in sents:
            words = re.findall(r"[A-Za-záéíóúüñÁÉÍÓÚÜÑ]+", s)
            if not words:
                continue
            total_sents += 1
            w_len = len(words)
            total_words += w_len
            if w_len <= 8:
                short_punches += 1
            if w_len >= 30:
                long_flows += 1
            if "?" in s:
                questions_in_body += 1
            s_low = s.lower().lstrip("¿¡\"«“' ")
            for conn in INITIAL_CONNECTORS:
                if re.match(rf"^{re.escape(conn)}\b", s_low):
                    connector_counts[conn] += 1

    top_connectors = [c for c, _ in connector_counts.most_common(4)]
    preferred_inciso = "parentheses" if parens_count >= em_dash_count else "em_dashes"

    return {
        "short_punch_ratio": round(short_punches / max(1, total_sents), 3),
        "long_flow_ratio": round(long_flows / max(1, total_sents), 3),
        "single_sentence_paragraph_ratio": round(single_sent_paras / max(1, total_paras), 3),
        "body_question_rate_per_100_sentences": round((questions_in_body / max(1, total_sents)) * 100, 1),
        "first_person_markers_per_100_words": round((fp_hits / max(1, total_words)) * 100, 2),
        "preferred_parenthetical_style": preferred_inciso,
        "parentheses_vs_em_dashes": {"parentheses": parens_count, "em_dashes": em_dash_count},
        "top_sentence_initial_connectors": top_connectors,
        "uses_sentence_initial_pero": connector_counts["pero"] > 0,
    }


def calibrate(files: list[Path]) -> dict:
    metrics = []
    raw_texts = []
    for f in files:
        raw = read_document_text(f)
        res = audit_text(raw, label=str(f), strip_quotes=True)
        if "error" not in res and res["words"] >= 100:
            metrics.append(res)
            raw_texts.append(raw)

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
    signature = extract_voice_signature(raw_texts)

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
        "voice_signature": signature,
        "thresholds": {
            "cv_min": round(max(0.38, med_cv - 0.10), 2),
            "cv_critical": round(max(0.30, med_cv - 0.18), 2),
            "inflesz_min": round(max(50.0, med_inflesz - 6.0), 1),
            "inflesz_critical": round(max(44.0, med_inflesz - 12.0), 1),
            "mente_max_per_100": round(min(1.2, max(0.5, med_mente + 0.3)), 2),
            "punct_max_per_100": round(min(1.8, max(0.8, med_punct + 0.4)), 2),
            "forbid_em_dashes": signature["preferred_parenthetical_style"] == "parentheses",
            "min_short_punch_ratio": round(max(0.15, signature["short_punch_ratio"] - 0.10), 2),
            "min_single_sentence_paragraph_ratio": round(
                max(0.10, signature["single_sentence_paragraph_ratio"] - 0.10), 2
            ),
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
