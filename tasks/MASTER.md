# acadwrite v2 — build plan (MASTER)

This plan updates acadwrite (Anson's academic-writing system) from v1.0 to
v2.0. **Every step has already been built and tested.** The finished files
are in `tasks/payload/`; `tasks/apply.py` copies them in, checks every
file's sha256, runs the full test suite against counts that were observed on
this exact payload, and commits. The executor makes no decisions.

Repo: `/home/anson141/.hermes/academic-writing`
Skill (updated by TASK-07 only): `~/.hermes/skills/productivity/academic-writing`

## What v2 is

| v1.0 problem | v2 fix | Task |
|---|---|---|
| No version control, no baseline | git repo + frozen 278-test baseline | 01 |
| Sentence splitter broke on `p.`, quotes, `Approx.`, headings, bullets, tables | new splitter + prose view; 10 segmentation defects fixed | 02 |
| Hedges counted twice / missed bare verbs; -al adjectives counted as nominalizations; MTLD wrong at end of text; AWL family match broken; tracebacks on bad files | each fixed against an oracle test | 02 |
| QA gate could never pass (16 genre-blind, correlated, infeasible bands) | 6 scored constructs, genre × section cells in data/bands.json, two-tier WARN/FAIL, verdict by rule; first PASS | 03 |
| Detector: uncapped step points, double counting, technical text flagged as "smooth" | continuous scores vs baselines, one feature per span, coverage gate, "insufficient evidence" | 04 |
| Revisions could silently change numbers or pad text | `acadwrite guard BEFORE AFTER` | 04 |
| Citations only checked by prompting the model | `acadwrite citecheck`: claim ledger, Crossref DOI check, copied-text check | 05 |
| Plain text only | `.docx` read/write for every command | 05 |
| Bands could never be recalibrated | `acadwrite bench` + working calibration tests | 06 |
| Skill described v1 | skill v2 (short pin, compliance check T19, coherence pass T20, guard after every revision, voice-fidelity style pass, AI-use statement) | 07 |

## How to run a task (the only procedure)

```bash
cd /home/anson141/.hermes/academic-writing
python3 tasks/apply.py TASK-NN --check    # 1. preconditions only
python3 tasks/apply.py TASK-NN            # 2. copy, verify, commit
```

- If the last line starts with `DONE`, the task is finished. Go to the next task.
- If it prints `BLOCKED`, stop. Copy the BLOCKED block verbatim into your
  report. Do not edit files, do not retry with changes, do not run later
  tasks. apply.py has already restored the repo.

Order is strict: TASK-01 → 02 → 03 → 04 → 05 → 06 → 07. apply.py refuses a
task whose previous task is not the last commit.

## Expected results (observed in the rehearsal)

| Task | Suite after the task | Commit subject starts with |
|---|---|---|
| TASK-01 | 229 passed, 7 skipped, 42 xfailed | `TASK-01:` |
| TASK-02 | 251 passed, 7 skipped, 20 xfailed | `TASK-02:` |
| TASK-03 | 275 passed, 7 skipped | `TASK-03:` |
| TASK-04 | 295 passed, 7 skipped | `TASK-04:` |
| TASK-05 | 311 passed, 8 skipped | `TASK-05:` |
| TASK-06 | 316 passed, 6 skipped | `TASK-06:` |
| TASK-07 | 319 passed, 6 skipped + tag v2.0.0 | `TASK-07:` |

## Hard rules for the executor

1. Run only the two commands above. Never edit, create or delete files in
   the repo or the skill directory by hand.
2. Never edit anything under `tasks/` (payload, manifest, apply.py, these
   files). A changed payload breaks the sha256 check on purpose.
3. Never weaken, skip or delete a test. Never run `git commit`, `git reset`,
   `git push` or `git tag` yourself; apply.py does the only commits.
4. One BLOCKED = stop the whole run and report it.
5. After each task, read its TASK-NN.md acceptance checks and run them; if
   any output differs from what the file says, report it as BLOCKED with the
   command, expected and actual output.

## User-only actions (never attempted by an agent)

- Filling `calibration/voice-batch-01.md` (Anson writes those rewrites).
- Collecting the human reference corpus and approving any band change
  (`acadwrite bench bands` output → Anson reviews → edits data/bands.json).
- `git push`, publishing, deleting backups.

## Supervisor procedure (for the planning model that watches the workers)

1. Dispatch ONE worker per task, in order, with the launch prompt below.
2. When it returns, verify yourself — do not trust the worker's summary:
   `git log -1 --format=%s` starts with `TASK-NN:` and
   `~/.hermes/bin/uvx pytest tests/ -q` matches the table above.
3. On BLOCKED: do not dispatch the next task. Read the BLOCKED block, check
   whether it has an outside cause (repo or tasks/ edited by hand, a task
   run twice or out of order) and report to Anson with your diagnosis.
   Never "fix" a payload file or rerun with changes. Only TASK-05
   acceptance check 3 uses the network (Crossref); if that one check fails
   with no network, report it as "network" rather than BLOCKED.
4. After TASK-07, run the five post-build checks in TASK-07.md and report.

## Launch prompt (copy-paste, change NN)

> Read /home/anson141/.hermes/academic-writing/tasks/MASTER.md, then
> /home/anson141/.hermes/academic-writing/tasks/TASK-NN.md. Run exactly the
> commands in TASK-NN.md, in order, from the repo directory. Do not edit any
> file. If any command prints BLOCKED or any acceptance check differs from
> the expected output, stop and reply with the BLOCKED block or the
> command/expected/actual. Otherwise reply with the DONE line and the
> output of every acceptance check.
