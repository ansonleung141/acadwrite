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
