#!/usr/bin/env python3
"""Build a calibration corpus from open sources (local use only).

- Europe PMC OA subset: report_fulltext + abstract + intro/methods/results/
  discussion/conclusion from open-access journal articles (JATS XML).
- PERSUADE 2.0 (CC BY 4.0): high-scoring grade-11/12 argumentative essays, used
  only as a lower-bound sanity check for essay_fulltext, NOT to set edges.

Texts stay in ~/.hermes/cache/scratch/aw-corpus (never committed).
"""
import concurrent.futures as cf
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from xml.etree import ElementTree as ET

CORPUS = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.expanduser("~/.hermes/cache/scratch/aw-corpus")
UA = {"User-Agent": "acadwrite-calibration/1.0 (mailto:local@example.invalid)"}
CELLS = ["report_fulltext", "abstract", "intro", "methods", "results",
         "discussion", "conclusion"]


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def sec_text(sec):
    """Full text of a section INCLUDING its nested subsections (one document)."""
    parts = []
    for child in sec:
        if child.tag == "title":
            continue
        parts.append("".join(child.itertext()))
    return clean(" ".join(parts))


def europepmc():
    q = 'OPEN_ACCESS:Y AND HAS_FT:Y AND SRC:MED AND PUB_TYPE:"Journal Article"'
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="
           + urllib.parse.quote(q) + "&format=json&pageSize=150&resultType=lite&sort=CITED%20desc")
    res = json.loads(get(url))["resultList"]["result"]
    ids = [r.get("pmcid") for r in res if r.get("pmcid")]
    print("europepmc candidates:", len(ids), flush=True)

    def one(pmcid):
        try:
            root = ET.fromstring(get(
                "https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML" % pmcid))
        except Exception:
            return pmcid, None
        body = root.find(".//body")
        if body is None:
            return pmcid, None
        found = {}
        for s in body.findall("sec"):
            title = clean(s.findtext("title") or "").lower()
            text = sec_text(s)
            if not text:
                continue
            if ("introduction" in title or title == "background") and "intro" not in found:
                found["intro"] = text
            elif "method" in title and "methods" not in found:
                found["methods"] = text
            elif ("result" in title) and "results" not in found:
                found["results"] = text
            elif "discussion" in title and "discussion" not in found:
                found["discussion"] = text
            elif "conclusion" in title and "conclusion" not in found:
                found["conclusion"] = text
        ab = root.find(".//abstract")
        if ab is not None:
            found["abstract"] = clean("".join(ab.itertext()))
        full = " ".join(sec_text(s) for s in body.findall("sec"))
        if len(full.split()) >= 300:
            found["report_fulltext"] = full
        return pmcid, found

    out = {k: [] for k in CELLS}
    meta = []
    with cf.ThreadPoolExecutor(max_workers=10) as ex:
        for pmcid, found in ex.map(one, ids):
            if not found:
                continue
            meta.append({"pmcid": pmcid})
            for k, v in found.items():
                if len(v.split()) >= 150:
                    out[k].append((pmcid, v))
            print(pmcid, sorted(found), flush=True)
    return out, meta


def persuade():
    rows = []
    for offset in range(0, 2500, 100):
        url = ("https://datasets-server.huggingface.co/rows?dataset=nlpatunt/D_persuade_2"
               "&config=default&split=train&offset=%d&length=100" % offset)
        try:
            rows += [r["row"] for r in json.loads(get(url))["rows"]]
        except Exception as exc:
            print("persuade page failed", offset, exc, flush=True)
            break
        if len(rows) >= 2000:
            break
    picked = []
    for r in rows:
        text = r.get("full_text") or ""
        try:
            score = int(float(r.get("holistic_essay_score") or 0))
            grade = int(float(r.get("grade_level") or 0))
        except ValueError:
            continue
        if grade < 11 or score < 4 or len(text.split()) < 300:
            continue
        picked.append((str(r.get("essay_id_comp") or len(picked)), text))
        if len(picked) >= 60:
            break
    print("persuade rows:", len(rows), "picked:", len(picked), flush=True)
    return picked


def main():
    if os.path.isdir(CORPUS):
        if not os.path.basename(CORPUS.rstrip("/")).startswith("aw-corpus"):
            raise SystemExit("refusing to delete %s: point OUTDIR at an aw-corpus* directory" % CORPUS)
        import shutil
        shutil.rmtree(CORPUS)
    os.makedirs(CORPUS, exist_ok=True)
    epmc, meta = europepmc()
    essay = persuade()
    epmc["essay_fulltext_lowerbound"] = essay
    counts = {}
    for cell, items in epmc.items():
        d = os.path.join(CORPUS, cell)
        os.makedirs(d, exist_ok=True)
        for ident, text in items:
            with open(os.path.join(d, ident + ".txt"), "w", encoding="utf-8") as f:
                f.write(text)
        counts[cell] = len(items)
    with open(os.path.join(CORPUS, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"europepmc_articles": meta,
                   "persuade_note": "essay_fulltext_lowerbound is PERSUADE 2.0 "
                                    "(CC BY 4.0, high-scoring grade 11-12): a lower-bound "
                                    "sanity check, not an edge-setting corpus.",
                   "counts": counts}, f, indent=1)
    with open(os.path.join(CORPUS, "README.md"), "w", encoding="utf-8") as f:
        f.write("# Calibration corpus (local only)\n\n"
                "Europe PMC OA articles for report/abstract/section cells; PERSUADE 2.0 "
                "(CC BY 4.0) high-scoring grade-11/12 essays as a lower-bound essay check.\n"
                "Do not commit the texts: licences vary per article and the corpus is for "
                "local metric calibration only.\n")
    print("COUNTS", counts, flush=True)


if __name__ == "__main__":
    main()
