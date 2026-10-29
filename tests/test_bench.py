"""Bench harness contracts on a synthetic corpus with known statistics."""
import json
import os
import subprocess
import sys

import pytest

from conftest import ROOT, read_sample
from acadwrite import bench as B


def build(tmp_path, n=32):
    corpus = tmp_path / "corpus"
    (corpus / "essay_fulltext").mkdir(parents=True)
    base = read_sample("sample_academic")
    for i in range(n):
        (corpus / "essay_fulltext" / ("doc%02d.txt" % i)).write_text(base, encoding="utf-8")
    (corpus / "abstract").mkdir()
    (corpus / "abstract" / "a.txt").write_text(read_sample("sample_abstract"), encoding="utf-8")
    (corpus / "manifest.json").write_text(json.dumps({"genres": {"essay_fulltext": n, "abstract": 1}}))
    return corpus


def test_percentile_matches_linear_interpolation():
    assert B.percentile([1, 2, 3, 4], 0.5) == 2.5
    assert B.percentile([10, 20], 0.25) == 12.5


def test_stats_on_identical_documents(tmp_path):
    s = B.stats(str(build(tmp_path)))
    essay = s["essay_fulltext"]
    assert essay["n"] == 32 and essay["status"] == "ok"
    asl = essay["asl"]
    assert asl["mad"] == 0 and asl["p05"] == asl["p95"] == asl["median"]
    assert asl["median_ci95"] == [asl["median"], asl["median"]]
    assert s["abstract"]["status"] == "insufficient_n"


def test_candidate_bands_are_review_only(tmp_path):
    table = B.candidate_bands(str(build(tmp_path)))
    assert "REVIEW REQUIRED" in table["review_note"]
    assert list(table["cells"]) == ["essay_fulltext"]
    for key, spec in table["cells"]["essay_fulltext"].items():
        if key != "n_docs":
            assert spec["fail_enabled"] is False and spec["provenance"] == "empirical"


def test_candidate_bands_load_through_the_gate(tmp_path):
    from acadwrite import qa
    table = B.candidate_bands(str(build(tmp_path)))
    cell = qa.resolve_cell(table, "essay_fulltext")
    for construct in B.CONSTRUCT_OF.values():
        assert cell[construct]["report_only"] is False
    bands = qa.load_bands()
    bands["cells"] = table["cells"]
    result = qa.evaluate(read_sample("sample_academic"), bands=bands)
    assert any(r["scored"] for r in result["rows"])


def test_bootstrap_of_empty_values_is_none():
    assert B.bootstrap_ci([]) == [None, None]


def test_false_alarm_uses_the_live_bands(tmp_path):
    rates = B.false_alarm(str(build(tmp_path)))
    assert rates["essay_fulltext"]["n"] == 32
    assert rates["essay_fulltext"]["fail_rate"] == 0.0
    assert rates["essay_fulltext"]["warn_rate"] == 1.0


def test_cli_bench_missing_corpus_exits_3():
    out = subprocess.run([sys.executable, "-m", "acadwrite.cli", "bench", "stats", "/nonexistent/corpus"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 3 and "Traceback" not in out.stderr
