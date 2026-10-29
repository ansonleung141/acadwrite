"""Detector v2 contracts: direction, coverage gate, span attribution, evidence floor."""
import os

import pytest

from conftest import ROOT, read_sample
from acadwrite import detect as D


def tech():
    with open(os.path.join(ROOT, "samples", "fixture_tech.txt"), encoding="utf-8") as f:
        return f.read()


def test_ai_sample_scores_high():
    assert D.analyse(read_sample("test_ai"))["band"] in ("high", "very high")


@pytest.mark.parametrize("name", ["test_human", "test_converged", "sample_academic", "sample_abstract"])
def test_human_samples_score_low(name):
    assert D.analyse(read_sample(name))["band"] == "low"


def test_ai_scores_above_every_human_sample():
    ai = D.analyse(read_sample("test_ai"))["score"]
    for name in ("test_human", "test_converged", "sample_academic", "sample_abstract"):
        assert ai > D.analyse(read_sample(name))["score"] + 30


def test_coverage_gate_switches_off_frequency_on_technical_text():
    result = D.analyse(tech())
    assert result["frequency"]["coverage"] < 0.85
    assert result["features"]["freq_top1000_pct"]["value"] is None
    assert any("frequency profile suppressed" in r for r in result["reasons"])
    assert result["band"] == "low"


def test_out_of_list_words_count_as_rare_not_missing():
    fp = D.freq_profile("ipsec ikev2 hmac spi esp tunnel", D._rank())
    assert fp["pct_beyond5000"] >= 50


def test_spans_are_attributed_once():
    text = "This serves as a testament to the work. The model serves as a baseline."
    result = D.analyse(text)
    keys = [(s["line"], s["text"].lower()) for s in result["spans"]]
    assert len(keys) == len(set(keys))
    assert result["copula"] <= 2


def test_transition_openers_are_not_counted_as_repetitive_openers():
    text = " ".join(["However, the value rose."] * 6)
    op = D.opener_stats(text)
    assert op["pct_same_opener"] == 0.0
    assert op["pct_transition_opener"] == 100.0


def test_short_text_is_insufficient_evidence():
    result = D.analyse("Two words here. Three more words.")
    assert result["band"] == "insufficient evidence"
    assert result["score"] is None


def test_contribution_is_continuous_and_bounded():
    spec = {"median": 25, "mad": 8, "weight": 10, "direction": "high"}
    points = [D.contribution(v, spec)[0] for v in (25, 30, 40, 60, 99)]
    assert points == sorted(points)
    assert points[0] == 0.0 and points[-1] == 10.0


def test_caveat_is_inline():
    assert "not evidence of authorship" in D.analyse(read_sample("test_ai"))["caveat"]


# --------------------------------------------------- negative parallelism live
def test_negative_parallelism_is_detected_and_attributed():
    text = ("The tool is not only fast but also accurate. " * 3).strip()
    result = D.analyse(text)
    assert result["neg_parallelism"] == 3
    assert sum(1 for s in result["spans"] if s["feature"] == "negative_parallelism") == 3


def test_span_line_numbers_match_the_source_file():
    text = "# Heading\n\n" + "This is a test sentence. " * 12 + "\n\nThis serves as a baseline."
    result = D.analyse(text)
    span = [s for s in result["spans"] if s["feature"] == "copula_avoidance"][0]
    assert text.splitlines()[span["line"] - 1].strip().startswith("This serves as")


# ------------------------------------------- formatting must not move the score
def test_table_does_not_inflate_the_score():
    base = read_sample("test_converged")
    table = ("\n\n| A | B |\n|---|---|\n"
             "| it is important to note that this serves as a testament | the comprehensive approach |\n"
             "| it is important to note that this serves as a testament | the comprehensive approach |\n")
    assert D.analyse(base + table)["score"] == D.analyse(base)["score"]


def test_hard_wrap_does_not_change_the_score():
    import textwrap
    base = read_sample("test_converged")
    assert D.analyse(textwrap.fill(base, 72))["score"] == D.analyse(base)["score"]


def test_bullets_do_not_activate_paragraph_cv():
    text = "\n".join(["- The probe measured the same value under controlled conditions."] * 12)
    text += "\n\nA closing sentence summarises the result."
    assert D.analyse(text)["features"]["para_cv"]["value"] is None


def test_span_truncation_reports_the_true_total():
    result = D.analyse(read_sample("test_ai"))
    assert result["spans_total"] >= len(result["spans"])
