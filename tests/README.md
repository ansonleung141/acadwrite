# acadwrite test suite

Run:

    uv run --with pytest pytest              # fast suite
    pytest -m calibration tests              # needs ACADWRITE_CORPUS
    pytest -q tests/test_bands.py -k band    # one area

Layout

- `conftest.py` - paths, sample fixtures, corpus skip. Tests import the package the
  same way the CLI does, so a green suite proves the shipped code path.
- `test_metrics_units.py` - identities, invariance, syllable-accuracy budget.
- `test_sentences.py` - segmentation table (lab-report constructs).
- `test_diversity.py` - HD-D and MTLD against independent oracles.
- `test_register.py` - lexicon behaviour for AWL, hedges, nominalizations, transitions.
- `test_bands.py` - the band contract and the decision layer.
- `test_cli.py` - subprocess contract: exit codes, JSON, error paths.
- `test_calibration.py` - statistical targets; skipped without a corpus.
- `data/cmudict_counts.tsv` - frozen syllable reference (771 corpus types).
- `golden/*.json` - frozen metric snapshots per sample.

Policy

`xfail_strict = true`. Every known defect is an xfail with a reason, so the backlog is
visible in the report and cannot silently rot. Fixing a defect turns its test into a
failure until the marker is removed - that is deliberate.

`test_gate_can_pass` is marked `xfail(strict=False)` on purpose: when recalibration makes
the gate pass a real text, the report shows XPASS instead of a failure. XPASS on those
seven tests is the acceptance signal for the rework in `research/05-norms-and-recalibration.md`.
