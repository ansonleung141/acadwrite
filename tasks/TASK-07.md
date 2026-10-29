# TASK-07 — Skill v2 + release

Updates the scaffold (claims.json), README, version 2.0.0, and installs skill v2 (SKILL.md, prompts.md with PIN v2 + T19 + T20, ai-use-statement.md) after backing up the v1 skill to academic-writing.v1-backup. Tags v2.0.0.

## Run

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-07 --check
python3 tasks/apply.py TASK-07
```

Expected last line of the second command: `DONE - TASK-07 committed: TASK-07: Skill v2 files, scaffold claims.json, version 2.0.0, README`
Expected suite: 319 passed, 6 skipped.

## Acceptance checks (run each from the repo directory; output must match exactly)

1. ```bash
   acadwrite --version
   ```
   Expected output:
   ```
   acadwrite 2.0.0
   ```

2. ```bash
   git describe --tags
   ```
   Expected output:
   ```
   v2.0.0
   ```

3. ```bash
   grep -c '^version: 2.0.0' ~/.hermes/skills/productivity/academic-writing/SKILL.md
   ```
   Expected output:
   ```
   1
   ```

4. ```bash
   test -d ~/.hermes/skills/productivity/academic-writing.v1-backup && echo backup-ok
   ```
   Expected output:
   ```
   backup-ok
   ```

5. ```bash
   rm -rf /tmp/aw_t7 && acadwrite new Probe --type lab --dir /tmp/aw_t7 >/dev/null && acadwrite citecheck /tmp/aw_t7 --offline >/dev/null; echo $?
   ```
   Expected output:
   ```
   0
   ```

6. ```bash
   acadwrite detect samples/test_ai.txt | sed -n 2p
   ```
   Expected output:
   ```
     Stylistic AI-likeness: 54.9 / 100  ->  band: HIGH
   ```

## Files this task replaces or adds

- `README.md`
- `acadwrite/__init__.py`
- `acadwrite/cli.py`
- `acadwrite/qa.py`
- `acadwrite/scaffold.py`
- `skill/SKILL.md` (new)
- `skill/references/ai-use-statement.md` (new)
- `skill/references/prompts.md` (new)
- `tests/test_cli.py`
