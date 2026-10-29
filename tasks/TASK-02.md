# TASK-02 — Measurement fixes

New sentence splitter with a prose view (tables, captions, equation lines, labels, headings excluded; bullets kept), span-based hedge counting, one nominalization definition, published two-pass MTLD with a fixed end-of-text factor, AWL family matching, and clean errors for missing / non-UTF-8 files. The MTLD test oracle now averages forward and backward passes (the published algorithm).

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-02 --check
python3 tasks/apply.py TASK-02
```

Expected last line of the second command: `DONE - TASK-02 committed: TASK-02: Measurement fixes: splitter, hedges, nominalization, MTLD, AWL family, clean CLI errors`
Expected suite: 251 passed, 7 skipped, 20 xfailed.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   python3 -c "from acadwrite import metrics as M; print(len(M.sentences(open('samples/sample_academic.txt').read())))"
   ```
   Expected output:
   ```
   43
   ```

2. ```bash
   python3 -c "from acadwrite import metrics as M; print(M.hedge_stats('This may be true.')['hedges'], M.nominalization_stats('The general material was critical.')['nominalizations'])"
   ```
   Expected output:
   ```
   1 0
   ```

3. ```bash
   acadwrite qa /nonexistent.txt >/dev/null 2>&1; echo $?
   ```
   Expected output:
   ```
   2
   ```

## Files this task replaces or adds

- `acadwrite/cli.py`
- `acadwrite/metrics.py`
- `tests/golden/sample_abstract.json`
- `tests/golden/sample_academic.json`
- `tests/golden/sample_plain.json`
- `tests/golden/test_ai.json`
- `tests/golden/test_ai_humanized.json`
- `tests/golden/test_converged.json`
- `tests/golden/test_human.json`
- `tests/test_cli.py`
- `tests/test_diversity.py`
- `tests/test_register.py`
- `tests/test_sentences.py`
