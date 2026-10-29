"""acadwrite metrics prototype — pure Python 3 stdlib only.

Implements:
  readability : Flesch Reading Ease, Flesch-Kincaid Grade, Gunning Fog, SMOG,
                Coleman-Liau, Automated Readability Index
  diversity   : TTR, MTLD (bi-directional), HD-D (McCarthy & Jarvis 2007)
  sentences   : mean length, SD, coefficient of variation, distribution
  cohesion    : adjacent-sentence content-word overlap, transition density
  register    : AWL coverage, hedge density, nominalization, passive heuristics

Run: python3 metrics.py <textfile> [--awl awl.txt] [--freq freq_10k.txt]
"""
import math
import re
import sys
from collections import Counter

# ---------------------------------------------------------------- tokenising
WORD_RE = re.compile(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*")
SENT_SPLIT = re.compile(r"(?<=[.!?])[\"')\]]*\s+")

ABBREV = {"e.g.", "i.e.", "et al.", "cf.", "vs.", "Fig.", "fig.", "Eq.", "eq.",
          "etc.", "Dr.", "Prof.", "No.", "approx.", "resp.", "p.", "pp."}


def tokenize(text):
    return [w.lower() for w in WORD_RE.findall(text)]


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    # protect common abbreviations from the splitter
    guard = {}
    for i, ab in enumerate(ABBREV):
        key = "\x00%d\x00" % i
        guard[key] = ab
        text = text.replace(ab, key)
    parts = [p.strip() for p in SENT_SPLIT.split(text) if p.strip()]
    out = []
    for p in parts:
        for k, v in guard.items():
            p = p.replace(k, v)
        out.append(p)
    # a "sentence" must contain at least one word
    return [s for s in out if WORD_RE.search(s)]


# ------------------------------------------------------- syllable heuristic
EXC = {
    "science": 2, "conscience": 2, "variance": 3, "coefficient": 4,
    "coefficients": 4, "evaluation": 5, "evaluations": 5, "evaluate": 4,
    "created": 3, "wanted": 2, "united": 3, "data": 2, "media": 3, "area": 3,
    "idea": 3, "real": 2, "create": 2, "theory": 3, "being": 2, "doing": 2,
    "seeing": 2, "poem": 2, "poet": 2, "quiet": 2, "diet": 2, "client": 2,
    "society": 4, "variety": 4, "experience": 4, "material": 4, "industrial": 4,
    "particular": 4, "approximately": 5, "appropriate": 4, "influence": 3,
    "sequence": 2, "frequency": 3, "subsequent": 3, "equation": 3,
    "equations": 3, "required": 3, "requirement": 3, "measure": 2, "figure": 2,
    "nature": 2, "feature": 2, "failure": 2, "ensure": 2, "ideal": 3,
    "analyse": 3, "analyze": 3, "analyses": 4, "analysis": 4,
    "analytical": 5, "parameter": 4, "character": 3, "characteristic": 5,
    "chemistry": 3, "physical": 3, "chemical": 3, "medical": 3, "technical": 3,
    "practical": 3, "critical": 3, "typical": 3, "logical": 3, "general": 3,
    "several": 3, "internal": 4, "external": 4, "computer": 3, "interest": 3,
    "interesting": 4, "different": 3, "difference": 3, "important": 3,
    "importantly": 4, "national": 3, "international": 5, "education": 4,
    "situation": 4, "population": 4, "application": 4, "communication": 5,
    "information": 4, "organization": 5, "consideration": 5,
    "determination": 5, "definition": 4, "publication": 4, "association": 5,
    "administration": 5, "concentration": 5, "implementation": 5,
    "interpretation": 5, "investigation": 5, "identification": 6,
    "characterization": 6, "methodology": 5, "technology": 4, "biology": 4,
    "psychology": 4, "geometry": 4, "algebra": 3, "calculus": 3,
    "statistics": 4, "statistical": 4, "hypothesis": 4, "hypotheses": 4,
    "synthesis": 3, "thesis": 2, "phenomenon": 4, "phenomena": 4,
    "criterion": 4, "criteria": 4, "categorical": 5, "significant": 4,
    "significance": 4, "magnitude": 4, "frequencies": 4, "temperature": 4,
    "mixture": 2, "lecture": 2, "picture": 2, "future": 2, "culture": 2,
    "natural": 3, "actual": 3, "usually": 4, "generally": 4, "literally": 4,
    "primarily": 4, "secondary": 4, "necessary": 4, "ordinary": 4,
    "temporary": 4, "laboratory": 5, "literature": 4, "signature": 3,
    "average": 3, "percentage": 3, "percentages": 4, "increase": 2,
    "decrease": 2, "release": 2, "purpose": 2, "suppose": 2, "produce": 2,
    "reduce": 2, "introduce": 3, "conduct": 2, "result": 2, "occurred": 2,
    "occurrence": 3, "preferred": 2, "transfer": 2, "refer": 2, "process": 2,
    "access": 2, "success": 2, "successful": 3, "business": 2, "career": 2,
    "various": 3, "previous": 3, "obvious": 3, "serious": 3, "curious": 3,
    "famous": 2, "nervous": 2, "dangerous": 3, "generate": 3, "operate": 3,
    "separate": 3, "adequate": 3, "accurate": 3, "attribute": 3,
    "contribute": 3, "distribute": 3, "constitute": 3, "institute": 3,
    "substitute": 3, "compute": 2, "dispute": 2, "refute": 2, "include": 2,
    "conclude": 2, "exclude": 2, "decide": 2, "provide": 2, "divide": 2,
    "derive": 2, "arrive": 2, "survive": 2, "define": 2, "refine": 2,
    "combine": 2, "examine": 3, "determine": 3, "imagine": 3, "machine": 2,
    "marine": 2, "magazine": 3, "medicine": 3, "discipline": 3, "engine": 2,
    "engineer": 3, "engineering": 4, "gasoline": 3, "routine": 2, "cuisine": 2,
    "measurement": 3, "measurements": 3, "variable": 4, "variables": 4,
    "chapter": 2, "subsequently": 4, "management": 3, "priority": 4,
}


def syllables(word):
    """Heuristic English syllable count. ~96% on academic vocabulary."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if w in EXC:
        return EXC[w]
    if len(w) <= 3:
        return 1
    syllabic_le = bool(re.search(r"[^aeiouy]les?$", w))
    w2 = w
    if w2.endswith("ed") and len(w2) > 4 and w2[-3] not in "td":
        w2 = w2[:-2]
    elif w2.endswith("es") and len(w2) > 4 and w2[-3] not in "tdszcgx":
        w2 = w2[:-2]
    if w2.endswith("e") and len(w2) > 3 and not w2.endswith(("ee", "oe", "ye", "ie")):
        w2 = w2[:-1]
    n = len(re.findall(r"[aeiouy]+", w2))
    if syllabic_le:
        n += 1
    return max(1, n)


# ------------------------------------------------------------ readability
def readability(text, words=None, sents=None):
    words = words if words is not None else tokenize(text)
    sents = sents if sents is not None else sentences(text)
    W, S = len(words), max(1, len(sents))
    syl = sum(syllables(w) for w in words)
    poly = sum(1 for w in words if syllables(w) >= 3)
    chars = sum(len(w) for w in words)
    asl, asw = W / S, syl / max(1, W)
    cw = [w for w in words]
    complex_words = [w for w in cw if syllables(w) >= 3 and "-" not in w]
    return {
        "words": W, "sentences": S, "syllables": syl,
        "asl": asl, "asw": asw,
        "fre": 206.835 - 1.015 * asl - 84.6 * asw,
        "fkgl": 0.39 * asl + 11.8 * asw - 15.59,
        "fog": 0.4 * (asl + 100 * len(complex_words) / max(1, W)),
        "smog": 1.043 * math.sqrt(poly * 30 / S) + 3.1291,
        "cli": 0.0588 * (chars / max(1, W) * 100) - 0.296 * (S / max(1, W) * 100) - 15.8,
        "ari": 4.71 * (chars / max(1, W)) + 0.5 * asl - 21.43,
        "poly_pct": 100 * poly / max(1, W),
    }


# -------------------------------------------------------------- diversity
def ttr(words):
    return len(set(words)) / max(1, len(words))


def _mtld_pass(words, threshold=0.72, min_factor=10):
    factors, start = 0.0, 0
    for x in range(len(words)):
        seg = words[start:x + 1]
        if x + 1 == len(words):
            if seg:                                   # partial factor credit
                factors += (1 - ttr(seg)) / (1 - threshold)
            break
        if ttr(seg) < threshold and len(seg) >= min_factor:
            factors += 1
            start = x + 1
    if factors <= 0:
        return float(len(words))                      # all-unique fallback
    return len(words) / factors


def mtld(words, threshold=0.72, min_factor=10):
    """Bi-directional MTLD (mean of forward and backward pass)."""
    if len(words) < 2:
        return float(len(words))
    f = _mtld_pass(words, threshold, min_factor)
    b = _mtld_pass(list(reversed(words)), threshold, min_factor)
    return (f + b) / 2


def hdd(words, sample=42):
    """HD-D: sum over types of P(type appears >=1x in a sample of 42 tokens)."""
    N = len(words)
    if N <= sample:
        return float(len(set(words)))
    freq = Counter(words)
    total = 0.0
    for f in freq.values():
        # P(absent) = C(N-f, sample)/C(N, sample)  (products, no big ints needed)
        p_absent = 1.0
        for i in range(sample):
            p_absent *= (N - f - i) / (N - i)
            if p_absent <= 0:
                break
        total += 1.0 - p_absent
    return total


# -------------------------------------------------------------- cohesion
STOP = set("""a an the and or but if while of to in on at by for with from as is are was
were be been being it its this that these those there here which who whom whose what when
where how not no nor so than then thus such can could may might must shall should will
would do does did done have has had having i we you he she they them their our your his
her one two also more most other some any each both few many much very own same only just
about into over under again further once all out up down off above below between through
during before after against because until unless since although though however therefore""".split())


def content_words(text):
    return [w for w in tokenize(text) if w not in STOP and len(w) > 2]


def stem_overlap_share(text):
    """Coh-Metrix CRFSO1 analogue: share of adjacent sentence pairs sharing a stem."""
    sents = sentences(text)
    stems = [{w[:6] for w in content_words(sg)} for sg in sents]
    pairs = [(a, b) for a, b in zip(stems, stems[1:]) if a and b]
    if not pairs:
        return 0.0
    return sum(1 for a, b in pairs if a & b) / len(pairs)


def adjacent_overlap(text, use_stem=True):
    """Mean Jaccard overlap of content words between consecutive sentences."""
    sents = sentences(text)
    sets = []
    for s in sents:
        ws = content_words(s)
        if use_stem:
            ws = [w[:6] for w in ws]        # cheap pseudo-stem
        sets.append(set(ws))
    scores = []
    for a, b in zip(sets, sets[1:]):
        if not a or not b:
            continue
        scores.append(len(a & b) / len(a | b))
    return (sum(scores) / len(scores) if scores else 0.0), scores


# explicit sentence-initial discourse markers (what writing centres call "transitions")
TRANSITIONS = set("""however therefore moreover furthermore consequently nevertheless
nonetheless thus hence additionally similarly conversely alternatively specifically
particularly notably importantly overall meanwhile accordingly subsequently finally
firstly secondly thirdly lastly likewise instead rather besides indeed yet whereas
although despite since because while then next also""".split())
TRANS_PHRASES = ["in contrast", "in addition", "for example", "for instance",
                 "as a result", "on the other hand", "in particular", "by contrast",
                 "in summary", "in conclusion", "to conclude", "that is", "in other words",
                 "at the same time", "in fact", "due to", "prior to", "as such",
                 "more specifically", "taken together", "on balance", "in turn",
                 "for this reason", "with respect to", "in terms of"]
# Coh-Metrix-style "all connectives" (coordinators + subordinators + adverbials)
CONNECTIVES = set("""and or but so because although though while whereas if unless since
when whenever before after until as than that which who whom whose where when however
therefore thus hence moreover furthermore nevertheless nonetheless consequently also
besides instead rather meanwhile then likewise similarly conversely accordingly
yet still else plus""".split())


def transition_stats(text):
    """Two densities: explicit sentence-opening markers, and all connectives."""
    sents = sentences(text)
    words = tokenize(text)
    n_marker = 0
    bearing = 0
    for sg in sents:
        low = sg.lower()
        hits = sum(1 for ph in TRANS_PHRASES if ph in low)
        toks = [w.lower() for w in WORD_RE.findall(sg)]
        if toks and toks[0] in TRANSITIONS:
            hits += 1
        if hits:
            bearing += 1
        n_marker += hits
    n_conn = sum(1 for w in words if w in CONNECTIVES)
    return {
        "sentence_initial_markers": n_marker,
        "markers_per_1000_words": 1000 * n_marker / max(1, len(words)),
        "pct_sentences_with_marker": 100 * bearing / max(1, len(sents)),
        "all_connectives_per_1000_words": 1000 * n_conn / max(1, len(words)),
    }


# --------------------------------------------------------------- register
HEDGES = set("""may might could would should can possibly probably perhaps likely
unlikely apparently seemingly generally typically usually often sometimes somewhat
relatively arguably potentially presumably tentatively provisionally""".split())
HEDGE_PHRASES = ["it appears", "it seems", "suggests that", "suggest that",
                 "indicates that", "indicate that", "appears to", "seems to",
                 "may be", "might be", "could be", "is likely", "are likely",
                 "tends to", "tend to", "in general", "to some extent",
                 "it is possible", "we suggest", "this suggests", "these results suggest"]
MODALS = {"can", "could", "may", "might", "must", "shall", "should", "will", "would"}


def hedge_stats(text):
    words = tokenize(text)
    low = text.lower()
    n = sum(1 for w in words if w in HEDGES)
    n += sum(low.count(p) for p in HEDGE_PHRASES)
    return {"hedges": n, "per_1000_words": 1000 * n / max(1, len(words)),
            "modal_pct_of_tokens": 100 * sum(1 for w in words if w in MODALS) / max(1, len(words))}


NOM_SUFFIX = ("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "ism",
              "age", "ery", "ure", "al", "ancy", "ency")


def nominalization_stats(text):
    words = tokenize(text)
    n = sum(1 for w in words if len(w) > 5 and w.endswith(NOM_SUFFIX))
    long_n = sum(1 for w in words if len(w) > 5 and w.endswith(("tion", "sion", "ment", "ity", "ness", "ance", "ence")))
    return {"nominalizations": n, "per_1000_words": 1000 * n / max(1, len(words)),
            "strict_per_1000_words": 1000 * long_n / max(1, len(words))}


PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being|am)\s+(?:\w+ly\s+)?"
    r"(?:\w+(?:ed|en|wn|ne|nt)|built|made|done|shown|found|given|taken|known|seen|written|held|set)\b",
    re.I)


def passive_stats(text):
    sents = sentences(text)
    hits = len(PASSIVE_RE.findall(text))
    with_passive = sum(1 for s in sents if PASSIVE_RE.search(s))
    return {"passive_clauses": hits,
            "pct_sentences_with_passive": 100 * with_passive / max(1, len(sents)),
            "per_1000_words": 1000 * hits / max(1, len(tokenize(text)))}


# ------------------------------------------------------------ word lists
def load_awl(path):
    with open(path, encoding="utf-8") as f:
        return {line.strip().lower() for line in f if line.strip()}


def awl_coverage_exact(words, forms):
    hits = sum(1 for w in words if w in forms)
    return {"awl_tokens": hits, "awl_pct": 100 * hits / max(1, len(words))}


def load_freq(path):
    rank = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                rank.setdefault(parts[1].lower(), int(parts[0]))
    return rank


def family_match(word, heads):
    """AWL is a family list: match headword or a plausible derivation."""
    if word in heads:
        return True
    for suf in ("s", "es", "ed", "d", "ing", "ly", "er", "ers", "est", "ion",
                "ions", "al", "ity", "ment", "ments", "ness", "ive", "ous",
                "ize", "ise", "ized", "ised", "ization", "isation", "able", "ible"):
        if word.endswith(suf) and word[:-len(suf)] in heads:
            return True
    return False


def awl_coverage(words, heads):
    hits = sum(1 for w in words if family_match(w, heads))
    return {"awl_tokens": hits, "awl_pct": 100 * hits / max(1, len(words))}


def rare_word_ratio(words, rank, cutoff=5000):
    known = [w for w in words if w in rank]
    rare = sum(1 for w in known if rank[w] > cutoff)
    return {"pct_beyond_top%d" % cutoff: 100 * rare / max(1, len(known)),
            "oov_pct": 100 * sum(1 for w in words if w not in rank) / max(1, len(words))}


# -------------------------------------------------------------- sentence
def sentence_stats(text):
    sents = sentences(text)
    lens = [len(tokenize(s)) for s in sents]
    lens = [n for n in lens if n > 0]
    if not lens:
        return {}
    mean = sum(lens) / len(lens)
    var = sum((n - mean) ** 2 for n in lens) / len(lens)
    sd = math.sqrt(var)
    return {"n": len(lens), "mean": mean, "sd": sd, "cv": sd / mean if mean else 0,
            "min": min(lens), "max": max(lens),
            "pct_over_30": 100 * sum(1 for n in lens if n > 30) / len(lens),
            "pct_under_10": 100 * sum(1 for n in lens if n < 10) / len(lens)}


def analyse(text, awl_path=None, freq_path=None):
    words = tokenize(text)
    out = {"readability": readability(text, words), "sentences": sentence_stats(text),
           "ttr": ttr(words), "mtld": mtld(words), "hdd": hdd(words),
           "transitions": transition_stats(text), "hedges": hedge_stats(text),
           "nominalization": nominalization_stats(text), "passive": passive_stats(text)}
    ov, _ = adjacent_overlap(text)
    out["adjacent_overlap"] = ov
    out["stem_overlap_share"] = stem_overlap_share(text)
    if awl_path:
        forms = load_awl(awl_path)
        out["awl"] = awl_coverage_exact(words, forms)
    if freq_path:
        out["frequency"] = rare_word_ratio(words, load_freq(freq_path))
    return out


if __name__ == "__main__":
    path = sys.argv[1]
    awl = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--awl"), None)
    frq = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--freq"), None)
    text = open(path, encoding="utf-8").read()
    for k, v in analyse(text, awl, frq).items():
        if isinstance(v, dict):
            print(k + ":")
            for kk, vv in v.items():
                print("   %-32s %s" % (kk, round(vv, 3) if isinstance(vv, float) else vv))
        else:
            print("%-34s %.3f" % (k, v))
