"""Register-metric contracts: AWL coverage, hedges, nominalizations, transitions.

These metrics are pure lexicon heuristics, so the tests pin *lexicon behaviour*
(recall, double counting, false positives) rather than statistics.
"""
import os

import pytest

from conftest import DATA, ROOT
from acadwrite import metrics as M


def _forms():
    with open(os.path.join(ROOT, "data", "awl_families.txt"), encoding="utf-8") as f:
        return {line.strip().lower() for line in f if line.strip()}


# ------------------------------------------------------------------- AWL
def test_awl_list_is_clean():
    forms = _forms()
    assert len(forms) > 3000
    for word in ("the", "and", "of", "in", "as", "so", "this"):
        assert word not in forms, "function word %r leaked into the AWL family list" % word


def test_awl_coverage_counts_inflections():
    forms = _forms()
    text = "The conclusion follows from the analysis of the data and the methods."
    assert M.awl_coverage_exact(M.tokenize(text), forms)["awl_tokens"] == 4


@pytest.mark.xfail(strict=True,
                   reason="suffix stripping cannot map conclusion->conclude or analysis->analyse; "
                          "qa.py only works because it passes the 3,085-form list to the exact matcher")
@pytest.mark.parametrize("word,head", [("conclusion", "conclude"), ("analysis", "analyse"),
                                       ("methodological", "method")])
def test_family_match_derivations(word, head):
    assert M.family_match(word, {head}) is True


# ----------------------------------------------------------------- hedges
@pytest.mark.xfail(strict=True,
                   reason="double count: 'may' counted as a token and 'may be' as a phrase, so one "
                          "hedge is scored twice (research note 7.3 flags exactly this)")
def test_hedge_phrase_does_not_double_count():
    assert M.hedge_stats("This may be true.")["hedges"] == 1


@pytest.mark.xfail(strict=True,
                   reason="epistemic verbs matched only inside fixed phrases; bare "
                          "'indicate/suggest/appear/estimate' are invisible")
def test_bare_epistemic_verbs_are_hedges():
    assert M.hedge_stats("The data indicate a trend.")["hedges"] >= 1


def test_modal_hedges_are_counted():
    assert M.hedge_stats("The result may reflect drift.")["hedges"] >= 1


# -------------------------------------------------------- nominalizations
def test_nominalization_strict_is_subset_of_wide(sample_text):
    for name in ("sample_abstract", "sample_academic", "test_human"):
        stats = M.nominalization_stats(sample_text(name))
        assert stats["strict_per_1000_words"] <= stats["per_1000_words"] + 1e-9


@pytest.mark.xfail(strict=True,
                   reason="-al suffix counts adjectives (general, material, critical) as nominalizations")
def test_adjectives_are_not_nominalizations():
    assert M.nominalization_stats("The general material was critical.")["nominalizations"] == 0


# ---------------------------------------------------------------- passive
def test_passive_regex_catches_canonical_form():
    assert M.passive_stats("The sample was heated for two hours.")["passive_clauses"] == 1


def test_passive_regex_known_false_positive():
    """Documented limitation: stative 'is located' fires the regex.  The metric is
    reported as 'possible passive'; this test freezes today's behaviour."""
    assert M.passive_stats("The sensor is located on the roof.")["passive_clauses"] == 1


# ------------------------------------------------------------- transitions
def test_sentence_initial_marker_detected():
    stats = M.transition_stats("However, the value rose. The trend held.")
    assert stats["pct_sentences_with_marker"] == pytest.approx(50.0)


def test_informal_connectors_are_invisible_to_the_metric():
    """Anson's own connectors (so / and / This is because) are not in TRANSITIONS,
    which is why voice mode fails the 20-35% band by construction."""
    assert M.transition_stats("So the value rose. And the trend held.")["sentence_initial_markers"] == 0


def test_marker_density_is_bounded(sample):
    stats = M.transition_stats(sample[1])
    assert 0.0 <= stats["pct_sentences_with_marker"] <= 100.0
