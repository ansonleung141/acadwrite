# TASK-04 — Detector v2 + revision guard

Rewrites detect.py (continuous contributions from data/detector-baselines.json, one feature per span, coverage gate for technical text, insufficient-evidence state, inline caveat) and adds guard.py with `acadwrite guard BEFORE AFTER`.

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-04 --check
python3 tasks/apply.py TASK-04
```

Expected last line of the second command: `DONE - TASK-04 committed: TASK-04: Detector v2 + revision guard`
Expected suite: 295 passed, 7 skipped.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   acadwrite detect samples/test_ai.txt | sed -n 2p
   ```
   Expected output:
   ```
     Composite score: 54.9 / 100  ->  band: HIGH
   ```

2. ```bash
   acadwrite detect samples/fixture_tech.txt | sed -n 2p
   ```
   Expected output:
   ```
     Composite score: 13.5 / 100  ->  band: LOW
   ```

3. ```bash
   acadwrite guard samples/fixture_tech.txt samples/fixture_tech.txt; echo $?
   ```
   Expected output:
   ```
   == Revision guard ==
     CLEAN: protected spans intact, no padding/diversity/flattening drift.
   0
   ```

## Files this task replaces or adds

- `acadwrite/cli.py`
- `acadwrite/detect.py`
- `acadwrite/guard.py` (new)
- `samples/fixture_tech.txt` (new)
- `tests/test_detector.py` (new)
- `tests/test_guard.py` (new)
