"""Citation and source checks for an acadwrite project directory.

Input: PROJECT/claims.json (the claim ledger) and PROJECT/01-research-notes.md
(the locked sources). Optional: PROJECT/draft/*.md for the similarity check.

  acadwrite citecheck PROJECT [--offline] [--json]

Checks (each finding: check, level fail|warn, id, detail):
  uncited_claim       fail  a claim with no source_ids
  unknown_source      fail  a claim cites an id that is not in sources
  unused_source       warn  a source no claim cites
  missing_quote       warn  a claim without a supporting quote
  quote_not_in_notes  fail  the quote does not appear in the source's notes block
  doi_unresolved      fail  Crossref has no record for the DOI (online only)
  doi_mismatch        fail  Crossref title shares < 50% of words with the citation
  verbatim_run        warn  8+ consecutive words of the draft copied from the notes
Exit: 0 clean, 1 warnings only, 2 any fail, 3 no claims.json in PROJECT.
"""
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from . import ROOT

CROSSREF = "https://api.crossref.org/works/"
USER_AGENT = "acadwrite-citecheck/2.0 (mailto:local@example.invalid)"
CACHE_DIR = os.path.join(ROOT, "data", ".crossref_cache")
RUN_WORDS = 8
_last_call = [0.0]


def _words(text):
    text = (text.replace("\u2019", "'").replace("\u2018", "'")
                .replace("\u201c", '"').replace("\u201d", '"'))
    return re.findall(r"[a-z0-9']+", text.lower())


def _is_zh(text):
    from . import zh as Z
    return Z.detect_lang(text) == "zh" or Z.has_cjk_punct(text)


def _plain(text):
    """Language-aware comparable form: hanzi-only string for zh, word string
    for English (so a Chinese quote can actually be verified)."""
    if _is_zh(text):
        from . import zh as Z
        return "".join(Z.hanzi(text))
    return " ".join(_words(text))


_DOI_PREFIXES = ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/",
                 "http://dx.doi.org/", "doi:")


def clean_doi(doi):
    """Accept '10.x/y', 'doi:10.x/y' or a doi.org URL; drop wrappers.

    HTML entities are decoded, angle brackets and internal whitespace removed,
    a 'doi:' marker is found anywhere in the string, and trailing sentence
    punctuation is dropped.
    """
    import html
    doi = html.unescape(doi or "").strip().strip("<>").strip()
    low = doi.lower()
    idx = low.rfind("doi:")
    if idx != -1:
        doi = doi[idx + 4:].strip()
    low = doi.lower()
    for prefix in _DOI_PREFIXES:
        if low.startswith(prefix):
            doi = doi[len(prefix):]
            break
    return re.sub(r"\s+", "", doi).rstrip(".,;)]")


def notes_blocks(notes):
    """Map source id -> text of its '## <ID> ...' block in the research notes."""
    blocks, current, buf = {}, None, []
    for line in notes.splitlines():
        m = re.match(r"^##\s+\[?([A-Za-z0-9_-]+)\]?", line)
        if m:
            if current:
                blocks[current] = "\n".join(buf)
            current, buf = m.group(1), []
        elif current:
            buf.append(line)
    if current:
        blocks[current] = "\n".join(buf)
    return blocks


def crossref_title(doi, fetch=True):
    """Return (status, title) where status is 'ok', 'missing' or 'error'."""
    doi = clean_doi(doi)
    if not doi:
        return "missing", None
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, hashlib.sha256(doi.lower().encode()).hexdigest() + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cached = json.load(f)
        return cached["status"], cached["title"]
    if not fetch:
        return "error", None
    wait = 1.0 - (time.time() - _last_call[0])
    if wait > 0:
        time.sleep(wait)
    _last_call[0] = time.time()
    url = CROSSREF + urllib.parse.quote(doi, safe="/()<>:;[]")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            title = (json.load(resp)["message"].get("title") or [""])[0]
        status = "ok"
    except urllib.error.HTTPError as e:
        if e.code != 404:
            return "error", None
        status, title = "missing", None
    except (urllib.error.URLError, TimeoutError, OSError):
        return "error", None
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"doi": doi, "status": status, "title": title}, f)
    return status, title


def title_overlap(a, b):
    wa = {w for w in _words(a) if len(w) > 3}
    wb = {w for w in _words(b) if len(w) > 3}
    return len(wa & wb) / max(1, min(len(wa), len(wb)))


def verbatim_runs(draft, source, n=RUN_WORDS):
    """Distinct copied sequences in both texts: 8 words (English) or 12
    hanzi (Chinese)."""
    if _is_zh(draft):
        from . import zh as Z
        d, s, n = "".join(Z.hanzi(draft)), "".join(Z.hanzi(source)), 12
    else:
        d, s = _words(draft), _words(source)
    if isinstance(d, str):
        grams = {s[i:i + n] for i in range(len(s) - n + 1)}
    else:
        grams = {tuple(s[i:i + n]) for i in range(len(s) - n + 1)}
    seen, out, i = set(), [], 0
    while i <= len(d) - n:
        window = d[i:i + n]
        hit = window in grams if isinstance(window, str) else tuple(window) in grams
        if hit:
            j = i + n
            while j < len(d):
                nxt = d[j - n + 1:j + 1]
                nxt = nxt if isinstance(nxt, str) else tuple(nxt)
                if nxt not in grams:
                    break
                j += 1
            run = "".join(d[i:j]) if isinstance(d, str) else " ".join(d[i:j])
            if run not in seen:
                seen.add(run)
                out.append(run)
            i = j
        else:
            i += 1
    return out


def check(ledger, notes, drafts=(), online=False):
    findings = []
    sources = {s["id"]: s for s in ledger.get("sources", [])}
    blocks = notes_blocks(notes)
    cited = set()
    for c in ledger.get("claims", []):
        ids = c.get("source_ids") or []
        cited.update(ids)
        if not ids:
            findings.append({"check": "uncited_claim", "level": "fail", "id": c["id"],
                             "detail": c.get("text", "")[:80]})
        for sid in ids:
            if sid not in sources:
                findings.append({"check": "unknown_source", "level": "fail", "id": c["id"],
                                 "detail": "cites %s, which is not in sources" % sid})
        quote = (c.get("quote") or "").strip()
        qplain = _plain(quote)
        # English minimum is 3 WORDS; Chinese minimum is 6 HANZI.
        too_short = len(qplain) < 6 if _is_zh(quote) else len(_words(quote)) < 3
        if not quote:
            findings.append({"check": "missing_quote", "level": "warn", "id": c["id"],
                             "detail": "no supporting quote"})
        elif ids and too_short:
            findings.append({"check": "quote_too_short", "level": "warn", "id": c["id"],
                             "detail": "quote %r is too short to verify" % quote[:50]})
        elif ids and not any(qplain in _plain(blocks.get(sid, ""))
                             for sid in ids):
            findings.append({"check": "quote_not_in_notes", "level": "fail", "id": c["id"],
                             "detail": "quote %r not found in the notes of %s" % (quote[:50], ids)})
    for sid in sources:
        if sid not in cited:
            findings.append({"check": "unused_source", "level": "warn", "id": sid,
                             "detail": "no claim cites this source"})
    if online:
        for sid, s in sources.items():
            doi = clean_doi(s.get("doi") or "")
            if not doi:
                continue
            status, title = crossref_title(doi)
            if status == "missing":
                findings.append({"check": "doi_unresolved", "level": "fail", "id": sid,
                                 "detail": "Crossref has no record of %s" % doi})
            elif status == "ok" and title_overlap(title, s.get("citation", "")) < 0.5:
                findings.append({"check": "doi_mismatch", "level": "fail", "id": sid,
                                 "detail": "Crossref title %r does not match the citation" % title[:60]})
            elif status == "error":
                findings.append({"check": "doi_unchecked", "level": "warn", "id": sid,
                                 "detail": "Crossref unreachable; re-run online"})
    all_notes = "\n".join(blocks.values())
    for name, text in drafts:
        for run in verbatim_runs(text, all_notes):
            findings.append({"check": "verbatim_run", "level": "warn", "id": name,
                             "detail": "copied from notes: %r" % run[:90]})
    return findings


class ProjectError(Exception):
    """The project exists but its ledger cannot be read."""


def _read_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, OSError) as exc:
        raise ProjectError("cannot read %s: %s" % (os.path.basename(path), exc))


def check_project(path, online=False):
    claims = os.path.join(path, "claims.json")
    if not os.path.isfile(claims):
        return None
    try:
        with open(claims, encoding="utf-8") as f:
            ledger = json.load(f)
    except json.JSONDecodeError as exc:
        raise ProjectError("claims.json is not valid JSON: %s" % exc)
    except (UnicodeDecodeError, OSError) as exc:
        raise ProjectError("cannot read claims.json: %s" % exc)
    notes_path = os.path.join(path, "01-research-notes.md")
    notes = _read_text(notes_path) if os.path.isfile(notes_path) else ""
    drafts = []
    draft_dir = os.path.join(path, "draft")
    if os.path.isdir(draft_dir):
        for name in sorted(os.listdir(draft_dir)):
            if name.endswith(".md"):
                drafts.append((name, _read_text(os.path.join(draft_dir, name))))
    try:
        return check(ledger, notes, drafts, online=online)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ProjectError("claims.json is missing required fields: %s" % exc)


def exit_code(findings):
    if findings is None:
        return 3
    if any(f["level"] == "fail" for f in findings):
        return 2
    return 1 if findings else 0
