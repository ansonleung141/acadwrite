"""Combined quality gate: metrics vs researched bands + AI-style score + brief.

Bands from research/03-metrics.md (published STEM full-text readability,
Coh-Metrix norms, AWL coverage studies, stance studies).
"""
import os

from . import DATA_DIR
from .metrics import analyse as metrics_analyse
from .detect import analyse as detect_analyse, load_phrases
from . import humanize


def _band(value, lo, hi):
    if value is None:
        return "n/a", ""
    if lo is not None and value < lo:
        return "FAIL", "below %s" % lo
    if hi is not None and value > hi:
        return "FAIL", "above %s" % hi
    if (lo and value < 1.1 * lo) or (hi and value > 0.9 * hi):
        return "WARN", "borderline"
    return "PASS", ""


def evaluate(text):
    m = metrics_analyse(text,
                        os.path.join(DATA_DIR, "awl_families.txt"),
                        os.path.join(DATA_DIR, "freq_10k.txt"))
    det = detect_analyse(text, load_phrases())
    words = m["readability"]["words"]

    def add(section, label, value, lo, hi, fmt=".1f"):
        status, note = _band(value, lo, hi)
        return {"section": section, "label": label, "value": value,
                "status": status, "note": note, "fmt": fmt}

    rows = []
    r = m["readability"]
    rows += [
        add("Readability", "Flesch Reading Ease", r["fre"], 30, 50),
        add("Readability", "Flesch-Kincaid grade", r["fkgl"], 12, 16),
        add("Readability", "Gunning Fog", r["fog"], 12, 18),
        add("Readability", "SMOG", r["smog"], 12, 16),
        add("Readability", "Coleman-Liau", r["cli"], 10, 16),
        add("Readability", "ARI", r["ari"], 10, 16),
    ]
    s = m["sentences"]
    rows += [
        add("Sentence variety", "mean sentence length", s.get("mean"), 18, 25),
        add("Sentence variety", "sentence-length SD", s.get("sd"), 8, None),
        add("Sentence variety", "sentence-length CV", s.get("cv"), 0.40, 0.55, ".2f"),
        add("Sentence variety", "% sentences >30 words", s.get("pct_over_30"), None, 15),
    ]
    rows.append(add("Lexical diversity", "MTLD", m["mtld"] if words >= 100 else None, 70, 110))
    rows.append(add("Lexical diversity", "HD-D", m["hdd"] if words > 42 else None, 32, 38))
    awl = m.get("awl", {})
    rows.append(add("Academic register", "AWL coverage %", awl.get("awl_pct"), 7, 12))
    rows.append(add("Academic register", "hedges per 1000 words",
                    m["hedges"]["per_1000_words"], 10, 25))
    rows.append(add("Academic register", "nominalizations per 1000",
                    m["nominalization"]["per_1000_words"], 40, 90))
    rows.append(add("Cohesion", "% sentences with explicit marker",
                    m["transitions"]["pct_sentences_with_marker"], 20, 35))

    fails = sum(1 for x in rows if x["status"] == "FAIL")
    warns = sum(1 for x in rows if x["status"] == "WARN")
    det_fail = det["band"] in ("high", "very high")
    det_warn = det["band"] == "moderate"
    exit_code = 2 if (fails or det_fail) else 1 if (warns or det_warn) else 0

    brief = humanize.build_brief(text, det)

    return {
        "file_words": words,
        "rows": rows, "fails": fails, "warns": warns,
        "detect": {k: det[k] for k in ("score", "band", "sev_counts", "reasons",
                                       "hits", "caveat", "min_length_note")},
        "det_fail": det_fail,
        "brief": brief,
        "verdict": ("HARD FAIL - fix FAIL rows and the AI-style band before submission"
                    if exit_code == 2
                    else "WARN - borderline rows; fix the flagged ones, then submit"
                    if exit_code == 1
                    else "PASS - within researched bands for strong undergraduate writing"),
        "exit_code": exit_code,
    }


def render(result):
    print("=" * 64)
    print("ACADWRITE QUALITY GATE REPORT")
    print("=" * 64)
    print("Words: %d" % result["file_words"])
    print()
    last = None
    for row in result["rows"]:
        if row["section"] != last:
            print("-- %s --" % row["section"])
            last = row["section"]
        if row["value"] is None:
            v = "n/a (short)"
        else:
            v = format(row["value"], "9" + row["fmt"])
        print("  %-4s  %-38s %s  %s" % (row["status"], row["label"], v, row["note"]))
    print()
    print("-- AI-style indicators --")
    d = result["detect"]
    print("  Composite score: %s / 100 -> %s" % (d["score"], d["band"].upper()))
    if d.get("min_length_note"):
        print("  " + d["min_length_note"])
    for r_ in d["reasons"]:
        print("    - " + r_)
    print()
    print("-- Top humanization moves --")
    for t in result["brief"]["tips"][:5]:
        print("  * " + t)
    print()
    print("VERDICT: %s" % result["verdict"])
    print("Failures: %d  Warnings: %d" % (result["fails"], result["warns"]))
    print(d["caveat"])
    print("=" * 64)
