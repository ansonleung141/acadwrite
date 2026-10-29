"""Band-table and decision-layer contracts (qa v2).

The band table lives in data/bands.json. These tests freeze it (a silent band
edit cannot ship), pin the two-tier semantics and the decision rule, and keep
the gate honest: genuine text must be able to pass, AI text must not.
"""
import json
import math
import os

import pytest

from conftest import ROOT, SAMPLES, read_sample
from acadwrite import qa

SCORED = ["readability_fre", "sentence_mean", "sentence_sd", "register_hedges",
          "register_nominalization", "cohesion_transitions"]

# Frozen seed contract (essay_fulltext). Editing data/bands.json without
# updating this table is a recalibration and must be done on purpose.
EXPECTED_ESSAY = {
    "readability_fre": ([18.0, 46.2], [12.2, 52.0], False),
    "sentence_mean": ([15.8, 24.8], [13.9, 40.0], True),
    "sentence_sd": ([6.0, 16.0], None, False),
    "register_hedges": ([0.0, 35.0], None, False),
    "register_nominalization": ([30.0, 180.0], None, False),
    "cohesion_transitions": ([10.0, 45.0], None, False),
}

# Observed with the TASK-02 metrics on the frozen samples (exit codes).
EXPECTED_EXIT = {
    "sample_abstract": 1, "sample_academic": 1, "sample_plain": 3,
    "test_ai": 2, "test_ai_humanized": 2, "test_human": 1, "test_converged": 0,
}


def bands():
    return qa.load_bands()


def test_bands_json_matches_the_frozen_contract():
    cell = qa.resolve_cell(bands(), "essay_fulltext")
    for construct, (warn, fail, enabled) in EXPECTED_ESSAY.items():
        spec = cell[construct]
        assert (spec["warn"], spec["fail"], spec["fail_enabled"]) == (warn, fail, enabled), construct


def test_every_cell_resolves_every_scored_construct():
    b = bands()
    for name in b["cells"]:
        cell = qa.resolve_cell(b, name)
        for construct in SCORED:
            spec = cell[construct]
            assert spec["warn"][0] <= spec["warn"][1]
            assert spec["provenance"] in ("published_seed", "derived", "empirical")


def test_seed_table_enables_fail_only_on_mean_sentence_length():
    b = bands()
    for name in b["cells"]:
        cell = qa.resolve_cell(b, name)
        enabled = [k for k in SCORED if cell[k]["fail_enabled"]]
        assert enabled in ([], ["sentence_mean"]), (name, enabled)


def test_every_band_has_provenance_and_genre(sample):
    result = qa.evaluate(sample[1])
    for row in result["rows"]:
        assert row["provenance"] and row["cell"] == "essay_fulltext"


def test_row_schema_is_frozen(sample):
    result = qa.evaluate(sample[1])
    assert len(result["rows"]) == 16
    for row in result["rows"]:
        assert set(row) >= {"section", "label", "value", "status", "note", "fmt",
                            "cell", "construct", "scored", "provenance"}
        assert row["status"] in {"PASS", "WARN", "FAIL", "INFO", "n/a"}


def test_exactly_six_rows_are_scored():
    result = qa.evaluate(read_sample("sample_academic"))
    assert [r["construct"] for r in result["rows"] if r["scored"]] == SCORED


# ---------------------------------------------------------- two-tier semantics
@pytest.mark.parametrize("value,warn,fail,enabled,status", [
    (40, [30, 50], [20, 60], True, "PASS"),
    (30, [30, 50], [20, 60], True, "PASS"),
    (50, [30, 50], [20, 60], True, "PASS"),
    (29.9, [30, 50], [20, 60], True, "WARN"),
    (20, [30, 50], [20, 60], True, "WARN"),
    (19.9, [30, 50], [20, 60], True, "FAIL"),
    (60.1, [30, 50], [20, 60], True, "FAIL"),
    (19.9, [30, 50], [20, 60], False, "WARN"),
    (99, [30, 50], None, True, "WARN"),
    (None, [30, 50], [20, 60], True, "n/a"),
])
def test_band_status_semantics(value, warn, fail, enabled, status):
    assert qa.band_status(value, warn, fail, enabled)[0] == status


# ------------------------------------------------------------- gate outcomes
@pytest.mark.parametrize("name", SAMPLES)
def test_gate_exit_codes_are_the_observed_seed_outcomes(name):
    assert qa.evaluate(read_sample(name))["exit_code"] == EXPECTED_EXIT[name]


def test_gate_can_pass():
    assert qa.evaluate(read_sample("test_converged"))["exit_code"] == 0


def test_published_prose_is_never_a_hard_fail():
    assert qa.evaluate(read_sample("sample_academic"))["exit_code"] < 2


def test_ai_text_is_a_hard_fail():
    assert qa.evaluate(read_sample("test_ai"))["exit_code"] == 2


def test_abstract_cell_accepts_the_published_abstract():
    assert qa.evaluate(read_sample("sample_abstract"), section="abstract")["exit_code"] == 0


def test_lab_cell_makes_register_rows_report_only():
    result = qa.evaluate(read_sample("sample_academic"), genre="lab")
    by_label = {r["label"]: r for r in result["rows"]}
    for label in ("hedges per 1000 words", "nominalizations per 1000",
                  "% sentences with explicit marker"):
        assert by_label[label]["scored"] is False
        assert by_label[label]["status"] in ("INFO", "n/a")


def test_no_band_is_permanently_amber():
    per_band = {}
    for name in SAMPLES:
        for row in qa.evaluate(read_sample(name))["rows"]:
            if row["scored"]:
                per_band.setdefault(row["label"], []).append(row["status"])
    amber = [k for k, v in per_band.items() if v.count("WARN") >= len(v) - 1]
    assert amber == []


def test_verdict_and_exit_code_agree(sample):
    result = qa.evaluate(sample[1])
    if result["file_words"] < bands()["min_words_verdict"]:
        assert result["exit_code"] == 3
    elif result["fails"] or result["det_fail"] or result["warns"] >= bands()["warn_rows_to_fail"]:
        assert result["exit_code"] == 2
    elif result["warns"]:
        assert result["exit_code"] == 1
    else:
        assert result["exit_code"] == 0


def test_counts_match_scored_rows(sample):
    result = qa.evaluate(sample[1])
    scored = [r for r in result["rows"] if r["scored"]]
    assert result["fails"] == sum(r["status"] == "FAIL" for r in scored)
    assert result["warns"] == sum(r["status"] == "WARN" for r in scored)


def test_informational_rows_never_change_the_verdict():
    result = qa.evaluate(read_sample("test_converged"))
    assert any(r["status"] == "INFO" for r in result["rows"])
    assert result["exit_code"] == 0


# ------------------------------------------- published reference vectors
def indices(asl, asw):
    return {"fre": 206.835 - 1.015 * asl - 84.6 * asw}


def test_published_fulltext_mean_is_inside_the_essay_bands():
    """Yeung et al. 2018, 100 most-cited neuroimaging papers (ASL 20.31, ASW 1.82)."""
    cell = qa.resolve_cell(bands(), "essay_fulltext")
    fre = indices(20.31, 1.82)["fre"]
    assert cell["readability_fre"]["warn"][0] <= fre <= cell["readability_fre"]["warn"][1]
    assert cell["sentence_mean"]["warn"][0] <= 20.31 <= cell["sentence_mean"]["warn"][1]


def test_published_abstract_mean_passes_the_abstract_bands():
    cell = qa.resolve_cell(bands(), "abstract")
    assert cell["readability_fre"]["warn"][0] <= 15.70 <= cell["readability_fre"]["warn"][1]
    assert cell["sentence_mean"]["warn"][0] <= 23.56 <= cell["sentence_mean"]["warn"][1]


def test_flesch_ease_band_is_reachable_at_corpus_vocabulary_density():
    """At our measured ASW (1.92) the FRE WARN floor must allow ASL >= 18."""
    lo = qa.resolve_cell(bands(), "essay_fulltext")["readability_fre"]["warn"][0]
    asl_max = (206.835 - 84.6 * 1.92 - lo) / 1.015
    assert asl_max >= 18


def test_length_sensitive_rows_are_na_below_the_register_floor():
    result = qa.evaluate(read_sample("test_human"))          # 181 words
    by_label = {r["label"]: r for r in result["rows"]}
    for label in ("MTLD", "HD-D", "AWL coverage %", "hedges per 1000 words",
                  "nominalizations per 1000", "% sentences with explicit marker"):
        assert by_label[label]["status"] == "n/a", label


# ----------------------------------------------------- hand-edited band tables
def test_cell_metadata_and_missing_constructs_do_not_crash_the_gate():
    table = bands()
    table["cells"]["custom"] = {
        "n_docs": 12,
        "sentence_mean": dict(table["cells"]["essay_fulltext"]["sentence_mean"]),
    }
    cell = qa.resolve_cell(table, "custom")
    assert "n_docs" not in cell and "sentence_mean" in cell
    result = qa.evaluate(read_sample("sample_academic"), section="custom", bands=table)
    missing = [r for r in result["rows"] if r["construct"] and r["construct"] != "sentence_mean"]
    assert all(r["status"] in ("INFO", "n/a") for r in missing)


def test_partial_construct_uses_defaults():
    table = bands()
    cell = table["cells"]["essay_fulltext"]
    cell["sentence_mean"] = {"warn": cell["sentence_mean"]["warn"]}
    result = qa.evaluate(read_sample("sample_academic"), bands=table)
    row = [r for r in result["rows"] if r["construct"] == "sentence_mean"][0]
    assert row["scored"] and row["provenance"] == "unreviewed"


def test_circular_inherits_is_a_clear_error():
    import pytest
    table = bands()
    table["cells"]["loop"] = {"inherits": "loop"}
    with pytest.raises(ValueError):
        qa.resolve_cell(table, "loop")


def test_circular_inherits_is_a_clean_cli_error(tmp_path):
    import json as _json
    import subprocess, sys as _sys
    from conftest import ROOT
    path = tmp_path / "bands.json"
    table = bands()
    table["cells"]["loop"] = {"inherits": "loop"}
    path.write_text(_json.dumps(table), encoding="utf-8")
    doc = tmp_path / "doc.txt"
    doc.write_text("A sentence.", encoding="utf-8")
    out = subprocess.run([_sys.executable, "-m", "acadwrite.cli", "qa",
                          str(doc), "--section", "loop"],
                         cwd=ROOT, capture_output=True, text=True,
                         env={**os.environ, "ACADWRITE_BANDS": str(path)})
    assert out.returncode == 2 and "Traceback" not in out.stderr


# ------------------------------------------------------------ calibration data
def test_calibration_reference_is_wellformed():
    path = os.path.join(ROOT, "data", "calibration-reference.json")
    data = json.load(open(path, encoding="utf-8"))
    assert data["cells"] and data["note"]
    for cell in data["cells"].values():
        assert "n_docs" in cell and "constructs" in cell
        assert set(cell["constructs"]) <= {"fre", "asl", "sentence_sd",
                                           "hedges_per_1000", "nomz_per_1000",
                                           "transitions_pct"}


def test_sentence_mean_fail_edge_is_gross_deviation_only():
    b = bands()
    for name in b["cells"]:
        spec = qa.resolve_cell(b, name)["sentence_mean"]
        if spec.get("fail_enabled"):
            assert spec["fail"][1] >= 40.0, name
