# TASK-01 — Baseline freeze

Creates the git repo and commits v1.0 exactly as it is, with the 278-test suite (42 xfails are the documented defect backlog).

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-01 --check
python3 tasks/apply.py TASK-01
```

Expected last line of the second command: `DONE - TASK-01 committed: TASK-01: baseline freeze: git init, v1.0 code + 278-test suite (229 pass / 42 xfail / 7 skip)`
Expected suite: 229 passed, 7 skipped, 42 xfailed.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   git log --oneline | wc -l
   ```
   Expected output:
   ```
   1
   ```

2. ```bash
   git status --porcelain | wc -l
   ```
   Expected output:
   ```
   0
   ```

3. ```bash
   acadwrite qa samples/test_converged.txt >/dev/null; echo $?
   ```
   Expected output:
   ```
   2
   ```

## Files this task replaces or adds

- `.gitignore` (new)
