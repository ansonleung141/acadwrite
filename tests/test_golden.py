"""Golden-snapshot regression layer.

The frozen JSON in ``golden/`` records every numeric metric and every band verdict
for each sample.  Any drift fails here with the exact key and the two values, so a
change in the tokenizer, a lexicon or a band shows up as a reviewed diff instead of
a silently different verdict.

Update intentionally:  ACADWRITE_UPDATE_GOLDEN=1 pytest tests/test_golden.py
"""
import json
import os

import pytest

from conftest import GOLDEN, SAMPLES, read_sample
from acadwrite import qa

TOLERANCE = 1e-6


def _flatten(prefix, obj, out):
    for key, value in obj.items():
        name = prefix + key
        if isinstance(value, dict):
            _flatten(name + ".", value, out)
        elif isinstance(value, (int, float, bool)) or value is None:
            out[name] = value
    return out


def _current(name):
    from acadwrite import metrics as M

    text = read_sample(name)
    metrics = M.analyse(text, os.path.join(os.path.dirname(GOLDEN), "..", "data", "awl_families.txt"),
                        os.path.join(os.path.dirname(GOLDEN), "..", "data", "freq_10k.txt"))
    result = qa.evaluate(text)
    return {
        "sample": name,
        "metrics": {k: (round(v, 6) if isinstance(v, float) else v)
                    for k, v in _flatten("", metrics, {}).items()},
        "rows": {row["label"]: row["status"] for row in result["rows"]},
        "exit_code": result["exit_code"],
    }


def _load(name):
    with open(os.path.join(GOLDEN, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


@pytest.mark.parametrize("name", SAMPLES)
def test_golden_metrics_are_stable(name):
    expected, actual = _load(name), _current(name)
    if os.environ.get("ACADWRITE_UPDATE_GOLDEN"):
        with open(os.path.join(GOLDEN, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(actual, f, indent=1, sort_keys=True)
        pytest.skip("golden updated")
    diffs = []
    for key, want in expected["metrics"].items():
        got = actual["metrics"].get(key, "<missing>")
        if isinstance(want, float):
            if not isinstance(got, float) or abs(got - want) > TOLERANCE:
                diffs.append("%s: %.6f -> %s" % (key, want, got))
        elif got != want:
            diffs.append("%s: %r -> %r" % (key, want, got))
    assert not diffs, "\n".join(diffs)


@pytest.mark.parametrize("name", SAMPLES)
def test_golden_verdicts_are_stable(name):
    expected, actual = _load(name), _current(name)
    assert actual["rows"] == expected["rows"]
    assert actual["exit_code"] == expected["exit_code"]


def test_golden_covers_every_sample():
    on_disk = {f[:-5] for f in os.listdir(GOLDEN) if f.endswith(".json")}
    assert on_disk == set(SAMPLES)


def test_golden_files_are_self_describing():
    for name in SAMPLES:
        payload = _load(name)
        assert set(payload) == {"sample", "metrics", "rows", "exit_code"}
        assert payload["sample"] == name
        assert len(payload["rows"]) == 16
