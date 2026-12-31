"""Corpus harness: measure a human reference corpus and propose band edges.

Corpus layout (same as tests/test_calibration.py):
    CORPUS/manifest.json         {"genres": {"essay_fulltext": 31, ...}}
    CORPUS/<cell>/<id>.txt|.docx one human-written document per file
<cell> is a bands.json cell name (essay_fulltext, lab_fulltext, abstract, ...).

  acadwrite bench stats CORPUS        per-cell median / MAD / percentiles
  acadwrite bench bands CORPUS OUT    write a candidate band table (review only)
  acadwrite bench alarm CORPUS        false-alarm rate of the CURRENT bands.json

Nothing here edits data/bands.json. Moving candidate edges into the live table
is a human review decision.
"""
import glob
import json
import math
import os
import random

from . import docx, qa
from .metrics import analyse

KEYS = ["fre", "asl", "sentence_sd", "hedges_per_1000", "nomz_per_1000", "transitions_pct"]
CONSTRUCT_OF = {"fre": "readability_fre", "asl": "sentence_mean", "sentence_sd": "sentence_sd",
                "hedges_per_1000": "register_hedges", "nomz_per_1000": "register_nominalization",
                "transitions_pct": "cohesion_transitions"}
LABEL_OF = {"fre": ("Flesch Reading Ease", "fre"),
            "asl": ("mean sentence length", "asl"),
            "sentence_sd": ("sentence-length SD", "sentence_sd"),
            "hedges_per_1000": ("hedges per 1000 words", "hedges_per_1000"),
            "nomz_per_1000": ("nominalizations per 1000", "nomz_per_1000"),
            "transitions_pct": ("% sentences with explicit marker", "transitions_pct")}
MIN_DOCS = 30


def documents(corpus):
    docs = []
    for path in sorted(glob.glob(os.path.join(corpus, "*", "*"))):
        if not path.endswith((".txt", ".docx")):
            continue
        cell = os.path.basename(os.path.dirname(path))
        if docx.is_docx(path):
            text = docx.read_text(path)
        else:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        docs.append((cell, os.path.basename(path), text))
    return docs


def percentile(sorted_values, q):
    """Linear interpolation between closest ranks (numpy's default)."""
    if not sorted_values:
        return None
    idx = q * (len(sorted_values) - 1)
    lo, hi = math.floor(idx), math.ceil(idx)
    frac = idx - lo
    return sorted_values[lo] * (1 - frac) + sorted_values[hi] * frac


def median(values):
    return percentile(sorted(values), 0.5)


def bootstrap_ci(values, reps=1000, seed=42):
    if not values:
        return [None, None]
    rng = random.Random(seed)
    meds = sorted(median([rng.choice(values) for _ in values]) for _ in range(reps))
    return [percentile(meds, 0.025), percentile(meds, 0.975)]


def measure(text):
    m = analyse(text)
    return qa._values(m), m["readability"]["words"]


def stats(corpus):
    cells = {}
    for cell, _, text in documents(corpus):
        values, words = measure(text)
        if words < 300:
            continue
        for key in KEYS:
            if values[key] is not None:
                cells.setdefault(cell, {}).setdefault(key, []).append(values[key])
    out = {}
    for cell, per_key in cells.items():
        n = max(len(v) for v in per_key.values())
        row = {"n": n, "status": "ok" if n >= MIN_DOCS else "insufficient_n"}
        for key, values in per_key.items():
            s = sorted(values)
            med = percentile(s, 0.5)
            row[key] = {"median": med, "mad": median([abs(v - med) for v in s]),
                        "p01": percentile(s, 0.01), "p05": percentile(s, 0.05),
                        "p95": percentile(s, 0.95), "p99": percentile(s, 0.99),
                        "median_ci95": bootstrap_ci(s)}
        out[cell] = row
    return out


def candidate_bands(corpus):
    """Empirical edges (WARN = p05-p95, FAIL = p01-p99), all FAIL edges disabled.

    The output is shaped like data/bands.json cells so it can be reviewed and
    copied cell-by-cell; it is still review-only and never edits the live table.
    """
    table = {"review_note": ("REVIEW REQUIRED: candidate edges from the local corpus. "
                             "Nothing here affects the gate until the author copies edges into "
                             "data/bands.json by hand."),
             "cells": {}}
    for cell, row in stats(corpus).items():
        if row["status"] != "ok":
            continue
        table["cells"][cell] = {"n_docs": row["n"]}
        for key in KEYS:
            if key in row:
                r = row[key]
                label, value_key = LABEL_OF[key]
                table["cells"][cell][CONSTRUCT_OF[key]] = {
                    "label": label, "value_key": value_key,
                    "warn": [round(r["p05"], 2), round(r["p95"], 2)],
                    "fail": [round(r["p01"], 2), round(r["p99"], 2)],
                    "fail_enabled": False, "report_only": False,
                    "provenance": "empirical",
                    "source": "local corpus n=%d: WARN p05-p95, FAIL p01-p99" % row["n"]}
    return table


def false_alarm(corpus):
    """Share of genuine documents the live gate would hard-fail / warn, per cell."""
    bands = qa.load_bands()
    out = {}
    for cell, _, text in documents(corpus):
        if cell not in bands["cells"]:
            continue
        genre, section = (cell[:-9], None) if cell.endswith("_fulltext") else ("essay", cell)
        code = qa.evaluate(text, genre=genre, section=section, bands=bands)["exit_code"]
        row = out.setdefault(cell, {"n": 0, "fail": 0, "warn": 0, "insufficient": 0})
        row["n"] += 1
        row["fail"] += code == 2
        row["warn"] += code == 1
        row["insufficient"] += code == 3
    for row in out.values():
        row["fail_rate"] = row["fail"] / row["n"]
        row["warn_rate"] = row["warn"] / row["n"]
    return out
