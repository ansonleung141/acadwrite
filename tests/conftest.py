"""Shared fixtures for the acadwrite test suite.

Design notes
------------
* No third-party runtime deps: the tests import the package exactly the way the
  CLI does (ROOT on sys.path), so a passing suite proves the shipped code path.
* `golden/` holds frozen metric snapshots.  A change there must be a deliberate
  recalibration, and the diff is the review artefact.
* `calibration`-marked tests need a genre-tagged reference corpus; they skip
  loudly when `ACADWRITE_CORPUS` is unset so CI stays green without it.
"""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from acadwrite import qa  # noqa: E402

SAMPLES = [
    "sample_abstract",
    "sample_academic",
    "sample_plain",
    "test_ai",
    "test_ai_humanized",
    "test_human",
    "test_converged",
]
GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def read_sample(name):
    with open(os.path.join(ROOT, "samples", name + ".txt"), encoding="utf-8") as f:
        return f.read()


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def sample_text():
    return read_sample


@pytest.fixture(params=SAMPLES)
def sample(request):
    """(name, text) for every corpus sample - the standard parametrisation."""
    return request.param, read_sample(request.param)


@pytest.fixture(scope="session")
def golden():
    def load(name):
        with open(os.path.join(GOLDEN, name + ".json"), encoding="utf-8") as f:
            return json.load(f)

    return load


@pytest.fixture(scope="session")
def gate():
    """Run the full gate once per text and cache it."""
    cache = {}

    def run(text):
        if text not in cache:
            cache[text] = qa.evaluate(text)
        return cache[text]

    return run


@pytest.fixture(scope="session")
def corpus_dir():
    path = os.environ.get("ACADWRITE_CORPUS")
    if not path or not os.path.isdir(path):
        pytest.skip("ACADWRITE_CORPUS not set: calibration tests need a genre-tagged corpus")
    return path
