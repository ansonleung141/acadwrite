"""zh-mode integration contracts: metrics, detector direction, qa verdicts,
guard spans, citecheck quotes and the CLI --lang flag."""
import json
import os
import subprocess
import sys

import pytest

from conftest import ROOT
from acadwrite import citecheck as CC
from acadwrite import detect, guard, metrics, qa
from acadwrite import zh


def read_sample(name):
    with open(os.path.join(ROOT, "samples", name + ".txt"), encoding="utf-8") as f:
        return f.read()


def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "acadwrite.cli", *args],
                          cwd=ROOT, capture_output=True, text=True)


# ------------------------------------------------------------------- metrics
def test_zh_metrics_measure_characters_not_english_words():
    m = metrics.analyse_zh(read_sample("sample_zh_academic"))
    assert m["chars"] > 300 and m["sentences"] >= 10
    assert 12 <= m["sentence_stats"]["mean"] <= 45
    assert m["spoken_per_1000"] == 0.0
    assert m["simplified_ratio"] == 0.0


def test_spoken_fixture_measures_cantonese_markers():
    m = metrics.analyse_zh(read_sample("test_zh_spoken"))
    assert m["spoken_per_1000"] > 50


# ------------------------------------------------------------------ detector
def test_zh_ai_fixture_scores_high():
    d = detect.analyse_zh(read_sample("test_zh_ai"))
    assert d["band"] in ("high", "very high")
    assert any(h["phrase"] == "綜上上述" or h["phrase"] == "綜上所述" for h in d["hits"])


def test_zh_human_sample_scores_low():
    assert detect.analyse_zh(read_sample("sample_zh_academic"))["band"] == "low"


def test_zh_detector_reports_negpar_and_spans():
    text = "此制不僅改變了考試內容，而且重塑了士人的知識結構。"
    d = detect.analyse_zh(text)
    assert d["features"]["negpar_per_1000"]["value"] > 0
    assert any(s["feature"] == "negative_parallelism" for s in d["spans"])


# ------------------------------------------------------------------------ qa
def test_zh_qa_human_sample_passes():
    r = qa.evaluate(read_sample("sample_zh_academic"), lang="zh")
    assert r["exit_code"] == 0 and r["lang"] == "zh"
    assert r["detect"]["band"] == "low"


def test_zh_qa_ai_fixture_fails_via_detector():
    r = qa.evaluate(read_sample("test_zh_ai"), lang="zh")
    assert r["exit_code"] == 2 and r["det_fail"]


def test_zh_qa_spoken_fixture_fails_on_register():
    r = qa.evaluate(read_sample("test_zh_spoken"), lang="zh")
    assert r["exit_code"] == 2
    spoken = [x for x in r["rows"] if x["construct"] == "spoken_per_1000"][0]
    assert spoken["status"] == "FAIL"


def test_zh_qa_short_text_is_insufficient():
    r = qa.evaluate("此句過短，不足為證。", lang="zh")
    assert r["exit_code"] == 3


def test_qa_auto_detects_language():
    assert qa.evaluate(read_sample("sample_zh_academic"))["lang"] == "zh"
    en = qa.evaluate(read_sample("test_converged"))
    assert "lang" not in en and en["rows"][0]["cell"] == "essay_fulltext"


def test_zh_bands_file_is_wellformed():
    b = qa.load_bands_zh()
    assert set(b["cells"]) >= {"zh_essay_fulltext", "zh_report_fulltext"}
    for cell in b["cells"].values():
        assert "sentence_mean_chars" in cell and "warn" in cell["sentence_mean_chars"]


# --------------------------------------------------------------------- guard
def test_guard_zh_book_title_deletion_is_caught():
    r = guard.check("見《國史大綱》一書。", "見一書。")
    assert any(m["span"] == "《國史大綱》" for m in r["missing"])


def test_guard_zh_full_width_number_change_is_caught():
    assert not guard.check("樣本共計３６０份。", "樣本共計４６０份。")["clean"]


def test_guard_zh_width_only_edits_are_clean():
    assert guard.check("全書共５００頁。", "全書共500頁。")["clean"]
    assert guard.check("［1］", "[1]")["clean"]
    assert guard.check("增長率達１２．５％。", "增長率達12.5%。")["clean"]


def test_guard_zh_author_year_deletion_is_caught():
    r = guard.check("錢穆（1996）指出此點。", "錢穆指出此點。")
    assert r["missing"]


# ----------------------------------------------------------------- citecheck
@pytest.fixture()
def zh_project(tmp_path):
    (tmp_path / "01-research-notes.md").write_text(
        "## S1 錢穆（1996）\n錢穆指出宋代科舉以考試取士，寒門子弟因此得以入仕。\n",
        encoding="utf-8")
    ledger = {"sources": [{"id": "S1", "citation": "錢穆（1996）《國史大綱》", "doi": ""}],
              "claims": [{"id": "C1", "text": "科舉促進流動", "source_ids": ["S1"],
                          "quote": "科舉以考試取士，寒門子弟因此得以入仕"},
                         {"id": "C2", "text": "偽引", "source_ids": ["S1"],
                          "quote": "完全不相干的捏造引文內容"}]}
    (tmp_path / "claims.json").write_text(json.dumps(ledger, ensure_ascii=False),
                                          encoding="utf-8")
    return tmp_path


def test_citecheck_zh_real_quote_passes(zh_project):
    findings = CC.check_project(str(zh_project), online=False)
    assert not any(f["id"] == "C1" and f["check"] == "quote_not_in_notes"
                   for f in findings)


def test_citecheck_zh_fabricated_quote_fails(zh_project):
    findings = CC.check_project(str(zh_project), online=False)
    assert any(f["id"] == "C2" and f["check"] == "quote_not_in_notes"
               and f["level"] == "fail" for f in findings)
    assert CC.exit_code(findings) == 2


def test_citecheck_zh_short_quote_warns():
    f = CC.check({"sources": [{"id": "S1", "citation": "x", "doi": ""}],
                  "claims": [{"id": "C1", "text": "x", "source_ids": ["S1"],
                              "quote": "短引"}]}, "## S1\n短引也")
    assert any(x["check"] == "quote_too_short" for x in f)


def test_verbatim_runs_zh_uses_hanzi_windows():
    draft = "宋代科舉以考試取士，寒門子弟因此得以入仕，此說見於錢穆。"
    notes = "錢穆指出：宋代科舉以考試取士，寒門子弟因此得以入仕。"
    runs = CC.verbatim_runs(draft, notes)
    assert any("科舉以考試取士" in r for r in runs)


# ----------------------------------------------------------------------- CLI
def test_cli_qa_lang_zh_flag():
    out = run_cli("qa", os.path.join(ROOT, "samples", "sample_zh_academic.txt"),
                  "--lang", "zh")
    assert out.returncode == 0 and "zh_essay_fulltext" in out.stdout


def test_cli_qa_auto_detects_zh():
    out = run_cli("qa", os.path.join(ROOT, "samples", "test_zh_ai.txt"))
    assert out.returncode == 2


def test_cli_detect_zh_json_has_features():
    out = run_cli("detect", os.path.join(ROOT, "samples", "test_zh_ai.txt"), "--json")
    payload = json.loads(out.stdout)
    assert payload["band"] == "high"
    assert "phrase_density_per_150" in payload["features"]


def test_cli_guard_zh_number_change():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        b, a = os.path.join(d, "b.txt"), os.path.join(d, "a.txt")
        open(b, "w", encoding="utf-8").write("樣本共計３６０份。")
        open(a, "w", encoding="utf-8").write("樣本共計４６０份。")
        assert run_cli("guard", b, a).returncode == 2
