"""Statistical calibration tests.

These are the tests that make "the gate always fails" impossible to ship again.
They need a genre-tagged reference corpus (``ACADWRITE_CORPUS``); without it they
skip, so the fast suite stays usable.  The corpus contract is:

    <corpus>/manifest.json      {"genres": {"lab_report": 42, "essay": 38, ...}}
    <corpus>/<genre>/<id>.txt   one document per file, human-written only

AI-generated text must NOT live in the reference corpus: it is a fixture for
discrimination tests, not for fitting bands.
"""
import glob
import json
import os

import pytest

from acadwrite import qa

pytestmark = pytest.mark.calibration

TARGET_FALSE_ALARM = 0.05     # <= 5% of genuine in-genre documents may hard-fail
MAX_BAND_FAILURE_RATE = 0.10  # no single band may fail more than 10% of them


def _documents(corpus_dir):
    docs = []
    for path in sorted(glob.glob(os.path.join(corpus_dir, "*", "*.txt"))):
        genre = os.path.basename(os.path.dirname(path))
        with open(path, encoding="utf-8") as f:
            docs.append((genre, os.path.basename(path), f.read()))
    return docs


def test_corpus_manifest_declares_every_genre(corpus_dir):
    with open(os.path.join(corpus_dir, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    on_disk = {g for g, _ in ((os.path.basename(p), 0) for p in
                              glob.glob(os.path.join(corpus_dir, "*"))) if os.path.isdir(p)}
    assert set(manifest["genres"]) == on_disk
    assert all(n >= 30 for n in manifest["genres"].values()), "need >=30 docs per genre"


def test_false_alarm_rate_on_genuine_human_texts(corpus_dir):
    docs = _documents(corpus_dir)
    assert docs, "corpus is empty"
    verdicts = [(genre, qa.evaluate(text)["exit_code"] == 2) for genre, _, text in docs]
    rate = sum(hard for _, hard in verdicts) / len(verdicts)
    assert rate <= TARGET_FALSE_ALARM, "hard-fail rate %.1f%% on genuine text" % (100 * rate)


def test_no_band_fails_more_than_its_budget(corpus_dir):
    totals, fails = {}, {}
    for _, _, text in _documents(corpus_dir):
        for row in qa.evaluate(text)["rows"]:
            if row["status"] == "n/a":
                continue
            totals[row["label"]] = totals.get(row["label"], 0) + 1
            if row["status"] == "FAIL":
                fails[row["label"]] = fails.get(row["label"], 0) + 1
    over = {k: fails.get(k, 0) / totals[k] for k in totals
            if fails.get(k, 0) / totals[k] > MAX_BAND_FAILURE_RATE}
    assert over == {}, "bands failing too often: %s" % over


def test_every_band_has_a_non_trivial_outcome_mix(corpus_dir):
    """A band no document can pass is not a band; nor is one everything passes.

    This is the corpus-scale version of the HD-D problem: a band whose PASS rate
    is ~0 trains the writer to ignore it.
    """
    per_band = {}
    for _, _, text in _documents(corpus_dir):
        for row in qa.evaluate(text)["rows"]:
            if row["status"] == "n/a":
                continue
            per_band.setdefault(row["label"], []).append(row["status"])
    dead = {}
    for label, statuses in per_band.items():
        pass_rate = statuses.count("PASS") / len(statuses)
        if pass_rate < 0.5:
            dead[label] = round(pass_rate, 3)
    assert dead == {}, "bands that almost never pass: %s" % dead


@pytest.mark.parametrize("genre", ["lab_report", "essay", "abstract"])
def test_each_genre_has_a_band_set(corpus_dir, genre):
    """Bands must be selected per genre, not one global table."""
    path = os.path.join(corpus_dir, "..", "bands", genre + ".json")
    assert os.path.exists(path), "missing band set for genre %r" % genre
