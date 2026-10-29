"""Lexical-diversity contracts.

The strongest tests here compare the shipped implementation against a direct
transcription of the published algorithm (an oracle), not against magic numbers.
"""
import math
import time
from collections import Counter
from math import comb

import pytest

from acadwrite import metrics as M


# --------------------------------------------------------------------- oracles
def naive_mtld(tokens, threshold=0.72, min_factor=10):
    """McCarthy's definition, transcribed literally: close a factor *when* TTR
    crosses the threshold, then credit the trailing segment partially."""
    if not tokens:
        return 0.0
    factors, start, types = 0.0, 0, set()
    for i, tok in enumerate(tokens):
        types.add(tok)
        length = i - start + 1
        if length >= min_factor and len(types) / length < threshold:
            factors += 1
            start, types = i + 1, set()
    if start < len(tokens):
        tail = tokens[start:]
        factors += (1 - len(set(tail)) / len(tail)) / (1 - threshold)
    return len(tokens) / factors if factors > 0 else float(len(tokens))


def naive_hdd(tokens, sample=42):
    n = len(tokens)
    if n <= sample:
        return float(len(set(tokens)))
    return sum(1 - comb(n - f, sample) / comb(n, sample) for f in Counter(tokens).values())


# ------------------------------------------------------------------- HD-D
@pytest.mark.parametrize("tokens", [
    ["a"] * 100,
    ["a", "b"] * 100,
    ["w%d" % i for i in range(100)],
    [str(i % 7) for i in range(300)],
])
def test_hdd_matches_exact_hypergeometric(tokens):
    assert M.hdd(tokens) == pytest.approx(naive_hdd(tokens), abs=1e-9)


def test_hdd_is_bounded_by_the_sample_size(sample):
    words = M.tokenize(sample[1])
    assert 0.0 <= M.hdd(words) <= 42.0


def test_hdd_short_text_returns_type_count():
    tokens = ["a", "b", "c"]
    assert M.hdd(tokens) == 3.0


def test_hdd_single_type_is_one():
    assert M.hdd(["a"] * 500) == pytest.approx(1.0, abs=1e-9)


# ------------------------------------------------------------------- MTLD
def test_mtld_all_unique_returns_length():
    tokens = ["w%d" % i for i in range(120)]
    assert M.mtld(tokens) == 120.0


@pytest.mark.xfail(
    strict=True,
    reason="end-of-text handling closes the last factor early: 200 identical tokens "
           "must give 20 factors -> MTLD 10.0, implementation returns 9.003",
)
def test_mtld_one_type_repeated_is_exactly_ten():
    assert M.mtld(["x"] * 200) == pytest.approx(10.0, abs=1e-9)


@pytest.mark.xfail(
    strict=True,
    reason="systematic low bias (1.9-15.9% on our samples): final-token partial credit "
           "replaces a completed factor, so MTLD depends on where the text ends",
)
@pytest.mark.parametrize("name", ["sample_abstract", "sample_academic", "test_converged"])
def test_mtld_matches_published_algorithm(sample_text, name):
    tokens = M.tokenize(sample_text(name))
    assert M.mtld(tokens) == pytest.approx(naive_mtld(tokens), rel=0.01)


def test_mtld_is_positive_and_finite(sample):
    value = M.mtld(M.tokenize(sample[1]))
    assert math.isfinite(value) and value >= 1.0


def test_mtld_length_sensitivity_is_documented(sample_text):
    """MTLD must move < 5% when a text is exactly duplicated (else it is just TTR)."""
    tokens = M.tokenize(sample_text("sample_academic"))
    base, doubled = M.mtld(tokens), M.mtld(tokens + tokens)
    assert base == pytest.approx(doubled, rel=0.05)


def test_hdd_is_nearly_length_invariant(sample_text):
    tokens = M.tokenize(sample_text("sample_academic"))
    assert M.hdd(tokens + tokens) == pytest.approx(M.hdd(tokens), abs=1.0)


# -------------------------------------------------------------------- TTR
def test_ttr_bounds(sample):
    value = M.ttr(M.tokenize(sample[1]))
    assert 0.0 < value <= 1.0


# -------------------------------------------------------------- performance
def test_quadratic_mtld_stays_within_budget(sample_text):
    tokens = (M.tokenize(sample_text("sample_academic")) * 5)[:5000]
    start = time.perf_counter()
    M.mtld(tokens)
    M.hdd(tokens)
    assert time.perf_counter() - start < 2.0
