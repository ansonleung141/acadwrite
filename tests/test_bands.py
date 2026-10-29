"""Band-table and decision-layer contracts.

This is the layer where the gate "always fails".  The tests encode the current
contract (so silent band edits are impossible), the borderline semantics, and -
as xfail markers - the structural problems that must be fixed by recalibration:

* no text in the repo can produce a PASS,
* HD-D is amber on every text,
* every band is one hard threshold although the research note defines two tiers,
* bands carry no provenance/genre metadata,
* the readability block is one latent dimension counted six times.
"""
import ast
import math
import os

import pytest

from conftest import ROOT, SAMPLES, read_sample
from acadwrite import qa

# The contract as of 2026-10-28.  Changing a number here and in qa.py is a
# recalibration event and needs a manifest update (research/05-recalibration.md).
EXPECTED_BANDS = {
    "Flesch Reading Ease": (30, 50),
    "Flesch-Kincaid grade": (12, 16),
    "Gunning Fog": (12, 18),
    "SMOG": (12, 16),
    "Coleman-Liau": (10, 16),
    "ARI": (10, 16),
    "mean sentence length": (18, 25),
    "sentence-length SD": (8, None),
    "sentence-length CV": (0.40, 0.55),
    "% sentences >30 words": (None, 15),
    "MTLD": (70, 110),
    "HD-D": (32, 38),
    "AWL coverage %": (7, 12),
    "hedges per 1000 words": (10, 25),
    "nominalizations per 1000": (40, 90),
    "% sentences with explicit marker": (20, 35),
}


def band_table():
    """Read the bands out of qa.py's AST - no duplication of the literals."""
    path = os.path.join(ROOT, "acadwrite", "qa.py")
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or getattr(node.func, "id", "") != "add":
            continue
        if len(node.args) < 5:
            continue
        label = node.args[1].value
        lo, hi = (a.value for a in node.args[3:5])
        out[label] = (lo, hi)
    return out


def test_band_table_matches_the_frozen_contract():
    assert band_table() == EXPECTED_BANDS


@pytest.mark.xfail(strict=True, reason="rows carry no provenance (published|derived|empirical) "
                                        "and no genre applicability: the band table is annotation-free")
def test_every_band_has_provenance_and_genre(sample):
    result = qa.evaluate(sample[1])
    missing = [r["label"] for r in result["rows"] if "provenance" not in r or "genre" not in r]
    assert not missing


def test_row_schema_is_frozen(sample):
    result = qa.evaluate(sample[1])
    assert len(result["rows"]) == 16
    for row in result["rows"]:
        assert set(row) >= {"section", "label", "value", "status", "note", "fmt"}
        assert row["status"] in {"PASS", "WARN", "FAIL", "n/a"}


# ---------------------------------------------------------- _band semantics
@pytest.mark.parametrize("value,lo,hi,status", [
    (40, 30, 50, "PASS"),
    (32.99, 30, 50, "WARN"),   # inside the band but within 10% of the lower bound
    (29.99, 30, 50, "FAIL"),
    (45.0, 30, 50, "PASS"),
    (46, 30, 50, "WARN"),      # inside the band but within 10% of the upper bound
    (50.5, 30, 50, "FAIL"),
    (None, 30, 50, "n/a"),
    (8.5, 8, None, "WARN"),
    (7.99, 8, None, "FAIL"),
    (8.01, 8, None, "WARN"),
    (9.0, 8, None, "PASS"),
    (13, None, 15, "PASS"),
    (14, None, 15, "WARN"),
    (15.1, None, 15, "FAIL"),
])
def test_band_status_semantics(value, lo, hi, status):
    assert qa._band(value, lo, hi)[0] == status


def test_warn_margin_is_relative_not_absolute():
    """A 10% margin means 0.04 on the CV band but 5.0 on the FRE band."""
    assert qa._band(0.41, 0.40, 0.55)[0] == "WARN"
    assert qa._band(0.45, 0.40, 0.55)[0] == "PASS"
    assert qa._band(46, 30, 50)[0] == "WARN"


# ------------------------------------------------------------- gate outcomes
@pytest.mark.parametrize("name", SAMPLES)
@pytest.mark.xfail(strict=False, reason="no text in the repository has ever produced a PASS")
def test_gate_can_pass(name):
    assert qa.evaluate(read_sample(name))["exit_code"] == 0


@pytest.mark.xfail(strict=True, reason="HD-D is WARN on 7/7 samples: a permanently amber row")
def test_no_band_is_permanently_amber():
    per_band = {}
    for name in SAMPLES:
        for row in qa.evaluate(read_sample(name))["rows"]:
            per_band.setdefault(row["label"], []).append(row["status"])
    amber = [k for k, v in per_band.items() if v.count("WARN") >= len(v) - 1]
    assert amber == []


def test_verdict_and_exit_code_agree(sample):
    result = qa.evaluate(sample[1])
    if result["fails"] or result["det_fail"]:
        assert result["exit_code"] == 2
    elif result["warns"]:
        assert result["exit_code"] == 1
    else:
        assert result["exit_code"] == 0


def test_counts_match_rows(sample):
    result = qa.evaluate(sample[1])
    assert result["fails"] == sum(r["status"] == "FAIL" for r in result["rows"])
    assert result["warns"] == sum(r["status"] == "WARN" for r in result["rows"])


# ------------------------------------------- published reference vectors
def indices(asl, asw, poly, cpw):
    return {
        "Flesch Reading Ease": 206.835 - 1.015 * asl - 84.6 * asw,
        "Flesch-Kincaid grade": 0.39 * asl + 11.8 * asw - 15.59,
        "Gunning Fog": 0.4 * (asl + 100 * poly),
        "SMOG": 1.043 * math.sqrt(poly * 30 * asl) + 3.1291,
        "Coleman-Liau": 0.0588 * cpw * 100 - 0.296 * (100 / asl) - 15.8,
        "ARI": 4.71 * cpw + 0.5 * asl - 21.43,
    }


def passes(label, value):
    lo, hi = EXPECTED_BANDS[label]
    return (lo is None or value >= lo) and (hi is None or value <= hi)


def test_published_fulltext_mean_is_inside_the_band_set():
    """Yeung et al. 2018, 100 most-cited neuroimaging papers (ASL 20.31, ASW 1.82)."""
    vector = indices(20.31, 1.82, 0.193, 5.5)
    assert all(passes(k, v) for k, v in vector.items())


@pytest.mark.xfail(strict=True,
                   reason="the abstract genre is categorically outside the band set: the "
                          "published abstract mean (FRE 15.7, FOG 19.0) fails 5 of 6 indices")
def test_published_abstract_mean_passes_the_band_set():
    vector = indices(23.56, 1.976, 0.24, 5.9)
    assert all(passes(k, v) for k, v in vector.items())


@pytest.mark.xfail(strict=True,
                   reason="FRE>=30 and mean length>=18 are jointly infeasible above ASW 1.874; "
                          "the published corpus ASW is 1.82 and abstracts sit at 1.98")
def test_flesch_ease_band_is_reachable_at_corpus_vocabulary_density():
    asw = 1.92  # our own published-sample measurement
    asl_max = (206.835 - 84.6 * asw - 30) / 1.015
    assert asl_max >= 18


@pytest.mark.xfail(strict=True,
                   reason="one band for 100-300 word texts and for 1000+ word texts; MTLD is "
                          "length- and register-dependent (59-242 across our samples)")
def test_mtld_band_is_conditioned_on_length():
    result = qa.evaluate(read_sample("test_converged"))
    row = next(r for r in result["rows"] if r["label"] == "MTLD")
    assert "length" in row.get("conditioning", "")
