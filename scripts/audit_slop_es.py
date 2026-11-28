#!/usr/bin/env python3
"""
audit_slop_es.py — Auditor matemático determinista de AI Slop para textos en español.

Parte de fulmina-slop (MIT). Calcula métricas objetivas específicas del castellano:
  1. Burstiness real (Coeficiente de Variación CV = sigma / mu) y rachas uniformes.
  2. Legibilidad en español (Índice INFLESZ / Szigriszt-Pazos).
  3. Densidad de grasa española (-mente, gerundios de consecuencia, pasiva refleja, ':' y '—').
  4. Patrones prohibidos (falsos contrastes, carraspeo/metatexto, calcos del inglés, blacklist).
  5. Repetición léxica de proximidad (ventana de frases contiguas).
  6. Puntuación determinista compuesta (0-100), opcionalmente calibrada con voice-profile.json.
"""

import argparse
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


def read_document_text(path: Path) -> str:
    """Lee texto plano desde .md, .mdx, .txt o .docx (sin dependencias externas)."""
    if path.suffix.lower() == ".docx":
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        paras = []
        for para in root.iter(f"{ns}p"):
            line = "".join(t.text for t in para.iter(f"{ns}t") if t.text).strip()
            if line and not set(line) <= {"-", "_", "="}:
                paras.append(line)
        return "\n\n".join(paras)
    return path.read_text(encoding="utf-8")

NON_ADVERB_MENTE = {
    "mente", "demente", "vehemente", "clemente", "inclemente", "semente",
    "fomente", "comente", "aumente", "implemente", "documente", "experimente",
    "alimente", "complemente", "fundamente", "reglamente", "argumente",
    "tormente", "atormente", "cimente", "fermente", "segmente", "fragmente",
    "pavimente", "lamente", "sustente", "intente", "oriente", "desoriente",
}

SPANISH_STOPWORDS = {
    "sobre", "entre", "desde", "hasta", "donde", "cuando", "mientras", "porque",
    "aunque", "según", "hacia", "contra", "durante", "mediante", "después",
    "antes", "ahora", "siempre", "nunca", "también", "tampoco", "además",
    "entonces", "luego", "todavía", "todavia", "mismo", "misma", "mismos",
    "mismas", "otros", "otras", "todos", "todas", "algún", "alguno", "alguna",
    "algunos", "algunas", "ningún", "ninguno", "ninguna", "mucho", "mucha",
    "muchos", "muchas", "varios", "varias", "menos", "mejor", "peor", "mayor",
    "menor", "puede", "pueden", "puedo", "podemos", "hacer", "hace", "hacen",
    "tiene", "tienen", "tengo", "tenemos", "estar", "están", "estoy", "estamos",
    "había", "habia", "haber", "siendo", "estado", "hecho", "forma", "manera",
    "parte", "lugar", "tiempo", "cosas", "texto", "frases", "frase", "palabras",
    "palabra", "artículo", "articulo", "ejemplo", "ejemplos", "ellos", "ellas",
    "nosotros", "vosotros", "ustedes", "estos", "estas", "esos", "esas", "aquel",
    "aquella", "aquellos", "aquellas", "quien", "quienes", "cuales", "cualquier",
    "propio", "propia", "propios", "propias", "través", "traves", "dentro",
    "fuera", "cerca", "lejos", "arriba", "abajo", "primero", "primera", "segundo",
    "segunda", "tercero", "tercera", "cierto", "cierta", "ciertos", "ciertas",
}

FALSE_CONTRAST_PATTERNS = [
    r"\bno\s+se\s+trata\s+de\b[^.?!\n]{0,120}\bsino\b",
    r"\bno\s+se\s+trata\s+de\b",
    r"\bno\s+solo\b[^.?!\n]{0,120}\bsino\b",
    r"\bno\s+radica\s+en\b[^.?!\n]{0,120}\bsino\b",
    r"\bno\s+se\s+mide\s+por\b[^.?!\n]{0,120}\bsino\b",
    r"\bdeja\s+de\s+ser\b[^.?!\n]{0,100}\by\s+se\s+convierte\b",
    r"\bno\s+es\s+(?:un|una|el|la|solo|únicamente)\b[^.?!\n]{0,100}\bsino\b",
]

METATEXT_PATTERNS = [
    r"\bcabe\s+destacar\b",
    r"\bes\s+importante\s+(?:destacar|mencionar|señalar|recordar)\b",
    r"\bes\s+fundamental\s+(?:destacar|mencionar|entender)\b",
    r"\ba\s+continuación\b",
    r"\ben\s+este\s+(?:artículo|post|vídeo|video|apartado|punto)\s+(?:vamos|veremos|analizaremos|exploraremos)\b",
    r"\banalicemos\b",
    r"\bprofundicemos\b",
    r"\ben\s+conclusión\b",
    r"\ben\s+definitiva\b",
    r"\ben\s+resumen\b",
    r"\bhoy\s+en\s+día\b",
    r"\ben\s+el\s+mundo\s+actual\b",
    r"\ben\s+la\s+era\s+(?:actual|digital|de\s+la\s+ia)\b",
    r"\bpor\s+consiguiente\b",
    r"\ben\s+su\s+empeño\s+por\b",
    r"\btomando\s+un\s+caf[eé]\b",
    r"\btaza\s+de\s+caf[eé]\b",
]

CALQUE_PATTERNS = [
    r"\bhace(?:r|n)?\s+sentido\b",
    r"\baplicar\s+para\b",
    r"\ben\s+base\s+a\b",
    r"\bjuga(?:r|ndo)|juega(?:n)?\s+un\s+papel\b",
    r"\bremover\s+(?:el|la|los|las|un|una)\b",
]

EVASIVE_PASSIVE_PATTERNS = [
    r"\bse\s+tomó\s+la\s+decisión\b",
    r"\bse\s+puede\s+observar\b",
    r"\bse\s+llevó\s+a\s+cabo\b",
    r"\bse\s+realizó\s+(?:un|una|el|la)\b",
    r"\bse\s+ha\s+consolidado\s+como\b",
    r"\bse\s+manifiesta\s+a\s+través\b",
]

BLACKLIST_WORDS = [
    "crucial", "fundamental", "esencial", "robusto", "robusta", "robustos",
    "vibrante", "exhaustivo", "exhaustiva", "vertiginoso", "vertiginosa",
    "revolucionario", "revolucionaria", "catastrófico", "catastrófica",
    "fascinante", "fascinado", "fascinada", "extraordinario", "extraordinaria",
    "disruptivo", "disruptiva", "invaluable", "auténtica", "auténtico",
    "sin precedentes", "contenido sintético", "plástico verbal",
    "prosa", "inflado", "inflada", "inflados", "infladas",
]

CONSEQUENCE_GERUND_RE = re.compile(
    r",\s+(logrando|permitiendo|asegurando|generando|creando|ofreciendo|"
    r"garantizando|evitando|convirtiendo|volviendo|causando|produciendo|"
    r"viciando|adoptando|alcanzando|obteniendo)\b",
    re.IGNORECASE,
)

FORMULAIC_HEADING_RE = re.compile(
    r"^(?:¿\s*)?(?:por\s+qu[eé]\b|qu[eé]\s+es\b|c[oó]mo\s+(?:funciona|evitar|hacer|mejorar)\b)",
    re.IGNORECASE,
)


def extract_headings(raw_text: str) -> list[tuple[int, str]]:
    """Extrae subtítulos H2/H3 fuera de frontmatter y bloques de código."""
    lines = raw_text.splitlines()
    out: list[tuple[int, str]] = []
    in_frontmatter = False
    in_code = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^#{2,3}\s+(.+)$", stripped)
        if m:
            out.append((idx, m.group(1).strip()))
    return out

DEFAULT_THRESHOLDS = {
    "cv_min": 0.45,
    "cv_critical": 0.35,
    "inflesz_min": 55.0,
    "inflesz_critical": 50.0,
    "mente_max_per_100": 1.0,
    "punct_max_per_100": 1.5,
}


def extract_prose_lines(raw_text: str, strip_quotes: bool = True) -> list[tuple[int, str]]:
    """Extrae líneas de prosa limpia desde Markdown/MDX, excluyendo frontmatter,
    bloques de código, <Tabs>, <Bibliography> y (opcionalmente) citas entrecomilladas."""
    lines = raw_text.splitlines()
    out: list[tuple[int, str]] = []
    in_frontmatter = False
    in_code = False
    in_tabs = False
    in_bib = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()

        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue

        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if "<Tabs" in stripped:
            in_tabs = True
            continue
        if "</Tabs>" in stripped:
            in_tabs = False
            continue
        if in_tabs:
            continue

        if "<Bibliography" in stripped:
            in_bib = True
            continue
        if "</Bibliography>" in stripped:
            in_bib = False
            continue
        if in_bib:
            continue

        if not stripped or stripped.startswith("#") or stripped.startswith(">"):
            continue
        if re.match(r"^<[^>]+>$", stripped):
            continue
        if "back-to-sample" in stripped or "news-source" in stripped or "news-tag" in stripped:
            continue
        if strip_quotes and re.match(r'^[-*]\s+[*_]?["«“]', stripped):
            continue

        clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", stripped)
        clean = re.sub(r"<[^>]+>", " ", clean)
        clean = re.sub(r"[*_`]", "", clean)

        if strip_quotes:
            clean = re.sub(r'"[^"\n]{1,220}"', " ", clean)
            clean = re.sub(r"«[^»\n]{1,220}»", " ", clean)
            clean = re.sub(r"“[^”\n]{1,220}”", " ", clean)
            clean = re.sub(r"\(\s*(?:ej:\s*)?[,;\s/o]*\)", " ", clean)

        clean = re.sub(r"\s+", " ", clean).strip()
        if len(clean.split()) < 4:
            continue
        out.append((idx, clean))

    return out


def count_syllables_es(word: str) -> int:
    """Contador aproximado de sílabas en español (diptongos, hiatos y dígrafos)."""
    w = re.sub(r"[^a-záéíóúüñ]", "", word.lower())
    if not w:
        return 0
    w = re.sub(r"([qg])u([eiéí])", r"\1\2", w)
    strong = set("aeoáéó")
    weak_accent = set("íú")

    groups = re.findall(r"[aeiouáéíóúü]+", w)
    syllables = 0
    for g in groups:
        if len(g) == 1:
            syllables += 1
        else:
            count = 1
            for a, b in zip(g, g[1:]):
                if (a in strong and b in strong) or (a in weak_accent) or (b in weak_accent):
                    count += 1
            syllables += count
    return max(1, syllables)


def split_sentences(prose_lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    sentences: list[tuple[int, str]] = []
    for line_no, text in prose_lines:
        parts = re.split(r"(?<=[.!?])\s+", text)
        for p in parts:
            p = p.strip()
            if len(re.findall(r"[A-Za-záéíóúüñÁÉÍÓÚÜÑ0-9]+", p)) >= 2:
                sentences.append((line_no, p))
    return sentences


def audit_text(
    raw: str,
    label: str = "<stdin>",
    thresholds: dict | None = None,
    strip_quotes: bool = True,
) -> dict:
    cfg = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    prose_lines = extract_prose_lines(raw, strip_quotes=strip_quotes)
    sentences = split_sentences(prose_lines)

    all_words = []
    sent_lengths = []
    for _, s in sentences:
        words = re.findall(r"[A-Za-záéíóúüñÁÉÍÓÚÜÑ]+", s)
        if words:
            all_words.extend(words)
            sent_lengths.append(len(words))

    total_words = len(all_words)
    total_sents = len(sent_lengths)
    if total_words == 0 or total_sents == 0:
        return {"file": label, "error": "Sin prosa suficiente para analizar.", "score": 0}

    mean_len = sum(sent_lengths) / total_sents
    variance = sum((x - mean_len) ** 2 for x in sent_lengths) / total_sents
    std_len = math.sqrt(variance)
    cv = std_len / mean_len if mean_len else 0.0

    uniform_streaks = []
    i = 0
    while i <= total_sents - 3:
        window = sent_lengths[i:i + 3]
        w_mean = sum(window) / 3
        if w_mean >= 12 and all(abs(x - w_mean) <= 0.20 * w_mean for x in window):
            uniform_streaks.append((sentences[i][0], window))
            i += 3
        else:
            i += 1

    total_syllables = sum(count_syllables_es(w) for w in all_words)
    inflesz = 206.835 - 62.3 * (total_syllables / total_words) - (total_words / total_sents)

    mente_hits = []
    for line_no, text in prose_lines:
        for w in re.findall(r"\b[A-Za-záéíóúüñÁÉÍÓÚÜÑ]{6,}mente\b", text, re.IGNORECASE):
            if w.lower() not in NON_ADVERB_MENTE:
                mente_hits.append((line_no, w))
    mente_per_100 = (len(mente_hits) / total_words) * 100

    gerund_hits = []
    for line_no, text in prose_lines:
        for m in CONSEQUENCE_GERUND_RE.finditer(text):
            gerund_hits.append((line_no, m.group(0).strip()))

    full_prose = " ".join(t for _, t in prose_lines)
    colons = full_prose.count(":")
    em_dashes = full_prose.count("—")
    punct_per_100 = ((colons + em_dashes) / total_words) * 100

    def find_patterns(patterns: list[str]) -> list[tuple[int, str]]:
        hits = []
        for line_no, text in prose_lines:
            for pat in patterns:
                for m in re.finditer(pat, text, re.IGNORECASE):
                    hits.append((line_no, m.group(0)))
        return hits

    false_contrasts = find_patterns(FALSE_CONTRAST_PATTERNS)
    metatext_hits = find_patterns(METATEXT_PATTERNS)
    calque_hits = find_patterns(CALQUE_PATTERNS)
    passive_hits = find_patterns(EVASIVE_PASSIVE_PATTERNS)

    blacklist_hits = []
    combined_blacklist = list(BLACKLIST_WORDS) + list(cfg.get("custom_blacklist") or [])
    for line_no, text in prose_lines:
        for bw in combined_blacklist:
            if re.search(rf"\b{re.escape(bw)}\b", text, re.IGNORECASE):
                blacklist_hits.append((line_no, bw))

    heading_hits = []
    for line_no, h_text in extract_headings(raw):
        if FORMULAIC_HEADING_RE.search(h_text) or h_text.endswith("?"):
            heading_hits.append((line_no, h_text))

    adj_reps = []
    prev_words: set[str] = set()
    for line_no, s in sentences:
        curr_set = {
            w.lower() for w in re.findall(r"[A-Za-záéíóúüñÁÉÍÓÚÜÑ]{5,}", s)
            if w.lower() not in SPANISH_STOPWORDS
        }
        for w in sorted(curr_set & prev_words):
            adj_reps.append((line_no, w))
        prev_words = curr_set

    score = 100.0
    deductions = []

    if cv < cfg["cv_critical"]:
        score -= 15
        deductions.append(f"-15 Burstiness baja (CV={cv:.2f} < {cfg['cv_critical']:.2f})")
    elif cv < cfg["cv_min"]:
        score -= 6
        deductions.append(f"-6 Burstiness media (CV={cv:.2f} < {cfg['cv_min']:.2f})")

    if uniform_streaks:
        pen = min(12, len(uniform_streaks) * 3)
        score -= pen
        deductions.append(f"-{pen} Rachas de frases uniformes ({len(uniform_streaks)})")

    if inflesz < cfg["inflesz_critical"]:
        score -= 10
        deductions.append(f"-10 Legibilidad pesada (INFLESZ={inflesz:.1f} < {cfg['inflesz_critical']:.1f})")
    elif inflesz < cfg["inflesz_min"]:
        score -= 5
        deductions.append(f"-5 Legibilidad algo densa (INFLESZ={inflesz:.1f} < {cfg['inflesz_min']:.1f})")

    if mente_per_100 > cfg["mente_max_per_100"] * 1.5:
        score -= 10
        deductions.append(f"-10 Exceso de adverbios -mente ({mente_per_100:.2f}/100 pal.)")
    elif mente_per_100 > cfg["mente_max_per_100"]:
        score -= 5
        deductions.append(f"-5 Densidad alta de -mente ({mente_per_100:.2f}/100 pal.)")

    if gerund_hits:
        pen = min(12, len(gerund_hits) * 3)
        score -= pen
        deductions.append(f"-{pen} Gerundios de consecuencia ({len(gerund_hits)})")

    if punct_per_100 > cfg["punct_max_per_100"]:
        score -= 5
        deductions.append(f"-5 Exceso de ':' y '—' ({punct_per_100:.2f}/100 pal.)")

    if false_contrasts:
        pen = min(20, len(false_contrasts) * 5)
        score -= pen
        deductions.append(f"-{pen} Falsos contrastes ({len(false_contrasts)})")

    if metatext_hits:
        pen = min(16, len(metatext_hits) * 4)
        score -= pen
        deductions.append(f"-{pen} Carraspeo / metatexto ({len(metatext_hits)})")

    if blacklist_hits:
        pen = min(15, len(blacklist_hits) * 3)
        score -= pen
        deductions.append(f"-{pen} Palabras en blacklist ({len(blacklist_hits)})")

    if calque_hits:
        pen = min(12, len(calque_hits) * 4)
        score -= pen
        deductions.append(f"-{pen} Calcos del inglés ({len(calque_hits)})")

    if passive_hits:
        pen = min(9, len(passive_hits) * 3)
        score -= pen
        deductions.append(f"-{pen} Pasivas reflejas evasivas ({len(passive_hits)})")

    if heading_hits:
        pen = min(9, len(heading_hits) * 3)
        score -= pen
        deductions.append(f"-{pen} Titulares formulaicos o retóricos ({len(heading_hits)})")

    rep_rate = (len(adj_reps) / total_sents) * 100
    if rep_rate > 15:
        pen = min(10, int((rep_rate - 15) / 3) + 2)
        score -= pen
        deductions.append(f"-{pen} Repetición léxica contigua ({len(adj_reps)} casos)")

    # 7. Métricas de firma de voz del autor (para comparar con voice-profile.json)
    short_punch_ratio = round(sum(1 for x in sent_lengths if x <= 8) / total_sents, 3)
    long_flow_ratio = round(sum(1 for x in sent_lengths if x >= 30) / total_sents, 3)
    single_sent_paras = 0
    for _, p_text in prose_lines:
        p_sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", p_text) if len(s.split()) >= 2]
        if len(p_sents) == 1:
            single_sent_paras += 1
    single_sent_para_ratio = round(single_sent_paras / max(1, len(prose_lines)), 3)
    pero_starters = sum(
        1 for _, s in sentences if re.match(r"^pero\b", s.lower().lstrip("¿¡\"«“' "))
    )

    voice_notes = []
    if cfg.get("forbid_em_dashes") and em_dashes > 0:
        score -= min(6, em_dashes * 2)
        deductions.append(f"-{min(6, em_dashes * 2)} Uso de rayas '—' (tu perfil usa paréntesis)")
    if "min_short_punch_ratio" in cfg and short_punch_ratio < cfg["min_short_punch_ratio"]:
        score -= 4
        deductions.append(
            f"-4 Pocas frases cortas <=8 pal. ({short_punch_ratio:.2f} < {cfg['min_short_punch_ratio']:.2f} de tu voz)"
        )
    if (
        "min_single_sentence_paragraph_ratio" in cfg
        and single_sent_para_ratio < cfg["min_single_sentence_paragraph_ratio"]
    ):
        voice_notes.append(
            f"Párrafos de 1 sola línea: {single_sent_para_ratio:.2f} (tu perfil suele rondar >= {cfg['min_single_sentence_paragraph_ratio']:.2f})"
        )

    return {
        "file": label,
        "words": total_words,
        "sentences": total_sents,
        "mean_len": round(mean_len, 1),
        "std_len": round(std_len, 1),
        "cv": round(cv, 3),
        "uniform_streaks": uniform_streaks,
        "inflesz": round(inflesz, 1),
        "mente_hits": mente_hits,
        "mente_per_100": round(mente_per_100, 2),
        "gerund_hits": gerund_hits,
        "colons": colons,
        "em_dashes": em_dashes,
        "punct_per_100": round(punct_per_100, 2),
        "false_contrasts": false_contrasts,
        "metatext_hits": metatext_hits,
        "blacklist_hits": blacklist_hits,
        "calque_hits": calque_hits,
        "passive_hits": passive_hits,
        "heading_hits": heading_hits,
        "adj_reps_count": len(adj_reps),
        "adj_reps_sample": adj_reps[:10],
        "short_punch_ratio": short_punch_ratio,
        "long_flow_ratio": long_flow_ratio,
        "single_sentence_paragraph_ratio": single_sent_para_ratio,
        "sentence_initial_pero_count": pero_starters,
        "voice_notes": voice_notes,
        "score": max(0, round(score)),
        "deductions": deductions,
    }


def print_report(r: dict) -> None:
    print(f"=== {r['file']} ===")
    if "error" in r:
        print(f"ERROR: {r['error']}\n")
        return
    print(f"PUNTUACION DETERMINISTA: {r['score']}/100 (umbral aprobado: >= 80)")
    print(f"Palabras: {r['words']} | Frases: {r['sentences']} | Media: {r['mean_len']} pal/frase | Sigma: {r['std_len']}")
    print(f"Burstiness CV: {r['cv']} | Rachas uniformes: {len(r['uniform_streaks'])}")
    print(f"INFLESZ (Szigriszt-Pazos): {r['inflesz']} (rango blog técnico: 55-75)")
    print(f"Adverbios -mente: {len(r['mente_hits'])} ({r['mente_per_100']}/100 pal.) | Gerundios consecuencia: {len(r['gerund_hits'])}")
    print(f"Dos puntos (':'): {r['colons']} | Rayas ('—'): {r['em_dashes']} ({r['punct_per_100']}/100 pal.)")
    print(
        f"Firma de voz: frases <=8 pal={r['short_punch_ratio']*100:.0f}% | "
        f"párrafos 1 línea={r['single_sentence_paragraph_ratio']*100:.0f}%"
    )
    print(f"Repeticiones léxicas contiguas: {r['adj_reps_count']}")
    if r.get("voice_notes"):
        for vn in r["voice_notes"]:
            print(f"  [Nota de voz]: {vn}")
    if r["deductions"]:
        print("\nPenalizaciones:")
        for d in r["deductions"]:
            print(f"  {d}")
    for name, key in [
        ("Falsos contrastes", "false_contrasts"),
        ("Metatexto / carraspeo", "metatext_hits"),
        ("Blacklist léxica", "blacklist_hits"),
        ("Gerundios de consecuencia", "gerund_hits"),
        ("Adverbios -mente", "mente_hits"),
        ("Pasivas reflejas evasivas", "passive_hits"),
        ("Calcos del inglés", "calque_hits"),
        ("Titulares formulaicos / retóricos", "heading_hits"),
    ]:
        if r[key]:
            items = ", ".join(f"L{ln}: '{txt}'" for ln, txt in r[key][:10])
            print(f"  [{name}]: {items}")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditor matemático anti-slop para español (fulmina-slop).")
    parser.add_argument("files", nargs="+", help="Archivos .md/.mdx/.txt a auditar")
    parser.add_argument("--profile", type=Path, help="Ruta a voice-profile.json generado por calibrate_voice.py")
    parser.add_argument("--json", action="store_true", help="Devuelve salida en formato JSON")
    parser.add_argument("--keep-quotes", action="store_true", help="No excluir citas entrecomilladas")
    parser.add_argument("--strict", action="store_true", help="Devuelve código de salida 1 si algún archivo baja de 80")
    args = parser.parse_args()

    thresholds = None
    if args.profile and args.profile.exists():
        profile_data = json.loads(args.profile.read_text(encoding="utf-8"))
        thresholds = dict(profile_data.get("thresholds") or {})
        if profile_data.get("custom_blacklist"):
            thresholds["custom_blacklist"] = profile_data["custom_blacklist"]

    results = []
    failed = False
    for file_arg in args.files:
        p = Path(file_arg)
        res = audit_text(
            read_document_text(p),
            label=str(p),
            thresholds=thresholds,
            strip_quotes=not args.keep_quotes,
        )
        results.append(res)
        if res.get("score", 0) < 80:
            failed = True
        if not args.json:
            print_report(res)

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], ensure_ascii=False, indent=2))

    return 1 if (args.strict and failed) else 0


if __name__ == "__main__":
    sys.exit(main())
