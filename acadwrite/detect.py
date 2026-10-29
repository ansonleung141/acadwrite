"""AI-style analysis for academic texts.

Scores STYLE indicators that research correlates with LLM-generated prose:
GLTR-style word-frequency profiles, GPTZero-style burstiness, AI-focal
vocabulary, structural uniformity (research/04-detection.md).

This is a revision aid, not an authorship verdict. Independent benchmarks
show detectors misclassify human text at high rates (Liang et al. 2023:
61.3% false-positive rate on non-native writers), so a low score here does
not prove human authorship, and a high score calls for revision, not panic.
"""
import math
import os
import re
from collections import Counter

from . import DATA_DIR
from .metrics import (tokenize, sentences, sentence_stats, transition_stats,
                      load_freq, TRANSITIONS)

# ---------------------------------------------------------------- phrases
def load_phrases(path=None):
    path = path or os.path.join(DATA_DIR, "phrases.json")
    with open(path, encoding="utf-8") as f:
        return json_load(f)


def json_load(f):
    import json
    return json.load(f)


def phrase_hits(text, phrases):
    """Find dictionary hits; longest phrase wins overlapping spans."""
    hits = []
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        low = line.lower()
        spans = []
        for p in phrases:
            pattern = r"\b" + re.escape(p["phrase"]) + r"\b"
            for m in re.finditer(pattern, low):
                spans.append((m.start(), m.end(), p))
        spans.sort(key=lambda t: (t[0], t[0] - t[1]))  # position, longest first
        last_end = -1
        for s, e, p in spans:
            if s >= last_end:
                hits.append({"phrase": p["phrase"], "severity": p["severity"],
                             "line": i, "context": line.strip()[:150],
                             "alternatives": p["alternatives"][:4]})
                last_end = e
    return hits


# ------------------------------------------------------- structural tells
COPULA_RE = re.compile(
    r"\b(?:serves|stands|functions|acts)\s+as\b|\bis\s+a\s+testament\b", re.I)
PARTICIPLE_TAIL_RE = re.compile(
    r",\s+(?:resulting|ensuring|underscoring|highlighting|emphasizing|showcasing|"
    r"reflecting|symbolizing|contributing|demonstrating|leading|enabling|allowing|"
    r"fostering)\b", re.I)
NEG_PAR_RE = re.compile(
    r"\bnot\s+only\b(?:(?!\bnot\s+only\b).){0,80}?\bbut\b", re.I)


def opener_stats(text):
    sents = sentences(text)
    if not sents:
        return {"pct_same_opener": 0.0, "top_opener": "", "pct_transition_opener": 0.0}
    openers = []
    for s in sents:
        toks = tokenize(s)
        openers.append(toks[0] if toks else "")
    c = Counter(openers)
    top_word, top_n = c.most_common(1)[0]
    n = len(openers)
    return {"pct_same_opener": 100 * top_n / n, "top_opener": top_word,
            "pct_transition_opener": 100 * sum(1 for o in openers if o in TRANSITIONS) / n}


def paragraph_stats(text):
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    lens = [len(tokenize(p)) for p in paras]
    if len(lens) < 2:
        return {"n": len(lens), "mean": lens[0] if lens else 0, "sd": 0.0, "cv": 0.0}
    mean = sum(lens) / len(lens)
    sd = math.sqrt(sum((x - mean) ** 2 for x in lens) / len(lens))
    return {"n": len(lens), "mean": mean, "sd": sd, "cv": sd / mean if mean else 0.0}


def monotony_runs(lens):
    best = cur = 1
    for a, b in zip(lens, lens[1:]):
        if abs(a - b) <= 2:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return best


def freq_profile(text, rank):
    words = tokenize(text)
    known = [w for w in words if w in rank]
    n = max(1, len(known))
    t100 = sum(1 for w in known if rank[w] <= 100)
    t1000 = sum(1 for w in known if rank[w] <= 1000)
    t5000 = sum(1 for w in known if rank[w] <= 5000)
    return {
        "pct_top100": 100 * t100 / n,
        "pct_top1000": 100 * t1000 / n,
        "pct_top5000": 100 * t5000 / n,
        "pct_beyond5000": 100 * (n - t5000) / n,
        "oov_pct": 100 * sum(1 for w in words if w not in rank) / max(1, len(words)),
    }


def analyse(text, phrases=None, rank=None):
    phrases = phrases if phrases is not None else load_phrases()
    if rank is None:
        rank = load_freq(os.path.join(DATA_DIR, "freq_10k.txt"))
    words = tokenize(text)
    hits = phrase_hits(text, phrases)
    sev = Counter(h["severity"] for h in hits)
    weighted = sev[3] * 6 + sev[2] * 2.5 + sev[1] * 1
    density = 150 * weighted / max(1, len(words))       # weighted hits per 150 words
    score = min(40.0, density * 6)
    reasons = []
    if hits:
        reasons.append("%d AI-focal phrase hits (%d sev3 / %d sev2 / %d sev1)"
                       % (len(hits), sev[3], sev[2], sev[1]))
    ss = sentence_stats(text)
    cv = ss.get("cv", 0.0)
    if cv < 0.35:
        score += 20
        reasons.append("sentence-length CV %.2f < 0.35 (low burstiness; human ~0.4-0.55)" % cv)
    elif cv < 0.45:
        score += 10
        reasons.append("sentence-length CV %.2f < 0.45" % cv)
    op = opener_stats(text)
    if op["pct_same_opener"] >= 20:
        score += 15
        reasons.append("%.0f%% of sentences open with '%s' (repetitive openers)"
                       % (op["pct_same_opener"], op["top_opener"]))
    elif op["pct_same_opener"] >= 12:
        score += 8
        reasons.append("%.0f%% of sentences open with '%s'" % (op["pct_same_opener"], op["top_opener"]))
    tr = transition_stats(text)
    if tr.get("pct_sentences_with_marker", 0) > 45:
        score += 10
        reasons.append("%.0f%% of sentences carry an explicit transition marker (>45%% = mechanical)"
                       % tr["pct_sentences_with_marker"])
    n_cop = len(COPULA_RE.findall(text))
    n_tail = len(PARTICIPLE_TAIL_RE.findall(text))
    n_neg = len(NEG_PAR_RE.findall(text))
    if n_cop:
        score += min(9, n_cop * 3)
        reasons.append("%d copula-avoidance constructions (serves as / stands as / testament)" % n_cop)
    if n_tail:
        score += min(8, n_tail * 2)
        reasons.append("%d participle-tail clauses (', resulting in', ', showcasing')" % n_tail)
    if n_neg:
        score += min(6, n_neg * 3)
        reasons.append("%d negative-parallelism constructions (not only... but)" % n_neg)
    em = text.count("\u2014") + text.count("\u2013")
    if em > max(2, len(words) / 250):
        score += 4
        reasons.append("%d em/en dashes" % em)
    ps = paragraph_stats(text)
    if ps["n"] >= 4 and ps["cv"] < 0.4:
        score += 6
        reasons.append("paragraph-length CV %.2f < 0.4 (uniform paragraph sizes)" % ps["cv"])
    fp = freq_profile(text, rank)
    if fp["pct_beyond5000"] < 8 and fp["pct_top1000"] > 75:
        score += 8
        reasons.append("GLTR profile: very few rare words, heavy middle-frequency smoothing")
    lens = [len(tokenize(s)) for s in sentences(text)]
    mono = monotony_runs(lens)
    score = min(100.0, score)
    band = "low" if score < 25 else "moderate" if score < 45 else "high" if score < 70 else "very high"
    return {
        "score": round(score, 1), "band": band,
        "hits": hits, "sev_counts": dict(sev),
        "weighted_hits_per_150": round(density, 2),
        "threshold_hits_per_150": 18.0,
        "sentence_stats": ss, "openers": op, "paragraph_stats": ps,
        "frequency": fp, "copula": n_cop, "participle_tails": n_tail,
        "neg_parallelism": n_neg, "monotony_run": mono,
        "reasons": reasons,
        "min_length_note": ("Sample is under 300 words; indicators are noisy below this length."
                            if len(words) < 300 else None),
        "caveat": ("Style indicators only - not an authorship verdict. Detectors are unreliable "
                   "in both directions; use this to guide revision, not to certify or condemn."),
    }
