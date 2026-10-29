"""CLI contract: exit codes, JSON schema, error paths, determinism.

Everything here runs the real entry point in a subprocess, so it also catches
import-time breakage and sys.path mistakes that unit tests cannot see.
"""
import json
import os
import subprocess
import sys

import pytest

from conftest import ROOT, SAMPLES, read_sample

CLI = [sys.executable, "-m", "acadwrite.cli"]
JSON_KEYS = {"file_words", "rows", "fails", "warns", "detect", "det_fail", "brief",
             "verdict", "exit_code"}


def run(*args, cwd=ROOT):
    return subprocess.run(CLI + list(args), cwd=cwd, capture_output=True, text=True)


def test_version_exits_zero():
    out = run("--version")
    assert out.returncode == 0
    assert "acadwrite" in out.stdout


@pytest.mark.parametrize("name", SAMPLES)
def test_qa_json_is_valid_and_matches_library(name):
    out = run("qa", os.path.join(ROOT, "samples", name + ".txt"), "--json")
    payload = json.loads(out.stdout)
    assert set(payload) == JSON_KEYS
    from acadwrite import qa

    assert payload["exit_code"] == qa.evaluate(read_sample(name))["exit_code"]
    assert out.returncode == payload["exit_code"]


@pytest.mark.parametrize("name", SAMPLES)
def test_qa_render_lists_every_row(name):
    out = run("qa", os.path.join(ROOT, "samples", name + ".txt"))
    assert out.returncode in (0, 1, 2, 3)
    for label in ("Flesch Reading Ease", "MTLD", "HD-D", "AWL coverage %",
                  "nominalizations per 1000", "% sentences with explicit marker"):
        assert label in out.stdout


def test_qa_is_deterministic():
    args = ("qa", os.path.join(ROOT, "samples", "test_converged.txt"), "--json")
    assert run(*args).stdout == run(*args).stdout


def test_metrics_json_contains_no_nan_or_infinity():
    text = os.path.join(ROOT, "samples", "sample_plain.txt")
    out = run("metrics", text, "--json")

    def reject(value):
        raise AssertionError("non-JSON constant in metrics output: %s" % value)

    json.loads(out.stdout, parse_constant=reject)


def test_missing_file_is_a_clean_error():
    out = run("qa", "/nonexistent/file.txt", "--json")
    assert out.returncode == 2
    assert "Traceback" not in out.stderr
    assert "not found" in out.stderr.lower()


def test_non_utf8_file_is_a_clean_error(tmp_path):
    path = tmp_path / "latin1.txt"
    path.write_bytes(b"caf\xe9 measurements were taken.")
    out = run("qa", str(path), "--json")
    assert out.returncode == 2
    assert "Traceback" not in out.stderr


def test_empty_file_is_reported_as_insufficient_not_failed(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("")
    out = run("qa", str(path), "--json")
    payload = json.loads(out.stdout)
    assert payload["fails"] == 0
    assert "insufficient" in payload["verdict"].lower()


def test_short_file_does_not_issue_register_fails(tmp_path):
    """Below the length floor, per-1000-word metrics are noise and must be n/a."""
    path = tmp_path / "short.txt"
    path.write_text("The sample was heated. Yield was high.")
    payload = json.loads(run("qa", str(path), "--json").stdout)
    register = [r for r in payload["rows"] if r["section"] in
                ("Academic register", "Lexical diversity", "Cohesion")]
    assert all(r["status"] in ("n/a", "PASS", "WARN") for r in register)


def test_version_is_2():
    assert "2.1.0" in run("--version").stdout


def test_new_scaffolds_a_citecheckable_project(tmp_path):
    out = run("new", "Probe", "--type", "lab", "--dir", str(tmp_path / "p"))
    assert out.returncode == 0
    check = run("citecheck", str(tmp_path / "p"), "--offline")
    assert check.returncode in (0, 1)


def test_qa_genre_and_section_flags():
    path = os.path.join(ROOT, "samples", "sample_abstract.txt")
    assert run("qa", path, "--section", "abstract").returncode == 0
    assert run("qa", path, "--genre", "lab").returncode in (0, 1)


def test_title_without_letters_uses_a_safe_directory(tmp_path, monkeypatch):
    from acadwrite import scaffold
    monkeypatch.chdir(tmp_path)
    base, files = scaffold.create("!!!")
    assert os.path.basename(base) == "project"
    assert os.path.isfile(os.path.join(base, "00-brief.md"))
    assert "claims.json" in files
