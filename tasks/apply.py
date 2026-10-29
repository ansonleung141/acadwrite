#!/usr/bin/env python3
"""Apply one v2 task to the acadwrite repo, verify it, commit it.

    python3 tasks/apply.py TASK-NN            # check, copy, test, commit
    python3 tasks/apply.py TASK-NN --check    # preconditions only, change nothing

Every file a task touches is shipped whole under tasks/payload/TASK-NN/, with
the sha256 it must have BEFORE (null = new file) and AFTER, in
tasks/manifest.json. The expected test counts were observed by running this
exact payload. Any mismatch stops the run, restores the repo, and prints
BLOCKED with the reason. Stdlib only. Exit 0 = done, 1 = blocked.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SKILL_DIR = os.path.expanduser("~/.hermes/skills/productivity/academic-writing")
SKILL_BACKUP = os.path.expanduser("~/.hermes/skills-backups/academic-writing-v1")
UVX = os.path.expanduser("~/.hermes/bin/uvx")
ORDER = ["TASK-01", "TASK-02", "TASK-03", "TASK-04", "TASK-05", "TASK-06", "TASK-07"]


def sha(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(cmd, env=None):
    try:
        return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                              env=dict(os.environ, **(env or {})), timeout=900)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", "timed out after 900s")


def blocked(task, step, expected, actual, restore=True):
    restored = False
    if restore and os.path.isdir(os.path.join(REPO, ".git")):
        if run(["git", "rev-parse", "--verify", "-q", "HEAD"]).returncode == 0:
            run(["git", "checkout", "--", "."])
            run(["git", "clean", "-fdq", "--", "acadwrite", "tests", "samples", "data", "skill"])
            restored = True
        else:
            # TASK-01 failed before its first commit: there is no baseline to
            # restore, so undo what it created instead of running git clean
            # against an empty index (which would delete the whole tree).
            shutil.rmtree(os.path.join(REPO, ".git"), ignore_errors=True)
            for rel in (".gitignore",):
                path = os.path.join(REPO, rel)
                if os.path.exists(path):
                    os.remove(path)
            restored = True
    print("BLOCKED - %s %s" % (task, step))
    print("Expected: %s" % expected)
    print("Actual:   %s" % actual)
    if restore and restored:
        print("The repo was restored to the state before this task. Stop and report this block.")
    elif restore:
        print("Nothing could be restored automatically. Stop and report this block.")
    else:
        print("Nothing was changed. Stop and report this block.")
    sys.exit(1)


def suite_counts():
    out = run([UVX, "pytest", "tests/", "-q", "--no-header", "-p", "no:cacheprovider"])
    lines = [l for l in out.stdout.strip().splitlines() if l.strip()]
    last = next((l for l in reversed(lines) if re.search(r"\d+ (passed|failed|error)", l)),
                lines[-1] if lines else "")
    counts = {k: 0 for k in ("passed", "failed", "skipped", "xfailed", "xpassed", "error")}
    for n, word in re.findall(r"(\d+) (passed|failed|skipped|xfailed|xpassed|errors?)", last):
        counts["error" if word.startswith("error") else word] = int(n)
    return counts, last


def commit_subject():
    out = run(["git", "log", "-1", "--format=%s"])
    return out.stdout.strip() if out.returncode == 0 else ""


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ORDER:
        print("usage: python3 tasks/apply.py TASK-01..TASK-07 [--check]")
        sys.exit(2)
    task, check_only = args[0], "--check" in args
    with open(os.path.join(HERE, "manifest.json"), encoding="utf-8") as f:
        spec = json.load(f)[task]
    idx = ORDER.index(task)

    # ---- preconditions
    if not os.path.exists(UVX):
        blocked(task, "precondition", "uvx at %s" % UVX, "missing", restore=False)
    if task == "TASK-01":
        if os.path.isdir(os.path.join(REPO, ".git")):
            blocked(task, "precondition", "no git repo yet", "a .git directory already exists", restore=False)
    else:
        prev = ORDER[idx - 1]
        if not commit_subject().startswith(prev + ":"):
            blocked(task, "precondition", "last commit subject starts with %s:" % prev,
                    repr(commit_subject()), restore=False)
        dirty = run(["git", "status", "--porcelain"]).stdout.strip()
        if dirty:
            blocked(task, "precondition", "clean working tree", dirty.splitlines()[0], restore=False)
    for item in spec["files"]:
        path = os.path.join(REPO, item["path"])
        if sha(path) != item["before"]:
            blocked(task, "precondition", "%s sha256 %s" % (item["path"], item["before"]),
                    sha(path), restore=False)
    if task == "TASK-07" and not os.path.isfile(os.path.join(SKILL_DIR, "SKILL.md")):
        blocked(task, "precondition", "skill at %s" % SKILL_DIR, "missing", restore=False)
    print("%s preconditions OK (%d files)" % (task, len(spec["files"])))
    if check_only:
        sys.exit(0)

    # ---- apply
    if task == "TASK-01":
        for cmd in (["git", "init", "-q"], ["git", "config", "user.name", "acadwrite"],
                    ["git", "config", "user.email", "acadwrite@localhost"],
                    ["git", "config", "commit.gpgsign", "false"]):
            run(cmd)
    for item in spec["files"]:
        src = os.path.join(HERE, "payload", task, item["path"])
        dst = os.path.join(REPO, item["path"])
        os.makedirs(os.path.dirname(dst) or REPO, exist_ok=True)
        shutil.copyfile(src, dst)
        if sha(dst) != item["after"]:
            blocked(task, "copy", "%s sha256 %s" % (item["path"], item["after"]), sha(dst))
    print("%s files copied and hash-checked" % task)

    # ---- verify
    counts, last = suite_counts()
    want = spec["expect"]
    bad = [k for k in ("passed", "skipped", "xfailed") if counts[k] != want[k]]
    bad += [k for k in ("failed", "xpassed", "error") if counts[k]]
    if bad:
        blocked(task, "test suite", "%(passed)d passed, %(skipped)d skipped, %(xfailed)d xfailed" % want, last)
    print("%s suite OK: %s" % (task, last))

    if task == "TASK-07":
        if not os.path.exists(SKILL_BACKUP):
            os.makedirs(os.path.dirname(SKILL_BACKUP), exist_ok=True)
            shutil.copytree(SKILL_DIR, SKILL_BACKUP)
        os.makedirs(os.path.join(SKILL_DIR, "references"), exist_ok=True)
        for rel in ("SKILL.md", "references/prompts.md", "references/ai-use-statement.md"):
            shutil.copyfile(os.path.join(REPO, "skill", rel), os.path.join(SKILL_DIR, rel))
            if sha(os.path.join(SKILL_DIR, rel)) != sha(os.path.join(REPO, "skill", rel)):
                blocked(task, "skill install", "identical copy of skill/%s" % rel, "differs")
        print("skill v2 installed to %s (v1 backup: %s)" % (SKILL_DIR, SKILL_BACKUP))
        ver = run(["python3", "-m", "acadwrite.cli", "--version"]).stdout.strip()
        if ver != "acadwrite 2.0.0":
            blocked(task, "version", "acadwrite 2.0.0", ver)

    # ---- commit
    run(["git", "add", "-A"])
    out = run(["git", "commit", "-q", "-m", "%s: %s" % (task, spec["title"]), "-m", last])
    if out.returncode != 0:
        blocked(task, "commit", "git commit succeeds", out.stderr.strip() or out.stdout.strip())
    if task == "TASK-07":
        tag = run(["git", "tag", "-a", "v2.0.0", "-m", "acadwrite v2.0.0"])
        if tag.returncode != 0:
            blocked(task, "tag", "tag v2.0.0 created", tag.stderr.strip() or tag.stdout.strip())
    print("DONE - %s committed: %s" % (task, commit_subject()))


if __name__ == "__main__":
    main()
