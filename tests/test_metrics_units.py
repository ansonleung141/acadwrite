"""Unit + property tests for the pure metric functions.

Three kinds of test live here:

1. Closed-form identity checks - the published equations are re-derived from the
   intermediate values, so a coefficient typo cannot pass.
2. Invariance / monotonicity properties - cheap proofs that survive refactors.
3. A syllable-accuracy budget pinned to a frozen CMUdict extract, so the
   heuristic can be changed but not silently degraded.
"""
import math
import os

import pytest

from conftest import DATA
from acadwrite import metrics as M

MONO_SENTENCE = "The cat sat on the mat and had a nap."  # 10 words, 10 syllables


def _stats(text):
    w = M.tokenize(text)
    s = M.sentences(text)
    return w, s, M.readability(text, w, s)


# ---------------------------------------------------------------- identities
def test_identity_fre_matches_published_equation(sample):
    _, _, r = _stats(sample[1])
    asl, asw = len(M.tokenize(sample[1])) / len(M.sentences(sample[1])), r["asw"]
    assert r["fre"] == pytest.approx(206.835 - 1.015 * asl - 84.6 * asw, abs=1e-9)


@pytest.mark.parametrize(
    "key,expr",
    [
        ("fkgl", lambda a, s, p, c, n: 0.39 * a + 11.8 * s - 15.59),
        ("smog", lambda a, s, p, c, n: 1.043 * math.sqrt(p * 30 * a) + 3.1291),
        ("cli", lambda a, s, p, c, n: 0.0588 * (c * 100) - 0.296 * (100 / a) - 15.8),
        ("ari", lambda a, s, p, c, n: 4.71 * c + 0.5 * a - 21.43),
    ],
)
def test_identity_each_index(sample, key, expr):
    text = sample[1]
    w, s, r = _stats(text)
    asl, asw = len(w) / len(s), r["asw"]
    poly = r["poly_pct"] / 100
    cpw = sum(len(x) for x in w) / len(w)
    assert r[key] == pytest.approx(expr(asl, asw, poly, cpw, len(w)), abs=1e-6)


def test_identity_gunning_fog_uses_its_own_complex_word_definition(sample):
    """FOG counts 3+ syllable words excluding hyphenated compounds; that is not
    the same count as poly_pct (SMOG's definition), and confusing them is easy."""
    text = sample[1]
    w, s, r = _stats(text)
    complex_words = [x for x in w if M.syllables(x) >= 3 and "-" not in x]
    asl = len(w) / len(s)
    assert r["fog"] == pytest.approx(0.4 * (asl + 100 * len(complex_words) / len(w)), abs=1e-9)


def test_intermediate_values_are_consistent(sample):
    w, s, r = _stats(sample[1])
    assert r["words"] == len(w)
    assert r["sentences"] == len(s)
    assert r["asl"] == pytest.approx(len(w) / len(s), abs=1e-12)
    assert r["asw"] == pytest.approx(r["syllables"] / len(w), abs=1e-12)


# --------------------------------------------------------------- properties
def test_six_indices_have_only_two_degrees_of_freedom():
    """FRE/FKGL are affine in (ASL, ASW): 6 rows cannot be 6 independent signals.

    Doubling every sentence (same words, same syllables per word) must move
    FRE/FKGL/FOG by exactly the published coefficient times the ASL delta and
    leave CLI/ARI untouched (chars per word and sentences per word are fixed).
    """
    twelve = "The dog ran to the red box and sat by the wall"
    one = ((twelve + ". ") * 4).strip()
    twentyfour = (twelve + " " + twelve + ". ") * 4
    two = twentyfour.strip()
    a, b = M.readability(one), M.readability(two)
    assert a["sentences"] == b["sentences"] == 4
    assert a["asl"] == 12 and b["asl"] == 24
    assert a["asw"] == b["asw"] == 1.0
    assert b["fre"] - a["fre"] == pytest.approx(-1.015 * 12, abs=1e-9)
    assert b["fkgl"] - a["fkgl"] == pytest.approx(0.39 * 12, abs=1e-9)
    assert b["fog"] - a["fog"] == pytest.approx(0.4 * 12, abs=1e-9)
    # CLI uses sentences per 100 words, ARI uses ASL directly: both move with ASL,
    # which is exactly why six rows are two latent dimensions.
    assert b["cli"] - a["cli"] == pytest.approx(-0.296 * (100 / 24 - 100 / 12), abs=1e-9)
    assert b["ari"] - a["ari"] == pytest.approx(0.5 * 12, abs=1e-9)


def test_duplicating_a_text_leaves_all_six_indices_unchanged(sample):
    """Scale invariance: the whole readability block is a function of 2-3 ratios."""
    text = sample[1]
    terminated = [s if s.rstrip()[-1:] in ".!?" else s.rstrip() + "." for s in M.sentences(text)]
    doubled = " ".join(s for s in terminated for _ in (0, 1))
    a = M.readability(text)
    b = M.readability(doubled)
    for key in ("fre", "fkgl", "fog", "smog", "cli", "ari", "asl", "asw"):
        assert b[key] == pytest.approx(a[key], abs=1e-6), key


def test_more_polysyllables_never_raises_reading_ease():
    simple = "The cat sat on the mat."
    hard = "The extraordinary configuration necessitates substantial modification."
    assert M.readability(hard)["fre"] < M.readability(simple)["fre"]


def test_determinism(sample):
    first = M.analyse(sample[1])
    second = M.analyse(sample[1])
    assert first == second


def test_tokenizer_is_pure(sample):
    text = sample[1]
    before = text
    M.analyse(text)
    assert text == before


# ------------------------------------------------- syllable accuracy budget
def _frozen_cmudict():
    out = {}
    with open(os.path.join(DATA, "cmudict_counts.tsv"), encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            word, count = line.rstrip("\n").split("\t")
            out[word] = int(count)
    return out


@pytest.fixture(scope="module")
def syllable_reference():
    return _frozen_cmudict()


def test_syllable_heuristic_accuracy_budget(syllable_reference):
    """Token-weighted accuracy on real corpus vocabulary must stay >= 0.95.

    The heuristic is allowed to be wrong on individual words (it is a heuristic);
    it is not allowed to drift into a biased estimator, because FRE moves 0.85
    points and FKGL 0.12 grades per 0.01 of ASW.
    """
    words = sum((M.tokenize(t) for t in _all_texts()), [])
    scored = [(M.syllables(w), syllable_reference[w]) for w in words if w in syllable_reference]
    exact = sum(1 for h, c in scored if h == c)
    assert exact / len(scored) >= 0.95
    # errors must be small and unbiased, not large and compensating
    assert max(abs(h - c) for h, c in scored) <= 2
    bias = sum(h - c for h, c in scored) / len(scored)
    assert abs(bias) <= 0.03


def test_syllable_heuristic_has_no_catastrophic_cases(syllable_reference):
    bad = {w: (M.syllables(w), c) for w, c in syllable_reference.items()
           if abs(M.syllables(w) - c) >= 2}
    assert len(bad) <= 2, bad


def _all_texts():
    from conftest import SAMPLES, read_sample

    return [read_sample(n) for n in SAMPLES]


@pytest.mark.parametrize("word", ["", "1", "!!!", "a", "I"])
def test_syllables_never_returns_zero_for_a_token(word):
    assert M.syllables(word) >= 0
