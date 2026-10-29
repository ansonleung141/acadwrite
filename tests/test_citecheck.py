"""Citecheck contracts on a fixture project with seeded errors."""
import json
import os
import subprocess
import sys

import pytest

from conftest import ROOT
from acadwrite import citecheck as CC

PROJECT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "fixture_project")


def offline():
    return CC.check_project(PROJECT, online=False)


def found(findings, check, ident):
    return any(f["check"] == check and f["id"] == ident for f in findings)


def test_uncited_claim():
    assert found(offline(), "uncited_claim", "C3")


def test_unknown_source():
    assert found(offline(), "unknown_source", "C4")


def test_quote_not_in_notes():
    assert found(offline(), "quote_not_in_notes", "C5")


def test_good_claims_are_clean():
    bad = {f["id"] for f in offline() if f["level"] == "fail"}
    assert "C1" not in bad and "C2" not in bad


def test_missing_quote_is_a_warning():
    assert any(f["check"] == "missing_quote" and f["level"] == "warn" for f in offline())


def test_unused_sources_are_warnings():
    f = offline()
    assert found(f, "unused_source", "S3") and found(f, "unused_source", "S4")


def test_verbatim_run_from_notes_is_flagged():
    assert found(offline(), "verbatim_run", "01-introduction.md")


def test_verbatim_runs_ignores_short_overlap():
    assert CC.verbatim_runs("the cat sat on a mat", "the cat sat on a mat today") == []


def test_cli_offline_exit_code_is_2():
    out = subprocess.run([sys.executable, "-m", "acadwrite.cli", "citecheck", PROJECT, "--offline"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 2


def test_cli_without_ledger_is_3(tmp_path):
    out = subprocess.run([sys.executable, "-m", "acadwrite.cli", "citecheck", str(tmp_path), "--offline"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 3


@pytest.mark.net
@pytest.mark.skipif(os.environ.get("ACADWRITE_NETTESTS") != "1", reason="set ACADWRITE_NETTESTS=1 to call Crossref")
def test_crossref_real_fake_and_mismatched_dois():
    f = CC.check_project(PROJECT, online=True)
    assert not found(f, "doi_unresolved", "S1") and not found(f, "doi_mismatch", "S1")
    assert not found(f, "doi_unresolved", "S2") and not found(f, "doi_mismatch", "S2")
    assert found(f, "doi_unresolved", "S3")
    assert found(f, "doi_mismatch", "S4")


# --------------------------------------------------- quote and ledger robustness
def _ledger(quote, doi=""):
    return {"sources": [{"id": "S1", "citation": "Smith 2020", "doi": doi}],
            "claims": [{"id": "C1", "text": "x", "source_ids": ["S1"], "quote": quote}]}


def test_smart_apostrophes_match_ascii_quotes():
    f = CC.check(_ledger("students\u2019 results improved"), "## S1\nstudents' results improved")
    assert not found(f, "quote_not_in_notes", "C1")


def test_short_quote_is_warned_not_failed():
    f = CC.check(_ledger("the"), "## S1\nthe results")
    assert any(x["check"] == "quote_too_short" and x["level"] == "warn" for x in f)


def test_doi_url_prefix_and_trailing_period_are_cleaned():
    assert CC.clean_doi("https://doi.org/10.1038/171737a0.") == "10.1038/171737a0"
    assert CC.clean_doi("doi:10.1038/171737a0") == "10.1038/171737a0"


def test_malformed_ledger_is_a_project_error(tmp_path):
    (tmp_path / "claims.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(CC.ProjectError):
        CC.check_project(str(tmp_path), online=False)
    out = subprocess.run([sys.executable, "-m", "acadwrite.cli", "citecheck",
                          str(tmp_path), "--offline"], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 3 and "Traceback" not in out.stderr


def test_citecheck_json_error_is_machine_readable(tmp_path):
    (tmp_path / "claims.json").write_text("{not json", encoding="utf-8")
    out = subprocess.run([sys.executable, "-m", "acadwrite.cli", "citecheck",
                          str(tmp_path), "--offline", "--json"],
                         cwd=ROOT, capture_output=True, text=True)
    payload = json.loads(out.stdout)
    assert payload["findings"] is None and payload["exit_code"] == 3 and payload["error"]


def test_doi_with_html_angle_and_embedded_prefix():
    assert CC.clean_doi("10.1000/abc&amp;def") == "10.1000/abc&def"
    assert CC.clean_doi("<10.1000/abc>") == "10.1000/abc"
    assert CC.clean_doi("(see doi:10.1000/abc)") == "10.1000/abc"
