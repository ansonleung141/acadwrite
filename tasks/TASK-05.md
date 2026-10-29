# TASK-05 — citecheck + .docx

Adds citecheck.py (claim ledger, Crossref DOI check with cache and rate limit, verbatim-copy check) and docx.py; every command reads .docx.

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-05 --check
python3 tasks/apply.py TASK-05
```

Expected last line of the second command: `DONE - TASK-05 committed: TASK-05: citecheck (claim ledger, Crossref, copied text) + .docx transport`
Expected suite: 311 passed, 8 skipped.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   acadwrite citecheck tests/data/fixture_project --offline >/dev/null; echo $?
   ```
   Expected output:
   ```
   2
   ```

2. ```bash
   python3 -c "from acadwrite import docx; docx.write_text('/tmp/aw_t5.docx','One. Two.',title='T'); print(docx.read_text('/tmp/aw_t5.docx'))"
   ```
   Expected output:
   ```
   T
   
   One. Two.
   ```

3. ```bash
   ACADWRITE_NETTESTS=1 ~/.hermes/bin/uvx pytest tests/test_citecheck.py -q --no-header -p no:cacheprovider 2>&1 | grep -o '[0-9]* passed'
   ```
   Expected output:
   ```
   11 passed
   ```

## Files this task replaces or adds

- `.gitignore`
- `acadwrite/citecheck.py` (new)
- `acadwrite/cli.py`
- `acadwrite/docx.py` (new)
- `pytest.ini`
- `tests/data/fixture_project/01-research-notes.md` (new)
- `tests/data/fixture_project/claims.json` (new)
- `tests/data/fixture_project/draft/01-introduction.md` (new)
- `tests/test_citecheck.py` (new)
- `tests/test_docx.py` (new)
