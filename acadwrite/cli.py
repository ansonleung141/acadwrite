#!/usr/bin/env python3
"""acadwrite — academic writing quality toolkit.

Commands:
  new        scaffold an essay/report/lab project directory
  metrics    readability, diversity, register, cohesion metrics
  detect     AI-style indicator analysis
  humanize   humanization brief (+ safe word-swap pass with --apply)
  qa         combined quality gate report (metrics + detect + brief)

Style-indicator analysis is a revision aid, not an authorship verdict —
see README and ~/.hermes/academic-writing/research/.
"""
import argparse
import json
import os
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from acadwrite import DATA_DIR, __version__
from acadwrite import bench, citecheck, detect, docx, guard, humanize, metrics, qa, scaffold
from acadwrite import zh


def _read(path):
    """Read a UTF-8 text file or a .docx; bad input exits 2 with a one-line message."""
    try:
        if docx.is_docx(path):
            return docx.read_text(path)
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        sys.stderr.write("acadwrite: error: file not found: %s\n" % path)
    except IsADirectoryError:
        sys.stderr.write("acadwrite: error: is a directory, not a file: %s\n" % path)
    except UnicodeDecodeError:
        sys.stderr.write("acadwrite: error: file is not valid UTF-8 text: %s\n" % path)
    except (zipfile.BadZipFile, KeyError):
        sys.stderr.write("acadwrite: error: not a readable .docx file: %s\n" % path)
    except ET.ParseError:
        sys.stderr.write("acadwrite: error: .docx has malformed XML: %s\n" % path)
    except OSError as exc:
        sys.stderr.write("acadwrite: error: cannot read %s: %s\n" % (path, exc))
    sys.exit(2)


def _print_metrics(result):
    for key, val in result.items():
        if isinstance(val, dict):
            print(key + ":")
            for k, v in val.items():
                if isinstance(v, float):
                    print("   %-32s %.3f" % (k, v))
                else:
                    print("   %-32s %s" % (k, v))
        elif isinstance(val, float):
            print("%-32s %.3f" % (key, val))
        else:
            print("%-32s %s" % (key, val))


def _print_brief(brief):
    print("== Humanization brief ==")
    for i, t in enumerate(brief["tips"], 1):
        print("  %d. %s" % (i, t))
    print("  Targets: " + ", ".join("%s: %s" % kv for kv in brief["targets"].items()))
    if brief["substitutions"]:
        print("  Suggested word-level swaps:")
        for s in brief["substitutions"][:12]:
            line = "    L%4d  %r -> %r" % (s["line"], s["phrase"], s["suggest"])
            if s["also"]:
                line += "  (also: %s)" % ", ".join(s["also"])
            print(line)
    print("  " + brief["note"])


def cmd_new(a):
    base, files = scaffold.create(a.title, a.type, a.cite, a.dir)
    print("Created project: %s" % base)
    for f in files:
        print("  " + f)


def cmd_metrics(a):
    text = _read(a.file)
    lang = a.lang if getattr(a, "lang", "auto") != "auto" else zh.detect_lang(text)
    if lang == "zh":
        result = metrics.analyse_zh(text)
    else:
        result = metrics.analyse(text,
                                 os.path.join(DATA_DIR, "awl_families.txt"),
                                 os.path.join(DATA_DIR, "freq_10k.txt"))
    if a.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        _print_metrics(result)


def cmd_detect(a):
    text = _read(a.file)
    lang = a.lang if getattr(a, "lang", "auto") != "auto" else zh.detect_lang(text)
    result = detect.analyse_zh(text) if lang == "zh" else detect.analyse(text)
    if a.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print("== AI-style indicators ==")
        score = "n/a" if result["score"] is None else "%s / 100" % result["score"]
        print("  Stylistic AI-likeness: %s  ->  band: %s" % (score, result["band"].upper()))
        if result["min_length_note"]:
            print("  " + result["min_length_note"])
        if result["reasons"]:
            print("  Reasons:")
            for r in result["reasons"]:
                print("    - " + r)
        if result["hits"]:
            print("  Phrase hits (line: phrase -> suggestion):")
            for h in result["hits"][:20]:
                alt = h["alternatives"][0] if h["alternatives"] else "-"
                print("    L%4d  sev%d  %r -> %r" % (h["line"], h["severity"], h["phrase"], alt))
        print("  " + result["caveat"])


def cmd_humanize(a):
    text = _read(a.file)
    det = detect.analyse(text)
    brief = humanize.build_brief(text, det)
    _print_brief(brief)
    if a.apply:
        out_text, changed = humanize.apply_substitutions(text, detect.load_phrases())
        out = a.out or os.path.splitext(a.file)[0] + "_humanized.txt"
        with open(out, "w", encoding="utf-8") as f:
            f.write(out_text)
        print("\nApplied %d safe word swaps -> %s" % (len(changed), out))
        for old, new in changed:
            print("  %r -> %r" % (old, new))
        print("Review every swap in context - word swaps alone do not humanize.")


def cmd_qa(a):
    text = _read(a.file)
    try:
        result = qa.evaluate(text, genre=a.genre, section=a.section, lang=a.lang)
    except ValueError as exc:
        sys.stderr.write("acadwrite: error: %s\n" % exc)
        sys.exit(2)
    if a.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        qa.render(result)
    sys.exit(result["exit_code"])


def cmd_guard(a):
    result = guard.check(_read(a.before), _read(a.after))
    if a.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print("== Revision guard ==")
        for v in result["violations"]:
            print("  VIOLATION: " + v)
        if result["clean"]:
            print("  CLEAN: protected spans intact, no padding/diversity/flattening drift.")
    sys.exit(0 if result["clean"] else 2)


def cmd_citecheck(a):
    online = not a.offline and os.environ.get("ACADWRITE_OFFLINE") != "1"
    try:
        findings = citecheck.check_project(a.project, online=online)
    except citecheck.ProjectError as exc:
        if a.json:
            print(json.dumps({"findings": None, "error": str(exc), "exit_code": 3}, indent=2))
        else:
            sys.stderr.write("citecheck: %s\n" % exc)
        sys.exit(3)
    code = citecheck.exit_code(findings)
    if a.json:
        print(json.dumps({"findings": findings, "exit_code": code}, indent=2))
    elif findings is None:
        print("citecheck: no claims.json in %s" % a.project)
    else:
        print("== Citation check (%s) ==" % ("online" if online else "offline"))
        for f in findings:
            print("  %-4s  %-18s %-6s %s" % (f["level"].upper(), f["check"], f["id"], f["detail"]))
        if not findings:
            print("  CLEAN: every claim cited, quoted and traceable.")
    sys.exit(code)


def cmd_bench(a):
    if not os.path.isdir(a.corpus):
        sys.stderr.write("acadwrite: error: corpus directory not found: %s\n" % a.corpus)
        sys.exit(3)
    if a.action == "stats":
        print(json.dumps(bench.stats(a.corpus), indent=2))
    elif a.action == "bands":
        if not a.out:
            sys.stderr.write("acadwrite: error: bench bands needs an OUT path\n")
            sys.exit(2)
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(bench.candidate_bands(a.corpus), f, indent=1)
        print("candidate bands written to %s (review before use)" % a.out)
    else:
        print(json.dumps(bench.false_alarm(a.corpus), indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="acadwrite",
        description="Academic writing toolkit: metrics, AI-style detection, "
                    "humanization briefs, QA gates.")
    parser.add_argument("--version", action="version", version="acadwrite %s" % __version__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new", help="scaffold an essay/report/lab project")
    p_new.add_argument("title")
    p_new.add_argument("--type", choices=["essay", "report", "lab"], default="essay")
    p_new.add_argument("--cite", choices=["ieee", "apa", "harvard"], default="ieee")
    p_new.add_argument("--dir", default=None,
                       help="output directory (default: <title-slug> under cwd)")
    p_new.set_defaults(fn=cmd_new)

    for name, fn in [("metrics", cmd_metrics), ("detect", cmd_detect), ("qa", cmd_qa)]:
        p = sub.add_parser(name)
        p.add_argument("file")
        p.add_argument("--json", action="store_true")
        p.add_argument("--lang", choices=["auto", "en", "zh"], default="auto",
                       help="force language (default: detect per document)")
        if name == "qa":
            p.add_argument("--genre", choices=list(qa.GENRES), default="essay")
            p.add_argument("--section", choices=list(qa.SECTIONS), default=None)
        p.set_defaults(fn=fn)

    p_h = sub.add_parser("humanize", help="humanization brief; --apply for safe word swaps")
    p_h.add_argument("file")
    p_h.add_argument("--apply", action="store_true")
    p_h.add_argument("-o", "--out", default=None)
    p_h.set_defaults(fn=cmd_humanize)

    p_g = sub.add_parser("guard", help="check a revision: protected spans + drift")
    p_g.add_argument("before")
    p_g.add_argument("after")
    p_g.add_argument("--json", action="store_true")
    p_g.set_defaults(fn=cmd_guard)

    p_c = sub.add_parser("citecheck", help="claim ledger + DOI + copied-text checks")
    p_c.add_argument("project")
    p_c.add_argument("--offline", action="store_true")
    p_c.add_argument("--json", action="store_true")
    p_c.set_defaults(fn=cmd_citecheck)

    p_b = sub.add_parser("bench", help="corpus stats, candidate bands, false-alarm rate")
    p_b.add_argument("action", choices=["stats", "bands", "alarm"])
    p_b.add_argument("corpus")
    p_b.add_argument("out", nargs="?")
    p_b.set_defaults(fn=cmd_bench)

    a = parser.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
