"""Traditional-Chinese text primitives for the acadwrite zh mode.

Character-based: no word segmentation. Sentences split on 。！？…, "words"
are hanzi, lexical diversity uses character bigrams. Lexicons and band
tables live in data/*_zh*.json (see calibration/ROADMAP-zh.md); loaders
return None when a file is absent so the English path never half-loads.
"""
import json
import os
import re

from . import ROOT, DATA_DIR

CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
LATIN_RE = re.compile(r"[A-Za-z]")
TERMINALS = "。！？!?…"
PUNCT_FULL = "，。、；：？！「」『』（）《》〈〉【】…—·"
PUNCT_HALF = ",.;:?!\"'()[]<>-"
FULLWIDTH_DIGITS = str.maketrans("０１２３４５６７８９％．", "0123456789%.")
WIDTH_PAIRS = {"０": "0", "１": "1", "２": "2", "３": "3", "４": "4", "５": "5",
               "６": "6", "７": "7", "８": "8", "９": "9", "％": "%", "．": ".",
               "［": "[", "］": "]", "（": "(", "）": ")", "＋": "+", "－": "-",
               "：": ":", "；": ";", "，": ","}
WIDTH_ALL = str.maketrans(WIDTH_PAIRS)
BOOK_TITLE_RE = re.compile(r"《[^》\n]{1,40}》")
BULLET_RE = re.compile(r"^\s*[-*•·、]\s*")

_CACHE = {}


# ------------------------------------------------------------- language
def cjk_count(text):
    return len(CJK_RE.findall(text))


def detect_lang(text, threshold=0.15):
    """'zh' when hanzi make up >= threshold of (hanzi + latin) letters."""
    c, l = cjk_count(text), len(LATIN_RE.findall(text))
    if c + l == 0:
        return "en"
    return "zh" if c / (c + l) >= threshold else "en"


CJK_PUNCT = "，。、；：？！「」『』（）［］《》〈〉【】％"
# NOTE: em dash — and ellipsis … are deliberately excluded: they are common
# in English typography and would misroute English text to the zh path.


def has_cjk_punct(text):
    """True when full-width Chinese punctuation is present (a zh signal even
    in strings too short for hanzi-ratio detection, e.g. '［1］')."""
    return any(c in CJK_PUNCT for c in text)


# ------------------------------------------------------------- units
def hanzi(text):
    return CJK_RE.findall(text)


def char_count(text):
    return len(hanzi(text))


def bigrams(seq):
    return [seq[i] + seq[i + 1] for i in range(len(seq) - 1)]


def sentences(text):
    """Split on terminal punctuation, absorbing trailing closers (」』）】)
    so a quoted sentence stays in one piece; a no-terminal tail is kept."""
    out, buf, i, n = [], [], 0, len(text)
    while i < n:
        ch = text[i]
        buf.append(ch)
        if ch in TERMINALS:
            while i + 1 < n and text[i + 1] in "」』）】":
                i += 1
                buf.append(text[i])
            out.append("".join(buf))
            buf = []
        i += 1
    tail = "".join(buf)
    if tail.strip():
        out.append(tail)
    return [re.sub(r"\s+", " ", s).strip() for s in out if s.strip()]


def _is_table_line(line):
    return line.count("|") >= 2 or line.count("\t") >= 2


def _is_caption(line):
    return bool(re.match(r"^\s*(圖|表|附圖|附表)\s*\d", line))


def _is_equation_line(line):
    return any(c in line for c in "=≈≤≥") and char_count(line) <= 4


def _is_label_line(line):
    s = line.strip()
    return s.endswith(("：", ":")) and char_count(s) <= 16


def _is_heading(block):
    return (not any(t in block for t in TERMINALS + ".")
            and char_count(block) <= 20)


def prose_view(text):
    """Prose view: markdown headings, tables, captions, equations and labels
    removed; each bullet is its own unit (mirrors metrics.prose_text)."""
    units, cur = [], []
    lines = text.splitlines()
    for line in lines:
        if not line.strip():
            if cur:
                units.append(" ".join(cur))
                cur = []
            continue
        s = line.rstrip()
        if (s.lstrip().startswith("#") or _is_table_line(s) or _is_caption(s)
                or _is_equation_line(s) or _is_label_line(s)):
            continue
        if BULLET_RE.match(s):
            if cur:
                units.append(" ".join(cur))
            cur = [s.strip()]
        else:
            cur.append(s.strip())
    if cur:
        units.append(" ".join(cur))
    units = [re.sub(r"\s+", " ", u).strip() for u in units if u.strip()]
    return [u for u in units if not _is_heading(u)]


def prose_text(text):
    return "\n\n".join(prose_view(text))


# ------------------------------------------------------------- punctuation
def punctuation_stats(text):
    """(full_width, half_width, comma_ratio, per_1000_hanzi)."""
    full = sum(1 for ch in text if ch in PUNCT_FULL)
    half = sum(1 for ch in text if ch in PUNCT_HALF)
    commas, periods = text.count("，"), text.count("。")
    n = max(1, char_count(text))
    return {"full": full, "half": half,
            "comma_ratio": commas / max(1, periods),
            "per_1000": 1000.0 * (full + half) / n}


def width_mix(text):
    """Share of half-width punctuation that sits next to hanzi (mixing)."""
    mixed = half = 0
    for i, ch in enumerate(text):
        if ch in PUNCT_HALF:
            half += 1
            near = (text[i - 1] if i else "") + (text[i + 1] if i + 1 < len(text) else "")
            if CJK_RE.search(near):
                mixed += 1
    return mixed / max(1, half)


def emdash_count(text):
    return text.count("——") + text.count("……")


def normalize_width(text):
    """Full-width digits/percent to half-width (for guard span keys)."""
    return text.translate(FULLWIDTH_DIGITS)


# ------------------------------------------------------------- lexicons
def load_json(name):
    """Load data/<name>; None when absent (English path never half-loads)."""
    if name not in _CACHE:
        path = os.path.join(DATA_DIR, name)
        if not os.path.isfile(path):
            _CACHE[name] = None
        else:
            with open(path, encoding="utf-8") as f:
                _CACHE[name] = json.load(f)
    return _CACHE[name]


def spoken_markers():
    data = load_json("spoken_zh.json")
    if not data:
        return [], []
    return data.get("cantonese_markers", []), data.get("spoken_markers", [])


def simplified_ratio(text):
    """Share of hanzi that are simplified-only characters (0.0 when the
    list is not installed)."""
    path = os.path.join(DATA_DIR, "simplified_chars.txt")
    if not os.path.isfile(path):
        return 0.0
    if "simplified" not in _CACHE:
        with open(path, encoding="utf-8") as f:
            _CACHE["simplified"] = {line.strip() for line in f if line.strip()}
    chars = hanzi(text)
    if not chars:
        return 0.0
    return sum(1 for c in chars if c in _CACHE["simplified"]) / len(chars)
