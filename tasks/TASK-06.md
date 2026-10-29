# TASK-06 — Corpus harness

Adds bench.py (`acadwrite bench stats|bands|alarm CORPUS`) and makes the calibration tests use the bands.json cell layout. Nothing here changes bands; candidate edges are for Anson's review.

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-06 --check
python3 tasks/apply.py TASK-06
```

Expected last line of the second command: `DONE - TASK-06 committed: TASK-06: bench corpus harness + calibration tests`
Expected suite: 316 passed, 6 skipped.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   acadwrite bench stats /nonexistent >/dev/null 2>&1; echo $?
   ```
   Expected output:
   ```
   3
   ```

## Files this task replaces or adds

- `acadwrite/bench.py` (new)
- `acadwrite/cli.py`
- `tests/test_bench.py` (new)
- `tests/test_calibration.py`
