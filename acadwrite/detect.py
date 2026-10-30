"""Stylistic AI-likeness for academic text (detector v2).

A revision aid, not an authorship verdict. Each feature is converted to a
continuous contribution against a seed baseline (data/detector-baselines.json);
spans are attributed to exactly one feature; technical text with poor
coverage in the frequency list has its frequency feature switched off instead
of being called "smooth". See research/07-detection-science.md.
"""
import json
import math
import os
import re
from collections import Counter

from . import DATA_DIR
from .metrics import (tokenize, sentences, sentence_stats, prose_text, prose_units,
                      load_freq, TRANSITIONS, STOP)

CAVEAT = ("Stylistic AI-likeness is a revision signal, not evidence of authorship. "
          "It cannot tell AI generation from AI polishing, human editing, or L2 "
          "academic style; real detectors misclassify human text at high rates "
          "(61.3% false positives on non-native writers, Liang et al. 2023).")
BANDS = ((25, "low"), (45, "moderate"), (70, "high"), (101, "very high"))
MIN_WORDS = 100
MIN_SENTENCES = 5

COPULA_RE = re.compile(r"\b(?:serves|stands|functions|acts)\s+as\b|\bis\s+a\s+testament\b", re.I)
PARTICIPLE_TAIL_RE = re.compile(
    r",\s+(?:resulting|ensuring|underscoring|highlighting|emphasizing|showcasing|"
    r"reflecting|symbolizing|contributing|demonstrating|leading|enabling|allowing|"
    r"fostering)\b", re.I)
NEG_PAR_RE = re.compile(r"\bnot\s+only\b(?:(?!\bnot\s+only\b).){0,80}?\bbut\b", re.I)

_CACHE = {}


def load_phrases(path=None):
    path = path or os.path.join(DATA_DIR, "phrases.json")
    if path not in _CACHE:
        with open(path, encoding="utf-8") as f:
            _CACHE[path] = json.load(f)
    return _CACHE[path]


def load_baselines(path=None):
    path = path or os.path.join(DATA_DIR, "detector-baselines.json")
    if path not in _CACHE:
        with open(path, encoding="utf-8") as f:
            _CACHE[path] = json.load(f)
    return _CACHE[path]


def _rank():
    key = "rank"
    if key not in _CACHE:
        _CACHE[key] = load_freq(os.path.join(DATA_DIR, "freq_10k.txt"))
    return _CACHE[key]


# ------------------------------------------------------------------ spans
def phrase_hits(text, phrases):
    """Dictionary hits; longest phrase wins overlapping spans on a line."""
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        spans = []
        for p in phrases:
            for m in re.finditer(r"\b" + re.escape(p["phrase"]) + r"\b", low):
                spans.append((m.start(), m.end(), p))
        spans.sort(key=lambda t: (t[0], t[0] - t[1]))
        last_end = -1
        for s, e, p in spans:
            if s >= last_end:
                hits.append({"phrase": p["phrase"], "severity": p["severity"], "line": i,
                             "start": s, "end": e, "context": line.strip()[:150],
                             "alternatives": p["alternatives"][:4]})
                last_end = e
    return hits


def _regex_spans(text, pattern, taken):
    """Matches of pattern that do not overlap an already-attributed span."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in pattern.finditer(line):
            if any(l == i and m.start() < e and s < m.end() for l, s, e in taken):
                continue
            out.append({"line": i, "start": m.start(), "end": m.end(), "text": m.group(0)})
            taken.append((i, m.start(), m.end()))
    return out


# --------------------------------------------------------- structural stats
def opener_stats(text):
    """Repetitive openers among sentences that do NOT open with a transition
    (transition openers are attributed to the transition feature only)."""
    sents = sentences(text)
    if not sents:
        return {"pct_same_opener": 0.0, "top_opener": "", "pct_transition_opener": 0.0,
                "n_sentences": 0}
    openers = [(tokenize(s) or [""])[0] for s in sents]
    n = len(openers)
    plain = [o for o in openers if o not in TRANSITIONS]
    top_word, top_n = (Counter(plain).most_common(1)[0] if plain else ("", 0))
    return {"pct_same_opener": 100 * top_n / n, "top_opener": top_word,
            "pct_transition_opener": 100 * (n - len(plain)) / n, "n_sentences": n}


def paragraph_stats(text):
    paras = [p for p in re.split(r"\n\s*\n", text)
             if p.strip() and not re.match(r"[-*\u2022]\s", p.strip())]
    lens = [len(tokenize(p)) for p in paras]
    if len(lens) < 2:
        return {"n": len(lens), "mean": lens[0] if lens else 0, "sd": 0.0, "cv": 0.0}
    mean = sum(lens) / len(lens)
    sd = math.sqrt(sum((x - mean) ** 2 for x in lens) / len(lens))
    return {"n": len(lens), "mean": mean, "sd": sd, "cv": sd / mean if mean else 0.0}


def _refine_line(raw, needle, fallback):
    """Find the source line of a phrase matched inside a joined prose unit."""
    want = re.sub(r"\s+", " ", needle.lower())
    lines = raw.splitlines()
    stop = min(len(lines), fallback + 12)
    for i in range(max(0, fallback - 1), stop):
        if want in re.sub(r"\s+", " ", lines[i].lower()):
            return i + 1
    return fallback


def transition_pct(text):
    sents = sentences(text)
    if not sents:
        return 0.0
    return 100 * sum(1 for s in sents if (tokenize(s) or [""])[0] in TRANSITIONS) / len(sents)


def freq_profile(text, rank):
    """Content-word frequency profile. Out-of-list words are counted as rare
    (rank > 10k), never dropped; coverage reports how much of the text the
    list knows, so jargon-heavy text can be detected and excluded."""
    content = [w for w in tokenize(text) if w not in STOP and len(w) > 2]
    n = max(1, len(content))
    in_list = [w for w in content if w in rank]
    return {
        "content_words": len(content),
        "coverage": len(in_list) / n,
        "pct_top1000": 100 * sum(1 for w in content if rank.get(w, 10 ** 9) <= 1000) / n,
        "pct_beyond5000": 100 * sum(1 for w in content if rank.get(w, 10 ** 9) > 5000) / n,
        "oov_pct": 100 * (n - len(in_list)) / n,
    }


# ----------------------------------------------------------------- scoring
def contribution(value, spec):
    """weight * clamp(excess / 3), excess = robust z in the AI direction.
    Median-0 count features use the raw count instead of a z-score."""
    if value is None:
        return 0.0, None
    if spec["median"] == 0:
        z = value / max(spec["mad"], 1e-9)
    else:
        z = (value - spec["median"]) / (1.4826 * spec["mad"])
    excess = z if spec["direction"] == "high" else -z
    return spec["weight"] * max(0.0, min(1.0, excess / 3.0)), round(z, 3)


def band_of(score):
    for edge, name in BANDS:
        if score < edge:
            return name
    return "very high"


def analyse(text, phrases=None, rank=None):
    phrases = phrases if phrases is not None else load_phrases()
    rank = rank if rank is not None else _rank()
    base = load_baselines()["features"]
    blocks = prose_units(text)
    prose = "\n\n".join(u for u, _ in blocks)
    words = tokenize(prose)
    n_words = max(1, len(words))

    # Matching runs on the prose units (the same view the metrics score), so
    # tables, captions, headings and hard-wrapped lines cannot inflate or
    # deflate the score. Each hit is mapped back to its source line.
    hits, negpar, copula, tails = [], [], [], []
    for unit, line0 in blocks:
        nspans = _regex_spans(unit, NEG_PAR_RE, [])
        taken = [(s["line"], s["start"], s["end"]) for s in nspans]
        uhits = [h for h in phrase_hits(unit, phrases)
                 if not any(h["start"] < e and s < h["end"] for _, s, e in taken)]
        taken += [(h["line"], h["start"], h["end"]) for h in uhits]
        ucop = _regex_spans(unit, COPULA_RE, taken)
        utails = _regex_spans(unit, PARTICIPLE_TAIL_RE, taken)
        for h in uhits:
            h["line"] = _refine_line(text, h["phrase"], line0)
        for s in nspans + ucop + utails:
            s["line"] = _refine_line(text, s["text"], line0)
        hits.extend(uhits)
        negpar.extend(nspans)
        copula.extend(ucop)
        tails.extend(utails)
    sev = Counter(h["severity"] for h in hits)
    weighted = sev[3] * 6 + sev[2] * 2.5 + sev[1] * 1
    density = 150 * weighted / n_words

    ss = sentence_stats(prose)
    op = opener_stats(prose)
    ps = paragraph_stats(prose)
    fp = freq_profile(prose, rank)
    n_sent = ss.get("n", 0)
    dashes = prose.count("\u2014") + prose.count("\u2013")

    values = {
        "phrase_hits_weighted_per_150": density,
        "sentence_cv": ss.get("cv"),
        "opener_top_pct": op["pct_same_opener"],
        "transitions_marker_pct": transition_pct(prose),
        "copula_per_1000": 1000 * len(copula) / n_words,
        "participle_per_1000": 1000 * len(tails) / n_words,
        "negpar_per_1000": 1000 * len(negpar) / n_words,
        "emdash_per_250": 250 * dashes / n_words,
        "para_cv": ps["cv"],
        "freq_top1000_pct": fp["pct_top1000"],
    }
    reasons, features = [], {}
    for name, spec in base.items():
        value = values[name]
        if name == "sentence_cv" and n_sent < spec.get("minimum_sentences", 0):
            value = None
            reasons.append("sentence rhythm not scored: %d sentences (< %d)"
                           % (n_sent, spec["minimum_sentences"]))
        if name == "para_cv" and ps["n"] < spec.get("minimum_paragraphs", 0):
            value = None
        if name == "freq_top1000_pct" and fp["coverage"] < spec.get("coverage_gate", 0):
            value = None
            reasons.append("frequency profile suppressed: %.0f%% of content words are in "
                           "the 10k list (< %.0f%%), typical of technical text"
                           % (100 * fp["coverage"], 100 * spec["coverage_gate"]))
        points, z = contribution(value, spec)
        features[name] = {"value": value, "z": z, "points": round(points, 2)}
        if points >= 1:
            reasons.append("%s = %.2f (+%.1f)" % (name, value, points))

    total = min(100.0, sum(f["points"] for f in features.values()))
    insufficient = len(words) < MIN_WORDS or n_sent < MIN_SENTENCES
    spans = []
    for h in hits:
        spans.append({"text": h["phrase"], "line": h["line"], "feature": "phrase_dictionary",
                      "severity": h["severity"]})
    for feature, found in (("copula_avoidance", copula), ("participle_tail", tails),
                           ("negative_parallelism", negpar)):
        for s in found:
            spans.append({"text": s["text"], "line": s["line"], "feature": feature})

    return {
        "score": None if insufficient else round(total, 1),
        "band": "insufficient evidence" if insufficient else band_of(total),
        "score_label": "stylistic AI-likeness",
        "features": features,
        "spans": spans[:40], "spans_total": len(spans),
        "hits": hits, "sev_counts": dict(sev),
        "weighted_hits_per_150": round(density, 2),
        "sentence_stats": ss, "openers": op, "paragraph_stats": ps, "frequency": fp,
        "copula": len(copula), "participle_tails": len(tails), "neg_parallelism": len(negpar),
        "reasons": reasons,
        "min_length_note": ("Under %d words or %d sentences: not enough evidence for a band."
                            % (MIN_WORDS, MIN_SENTENCES) if insufficient else None),
        "caveat": CAVEAT,
    }


# ------------------------------------------------------------------ zh mode
NEGPAR_ZH_RE = re.compile(r"不(?:僅|但不僅|但).{0,40}?(?:而且|還|更)|不但.{0,40}?(?:而且|還|更)")
ZH_MIN_CHARS = 150
ZH_MIN_SENT = 5


def load_phrases_zh(path=None):
    data = None
    if path:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    else:
        from . import zh as Z
        data = Z.load_json("phrases_zh.json")
    if data and path:
        _CACHE["phrases_zh"] = data
    return data


def load_baselines_zh():
    from . import zh as Z
    data = Z.load_json("detector_baselines_zh.json")
    if data is None:
        raise FileNotFoundError("data/detector_baselines_zh.json missing")
    return data


def phrase_hits_zh(units, phrases):
    """Dictionary hits per prose unit; longest phrase wins overlapping spans."""
    hits = []
    for idx, unit in enumerate(units, 1):
        spans = []
        for p in phrases:
            for m in re.finditer(re.escape(p["phrase"]), unit):
                spans.append((m.start(), m.end(), p))
        spans.sort(key=lambda t: (t[0], t[0] - t[1]))
        last_end = -1
        for s, e, p in spans:
            if s >= last_end:
                hits.append({"phrase": p["phrase"], "severity": p["severity"],
                             "line": idx, "start": s, "end": e,
                             "context": unit.strip()[:150],
                             "alternatives": p.get("alternatives", [])[:4]})
                last_end = e
    return hits


def _zh_spans(units, pattern, taken):
    out = []
    for idx, unit in enumerate(units, 1):
        for m in pattern.finditer(unit):
            if any(i == idx and m.start() < e and s < m.end() for i, s, e in taken):
                continue
            out.append({"line": idx, "start": m.start(), "end": m.end(),
                        "text": m.group(0)})
            taken.append((idx, m.start(), m.end()))
    return out


def analyse_zh(text, phrases=None):
    """Stylistic AI-likeness for Traditional-Chinese text (revision signal,
    not an authorship verdict). Features and weights: data/detector_baselines_zh.json;
    rationale and citations in calibration/zh-norms.md."""
    from . import zh as Z
    from . import metrics as M
    phrases = (phrases or {"phrases": []}) if phrases is not None else None
    if phrases is None:
        phrases = load_phrases_zh() or {"phrases": []}
    phrases = phrases["phrases"]
    base = load_baselines_zh()["features"]
    units = Z.prose_view(text)
    prose = "\n\n".join(units)
    chars = Z.char_count(prose)
    sents = Z.sentences(prose)
    lens = [Z.char_count(s) for s in sents if Z.char_count(s) > 0]

    hits = phrase_hits_zh(units, phrases)
    sev = Counter(h["severity"] for h in hits)
    weighted = sev[3] * 6 + sev[2] * 2.5 + sev[1] * 1
    density = 150.0 * weighted / max(1, chars)

    negpar = _zh_spans(units, NEGPAR_ZH_RE, [])
    taken = [(s["line"], s["start"], s["end"]) for s in negpar]
    # dictionary hits overlapping a negpar span belong to the construction
    hits = [h for h in hits
            if not any(h["line"] == i and h["start"] < e and s < h["end"]
                       for i, s, e in taken)]

    m = M.analyse_zh(text)
    if sents:
        openers = [s[:2] for s in sents]
        top_word, top_n = Counter(openers).most_common(1)[0]
        opener_pct = 100 * top_n / len(sents)
    else:
        top_word, opener_pct = "", 0.0

    values = {
        "phrase_density_per_150": density,
        "negpar_per_1000": 1000.0 * len(negpar) / max(1, chars),
        "opener_top_pct": opener_pct,
        "transitions_initial_pct": m["connectives_initial_pct"],
        "sentence_cv": m["sentence_stats"]["cv"],
        "spoken_per_1000": m["spoken_per_1000"],
        "simplified_ratio": m["simplified_ratio"],
        "width_mix": m["width_mix"],
        "emdash_per_250": m["emdash_per_250"],
    }
    reasons, features = [], {}
    for name, spec in base.items():
        value = values[name]
        if name == "sentence_cv" and len(lens) < 5:
            value = None
            reasons.append("sentence rhythm not scored: %d sentences (< 5)" % len(lens))
        points, z = contribution(value, spec)
        features[name] = {"value": value, "z": z, "points": round(points, 2)}
        if points >= 1:
            reasons.append("%s = %s (+%.1f)" % (name,
                           "None" if value is None else "%.3f" % value, points))

    total = min(100.0, sum(f["points"] for f in features.values()))
    insufficient = chars < ZH_MIN_CHARS or len(lens) < ZH_MIN_SENT
    spans = [{"text": h["phrase"], "line": h["line"],
              "feature": "phrase_dictionary", "severity": h["severity"]}
             for h in hits]
    spans += [{"text": s["text"], "line": s["line"],
               "feature": "negative_parallelism"} for s in negpar]
    return {
        "score": None if insufficient else round(total, 1),
        "band": "insufficient evidence" if insufficient else band_of(total),
        "score_label": "stylistic AI-likeness (zh)",
        "features": features,
        "spans": spans[:40], "spans_total": len(spans),
        "hits": hits, "sev_counts": dict(sev),
        "weighted_hits_per_150": round(density, 2),
        "sentence_stats": m["sentence_stats"], "chars": chars,
        "reasons": reasons,
        "min_length_note": ("Under %d hanzi or %d sentences: not enough evidence "
                            "for a band." % (ZH_MIN_CHARS, ZH_MIN_SENT)
                            if insufficient else None),
        "caveat": CAVEAT,
        "lang": "zh",
    }
