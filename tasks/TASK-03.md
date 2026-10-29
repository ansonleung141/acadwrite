# TASK-03 — Quality gate v2

Replaces qa.py and data/bands.json: 6 scored rows (FRE, mean sentence length, sentence SD, hedges, nominalizations, transition-marked sentences) against genre × section cells; 10 informational rows; WARN/FAIL two-tier bands; verdict FAIL on any FAIL row, high detector band, or 4+ WARN rows. Adds --genre and --section.

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-03 --check
python3 tasks/apply.py TASK-03
```

Expected last line of the second command: `DONE - TASK-03 committed: TASK-03: Quality gate v2: bands.json cells, 6 scored rows, two-tier bands, verdict rule`
Expected suite: 275 passed, 7 skipped.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   for f in sample_abstract sample_academic sample_plain test_ai test_ai_humanized test_human test_converged; do acadwrite qa samples/$f.txt >/dev/null; echo "$f=$?"; done | paste -sd' '
   ```
   Expected output:
   ```
   sample_abstract=1 sample_academic=1 sample_plain=3 test_ai=2 test_ai_humanized=2 test_human=1 test_converged=0
   ```

2. ```bash
   acadwrite qa --section abstract samples/sample_abstract.txt >/dev/null; echo $?
   ```
   Expected output:
   ```
   0
   ```

## Files this task replaces or adds

- `acadwrite/cli.py`
- `acadwrite/qa.py`
- `data/bands.json`
- `tests/golden/sample_abstract.json`
- `tests/golden/sample_academic.json`
- `tests/golden/sample_plain.json`
- `tests/golden/test_ai.json`
- `tests/golden/test_ai_humanized.json`
- `tests/golden/test_converged.json`
- `tests/golden/test_human.json`
- `tests/test_bands.py`
- `tests/test_cli.py`
