"""Quality gate v2: scored constructs vs data/bands.json, decided by rule.

Six rows are scored (one per construct: readability, sentence length, sentence
variability, hedging, nominalization, cohesion). The other ten rows are
informational: they are either deterministic functions of a scored row
(FKGL/Fog/SMOG/CLI/ARI, CV, % > 30 words) or have no published band (MTLD,
HD-D, AWL). Bands are per genre x section cell; see data/bands.json.
"""
import json
import os

from . import DATA_DIR
from .metrics import analyse as metrics_analyse
from .detect import analyse as detect_analyse, load_phrases
from . import humanize

GENRES = ("essay", "report", "lab")
SECTIONS = ("abstract", "intro", "methods", "results", "discussion", "conclusion")

# (section heading, label, value key, scored construct or None, format)
ROWS = [
    ("Readability", "Flesch Reading Ease", "fre", "readability_fre", ".1f"),
    ("Readability", "Flesch-Kincaid grade", "fkgl", None, ".1f"),
    ("Readability", "Gunning Fog", "fog", None, ".1f"),
    ("Readability", "SMOG", "smog", None, ".1f"),
    ("Readability", "Coleman-Liau", "cli", None, ".1f"),
    ("Readability", "ARI", "ari", None, ".1f"),
    ("Sentence variety", "mean sentence length", "asl", "sentence_mean", ".1f"),
    ("Sentence variety", "sentence-length SD", "sentence_sd", "sentence_sd", ".1f"),
    ("Sentence variety", "sentence-length CV", "sentence_cv", None, ".2f"),
    ("Sentence variety", "% sentences >30 words", "pct_over_30", None, ".1f"),
    ("Lexical diversity", "MTLD", "mtld", None, ".1f"),
    ("Lexical diversity", "HD-D", "hdd", None, ".1f"),
    ("Academic register", "AWL coverage %", "awl_pct", None, ".1f"),
    ("Academic register", "hedges per 1000 words", "hedges_per_1000", "register_hedges", ".1f"),
    ("Academic register", "nominalizations per 1000", "nomz_per_1000", "register_nominalization", ".1f"),
    ("Cohesion", "% sentences with explicit marker", "transitions_pct", "cohesion_transitions", ".1f"),
]
# Rows that are noise below min_words_register words.
LENGTH_SENSITIVE = {"mtld", "hdd", "awl_pct", "hedges_per_1000", "nomz_per_1000", "transitions_pct"}


def load_bands(path=None):
    path = path or os.environ.get("ACADWRITE_BANDS") or os.path.join(DATA_DIR, "bands.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cell_name(genre="essay", section=None):
    if section:
        return section
    return "%s_fulltext" % (genre or "essay")


def resolve_cell(bands, name, _seen=None):
    """Merge a cell over its parent: construct dicts merge key by key.

    Non-dict entries (e.g. a bench-written "n_docs") are ignored: they are
    metadata, not constructs. A circular `inherits` chain raises a clear
    ValueError instead of recursing forever.
    """
    seen = set() if _seen is None else _seen
    if name in seen:
        raise ValueError("circular inherits in bands.json: %s" % name)
    seen.add(name)
    raw = bands["cells"][name]
    parent = raw.get("inherits")
    base = resolve_cell(bands, parent, seen) if parent else {}
    out = {k: dict(v) for k, v in base.items() if isinstance(v, dict)}
    for key, value in raw.items():
        if key == "inherits" or not isinstance(value, dict):
            continue
        out[key] = dict(out.get(key, {}), **value)
    return out


def band_status(value, warn, fail=None, fail_enabled=False):
    """PASS inside warn; FAIL outside fail when enabled; WARN otherwise."""
    if value is None:
        return "n/a", ""
    lo, hi = warn
    if lo <= value <= hi:
        return "PASS", ""
    if fail_enabled and fail is not None and not (fail[0] <= value <= fail[1]):
        return "FAIL", "outside %s-%s" % (fail[0], fail[1])
    return "WARN", "outside %s-%s" % (lo, hi)


def _values(m):
    r, s = m["readability"], m["sentences"]
    words = r["words"]
    return {
        "fre": r["fre"], "fkgl": r["fkgl"], "fog": r["fog"], "smog": r["smog"],
        "cli": r["cli"], "ari": r["ari"],
        "asl": s.get("mean"), "sentence_sd": s.get("sd"), "sentence_cv": s.get("cv"),
        "pct_over_30": s.get("pct_over_30"),
        "mtld": m["mtld"] if words >= 100 else None,
        "hdd": m["hdd"] if words > 42 else None,
        "awl_pct": m.get("awl", {}).get("awl_pct"),
        "hedges_per_1000": m["hedges"]["per_1000_words"],
        "nomz_per_1000": m["nominalization"]["per_1000_words"],
        "transitions_pct": m["transitions"]["pct_sentences_with_marker"],
    }


def evaluate(text, genre="essay", section=None, bands=None, lang="auto"):
    if (lang or "auto") == "auto":
        from . import zh as Z
        lang = Z.detect_lang(text)
    if lang == "zh":
        return evaluate_zh(text, genre=genre, bands=bands)
    bands = bands or load_bands()
    name = cell_name(genre, section)
    cell = resolve_cell(bands, name)
    m = metrics_analyse(text, os.path.join(DATA_DIR, "awl_families.txt"),
                        os.path.join(DATA_DIR, "freq_10k.txt"))
    det = detect_analyse(text, load_phrases())
    words = m["readability"]["words"]
    values = _values(m)
    short = words < bands["min_words_register"]

    rows = []
    for heading, label, key, construct, fmt in ROWS:
        value = values[key]
        if words == 0 or (short and key in LENGTH_SENSITIVE):
            value = None
        row = {"section": heading, "label": label, "value": value, "fmt": fmt,
               "cell": name, "construct": construct, "scored": False,
               "provenance": "informational", "note": ""}
        if construct is None:
            row["status"] = "n/a" if value is None else "INFO"
        else:
            spec = cell.get(construct)
            if spec is None or "warn" not in spec:
                row["status"] = "n/a" if value is None else "INFO"
                row["note"] = "no band for this cell"
            else:
                row["provenance"] = spec.get("provenance", "unreviewed")
                status, note = band_status(value, spec["warn"], spec.get("fail"),
                                           spec.get("fail_enabled", False))
                if spec.get("report_only", False):
                    row["status"] = "n/a" if value is None else "INFO"
                    row["note"] = "report-only in %s" % name
                else:
                    row["status"], row["note"], row["scored"] = status, note, True
        rows.append(row)

    scored = [r for r in rows if r["scored"]]
    fails = sum(1 for r in scored if r["status"] == "FAIL")
    warns = sum(1 for r in scored if r["status"] == "WARN")
    det_fail = det["band"] in ("high", "very high")

    if words < bands["min_words_verdict"]:
        exit_code = 3
        verdict = ("INSUFFICIENT - %d prose words (need %d). Rows are shown for "
                   "information; merge sections and re-run." % (words, bands["min_words_verdict"]))
    elif fails or det_fail or warns >= bands["warn_rows_to_fail"]:
        exit_code = 2
        verdict = "FAIL - %d scored row(s) FAIL, %d WARN, detector band %s" % (fails, warns, det["band"])
    elif warns:
        exit_code = 1
        verdict = "WARN - %d scored row(s) outside the seed band; fix or accept with a reason" % warns
    else:
        exit_code = 0
        verdict = "PASS - every scored row inside the seed bands for %s" % name
        if det["band"] == "insufficient evidence":
            verdict += " (detector: too short to judge stylistically)"
    if short and exit_code != 3:
        verdict += (" (under %d words: register, diversity and cohesion rows are n/a)"
                    % bands["min_words_register"])

    return {
        "file_words": words,
        "rows": rows, "fails": fails, "warns": warns,
        "detect": {k: det[k] for k in ("score", "band", "sev_counts", "reasons",
                                       "hits", "caveat", "min_length_note")},
        "det_fail": det_fail,
        "brief": humanize.build_brief(text, det),
        "verdict": verdict,
        "exit_code": exit_code,
    }


def render(result):
    cell = result["rows"][0]["cell"] if result["rows"] else "-"
    print("=" * 64)
    print("ACADWRITE QUALITY GATE REPORT (cell: %s)" % cell)
    print("=" * 64)
    print("Words: %d" % result["file_words"])
    print()
    last = None
    for row in result["rows"]:
        if row["section"] != last:
            print("-- %s --" % row["section"])
            last = row["section"]
        v = "n/a" if row["value"] is None else format(row["value"], "9" + row["fmt"])
        print("  %-4s  %-38s %9s  %s" % (row["status"], row["label"], v, row["note"]))
    print()
    print("-- AI-style indicators --")
    d = result["detect"]
    score = "n/a" if d["score"] is None else "%s / 100" % d["score"]
    print("  Stylistic AI-likeness: %s -> %s" % (score, str(d["band"]).upper()))
    if d.get("min_length_note"):
        print("  " + d["min_length_note"])
    for reason in d["reasons"]:
        print("    - " + reason)
    print()
    print("-- Top humanization moves --")
    for tip in result["brief"]["tips"][:5]:
        print("  * " + tip)
    print()
    print("VERDICT: %s" % result["verdict"])
    print("Scored rows: %d FAIL, %d WARN (INFO rows never affect the verdict)"
          % (result["fails"], result["warns"]))
    print(d["caveat"])
    print("=" * 64)


# ------------------------------------------------------------------ zh mode
ZH_ROW_ORDER = ["sentence_mean_chars", "sentence_sd_chars", "sentence_cv",
                "punctuation_per_1000", "comma_ratio",
                "connectives_per_1000", "hedges_per_1000",
                "nominalization_per_1000", "de_per_1000", "spoken_per_1000",
                "simplified_ratio", "bigram_ttr_500", "bigram_mtld",
                "sizige_per_1000"]
ZH_LENGTH_SENSITIVE = {"connectives_per_1000", "hedges_per_1000",
                       "nominalization_per_1000", "de_per_1000", "comma_ratio"}
# spoken_per_1000 is NOT length-suppressed: Cantonese/口語 markers are
# near-binary and stable from ~150 hanzi; suppressing them would let a short
# colloquial draft pass the register gate.


def load_bands_zh(path=None):
    path = path or os.environ.get("ACADWRITE_BANDS_ZH") or \
        os.path.join(DATA_DIR, "bands_zh_seed.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _zh_values(m):
    s, p = m["sentence_stats"], m["punctuation"]
    return {
        "sentence_mean_chars": s.get("mean"), "sentence_sd_chars": s.get("sd"),
        "sentence_cv": s.get("cv"),
        "punctuation_per_1000": p.get("per_1000"), "comma_ratio": p.get("comma_ratio"),
        "connectives_per_1000": m["connectives_per_1000"],
        "hedges_per_1000": m["hedges_per_1000"],
        "nominalization_per_1000": m["nominalization_per_1000"],
        "de_per_1000": m["de_per_1000"], "spoken_per_1000": m["spoken_per_1000"],
        "simplified_ratio": m["simplified_ratio"],
        "bigram_ttr_500": m["bigram_ttr_500"], "bigram_mtld": m["bigram_mtld"],
        "sizige_per_1000": None,
    }


def evaluate_zh(text, genre="essay", bands=None):
    from . import metrics as M
    from . import detect as D
    bands = bands or load_bands_zh()
    name = "zh_%s_fulltext" % (genre if genre in ("essay", "report") else "essay")
    cell = resolve_cell(bands, name)
    m = M.analyse_zh(text)
    det = D.analyse_zh(text)
    chars = m["chars"]
    values = _zh_values(m)
    short = chars < bands["min_chars_register"]

    rows = []
    for construct in ZH_ROW_ORDER:
        spec = cell.get(construct)
        value = values[construct]
        if chars == 0 or (short and construct in ZH_LENGTH_SENSITIVE):
            value = None
        row = {"section": "zh", "label": (spec or {}).get("label", construct),
               "value": value, "fmt": ".2f" if construct in
               ("simplified_ratio", "bigram_ttr_500", "comma_ratio") else ".1f",
               "cell": name, "construct": construct, "scored": False,
               "provenance": (spec or {}).get("provenance", "informational"),
               "note": ""}
        if spec is None or "warn" not in spec:
            row["status"] = "n/a" if value is None else "INFO"
            row["note"] = "no band for this cell"
        else:
            status, note = band_status(value, spec["warn"], spec.get("fail"),
                                       spec.get("fail_enabled", False))
            if spec.get("report_only", False):
                row["status"] = "n/a" if value is None else "INFO"
                row["note"] = "report-only in %s" % name
            else:
                row["status"], row["note"], row["scored"] = status, note, True
        rows.append(row)

    scored = [r for r in rows if r["scored"]]
    fails = sum(1 for r in scored if r["status"] == "FAIL")
    warns = sum(1 for r in scored if r["status"] == "WARN")
    det_fail = det["band"] in ("high", "very high")

    if chars < bands["min_chars_verdict"]:
        exit_code = 3
        verdict = ("INSUFFICIENT - %d hanzi (need %d). Rows are shown for "
                   "information." % (chars, bands["min_chars_verdict"]))
    elif fails or det_fail or warns >= bands["warn_rows_to_fail"]:
        exit_code = 2
        verdict = "FAIL - %d scored row(s) FAIL, %d WARN, detector band %s" % (
            fails, warns, det["band"])
    elif warns:
        exit_code = 1
        verdict = "WARN - %d scored row(s) outside the seed band" % warns
    else:
        exit_code = 0
        verdict = "PASS - every scored row inside the seed bands for %s" % name
        if det["band"] == "insufficient evidence":
            verdict += " (detector: too short to judge stylistically)"
    if short and exit_code != 3:
        verdict += (" (under %d hanzi: register rows are n/a)"
                    % bands["min_chars_register"])

    tips = ["刪除套語並以具體事例替代：%s" % h["phrase"] for h in det["hits"][:5]]
    if not tips:
        tips = ["句長、連接詞與標點已在 seed 帶內；按課程要求覆核內容與引用。"]
    return {
        "lang": "zh", "file_words": chars, "chars": chars,
        "rows": rows, "fails": fails, "warns": warns,
        "detect": {k: det[k] for k in ("score", "band", "sev_counts", "reasons",
                                       "hits", "caveat", "min_length_note")},
        "det_fail": det_fail,
        "brief": {"tips": tips, "targets": {}, "substitutions": []},
        "verdict": verdict, "exit_code": exit_code,
    }
