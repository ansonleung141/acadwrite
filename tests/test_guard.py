"""Revision-guard contracts: four seeded corruptions caught, clean edits pass."""
import os
import subprocess
import sys

from conftest import ROOT, read_sample
from acadwrite import guard as G

BASE = read_sample("test_converged")
TECH = open(os.path.join(ROOT, "samples", "fixture_tech.txt"), encoding="utf-8").read()


def test_identical_text_is_clean():
    assert G.check(BASE, BASE)["clean"]


def test_light_edit_is_clean():
    after = TECH.replace("We measured throughput", "Throughput was measured")
    assert G.check(TECH, after)["clean"]


def test_changed_number_is_caught():
    result = G.check(TECH, TECH.replace("604 Mbit/s", "640 Mbit/s"))
    assert not result["clean"]
    assert any(m["span"] == "604 Mbit/s" for m in result["missing"])


def test_dropped_identifier_is_caught():
    result = G.check(TECH, TECH.replace(" and rekeying followed RFC 7296", ""))
    assert any(m["span"] == "RFC 7296" for m in result["missing"])


def test_padding_is_caught():
    filler = (" It is important to note that this is a very important point that "
              "really matters a great deal in this context.") * 4
    result = G.check(BASE, BASE.replace("\n\n", filler + "\n\n", 1))
    assert any(f.startswith("PADDING") for f in result["drift"]["findings"])


def test_flattening_is_caught():
    sents = __import__("acadwrite.metrics", fromlist=["x"]).sentences(BASE)
    merged = " ".join(s.rstrip(".") + "," if i % 3 != 2 else s for i, s in enumerate(sents))
    result = G.check(BASE, merged)
    assert any(f.startswith("FLATTENING") for f in result["drift"]["findings"])


def test_cli_exit_codes(tmp_path):
    before, after = tmp_path / "b.txt", tmp_path / "a.txt"
    before.write_text(TECH, encoding="utf-8")
    after.write_text(TECH.replace("941", "914"), encoding="utf-8")
    run = lambda *a: subprocess.run([sys.executable, "-m", "acadwrite.cli", "guard", *a],
                                    cwd=ROOT, capture_output=True, text=True).returncode
    assert run(str(before), str(before)) == 0
    assert run(str(before), str(after)) == 2


# ------------------------------------------------ formatting edits are clean
def test_number_reformatting_is_clean():
    before = "The value was 0.5 with 1,000 samples and 50 % yield."
    after = "The value was .5 with 1000 samples and 50% yield."
    assert G.check(before, after)["clean"]


def test_citation_merge_is_clean():
    assert G.check("See [1], [2] for details.", "See [1, 2] for details.")["clean"]


def test_author_year_punctuation_is_clean():
    assert G.check("(Smith, 2020) argues this.", "(Smith 2020) argues this.")["clean"]


def test_punctuation_edit_near_a_year_is_clean():
    before = "In 2023 the sample was heated."
    after = "In 2023, the sample was heated."
    assert G.check(before, after)["clean"]


def test_legitimate_new_paragraph_is_clean():
    addition = ("A limitation of this study is the small sample, which limits "
                "generalisability to other cohorts and settings.")
    assert G.check(BASE, BASE + "\n\n" + addition)["clean"]


def test_deleting_most_of_the_text_is_caught():
    kept = BASE.split("\n\n")[0]
    result = G.check(BASE, kept)
    assert any(f.startswith("TEXT LOSS") for f in result["drift"]["findings"])


# ------------------------------------------------- percent, suffixes, citations
def test_dropped_percent_sign_is_caught():
    result = G.check("The yield was 45% overall.", "The yield was 45 overall.")
    assert not result["clean"]
    assert any(m["span"] == "45%" for m in result["missing"])


def test_percent_spacing_is_clean():
    assert G.check("Yield was 50 % total.", "Yield was 50% total.")["clean"]


def test_apa_year_suffix_is_caught():
    result = G.check("(Smith, 2020a) argues this.", "(Smith 2020b) argues this.")
    assert not result["clean"]


def test_unspaced_citation_merge_is_clean():
    assert G.check("See [1],[2] for details.", "See [1,2] for details.")["clean"]


def test_citation_range_compression_is_clean():
    assert G.check("See [3],[4],[5].", "See [3-5].")["clean"]
    assert G.check("See [12, 13].", "See [12,13].")["clean"]


def test_decimal_comma_is_not_a_thousands_separator():
    assert not G.check("The dose was 1,5 mg.", "The dose was 15 mg.")["clean"]
    assert G.check("The dose was 1,5 mg.", "The dose was 1.5 mg.")["clean"]


def test_url_deletion_reports_one_violation():
    result = G.check("See https://x.org/a for details.", "See  for details.")
    assert len(result["missing"]) == 1


def test_unit_without_a_space_is_clean():
    assert G.check("The mass was 2.5 GB.", "The mass was 2.5GB.")["clean"]
