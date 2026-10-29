"""Humanization briefs and a safe word-swap pass.

The brief tells a reviser WHAT to change; --apply performs only safe
word/phrase-level swaps. Real humanization is a rewrite by the agent,
guided by this brief plus the 'humanizer' skill patterns; word swaps alone
read as edited-by-machine. The goal is natural, varied, specific prose,
not tricking detectors (research/04-detection.md).
"""
import re

from .detect import load_phrases


def build_brief(text, det):
    tips = []
    ss = det["sentence_stats"]
    if ss.get("cv", 1) < 0.40:
        tips.append("Vary sentence rhythm (CV %.2f). Split two or three of the longest "
                    "sentences and merge a short pair; humans average ~8 words SD on "
                    "sentence length." % ss["cv"])
    if ss.get("pct_over_30", 0) > 15:
        tips.append("%.0f%% of sentences exceed 30 words - split the worst offenders, "
                    "keep under 15%%." % ss["pct_over_30"])
    op = det["openers"]
    if op["pct_same_opener"] >= 12:
        tips.append("%.0f%% of sentences start with '%s'. Recast at least half: move the "
                    "subject first or open with a time/place phrase."
                    % (op["pct_same_opener"], op["top_opener"]))
    for r in det["reasons"]:
        if "copula" in r or "participle" in r or "negative" in r or "dash" in r or "transition" in r:
            tips.append("Rewrite: " + r + " - use plain 'is/has', end clauses at the verb, "
                        "drop decorative -ing tails and filler connectors.")
    if det["paragraph_stats"].get("cv", 1) < 0.4 and det["paragraph_stats"].get("n", 0) >= 4:
        tips.append("Paragraph lengths are uniform (CV %.2f). Fold one short paragraph into "
                    "its neighbour and split the longest." % det["paragraph_stats"]["cv"])
    if det["frequency"].get("pct_beyond5000", 100) < 8 and det["frequency"].get("pct_top1000", 0) > 75:
        tips.append("Vocabulary sits in the smooth mid-frequency band (GLTR tell). Add a few "
                    "precise technical terms and concrete nouns; the discipline jargon that "
                    "belongs in the course is exactly what an expert student uses.")
    targets = {
        "sentence_sd_ge": 8.0, "sentence_cv_ge": 0.40, "pct_over30_le": 15.0,
        "marker_pct_le": 45.0,
        "sev3_hits": "<3 distinct severity-3 phrases per 150 words",
    }
    subst = []
    for h in det["hits"]:
        alt = h["alternatives"][0] if h["alternatives"] else ""
        if alt:
            subst.append({"phrase": h["phrase"], "line": h["line"],
                          "suggest": alt, "also": h["alternatives"][1:3]})
    return {
        "tips": tips, "targets": targets, "substitutions": subst,
        "note": ("Word swaps alone read as edited-by-machine; combine them with the structural "
                 "tips and a full rewrite pass (see the humanizer skill patterns)."),
    }


def apply_substitutions(text, phrases):
    """Replace dictionary phrases with their first alternative (case-preserving)."""
    lines = text.splitlines()
    changed = []
    out_lines = []
    ordered = sorted(phrases, key=lambda p: -len(p["phrase"]))
    for line in lines:
        out = line
        for p in ordered:
            alt = (p["alternatives"] or [""])[0]
            if not alt:
                continue
            pattern = r"\b" + re.escape(p["phrase"]) + r"\b"

            def repl(m, alt=alt):
                s = m.group(0)
                if s.isupper():
                    return alt.upper()
                if s[0].isupper():
                    return alt[:1].upper() + alt[1:]
                return alt

            new = re.sub(pattern, repl, out, flags=re.IGNORECASE)
            if new != out:
                changed.append((p["phrase"], alt))
                out = new
        out_lines.append(out)
    return "\n".join(out_lines), changed
