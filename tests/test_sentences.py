"""Sentence segmentation contract.

Segmentation is the largest error source in every downstream metric (ASL feeds
all six readability indices), so it gets its own table.  Every case below is a
construct that actually appears in lab reports, solutions sets or engineering
papers.  Cases marked xfail are *known* defects: they must fail today and start
passing when the splitter is rewritten, which is why they carry a reason.
"""
import pytest

from acadwrite import metrics as M

CASES = [
    # (id, text, expected sentence count, reason-or-None for known defects)
    ("plain_two", "The cat sat. The dog ran.", 2, None),
    ("decimal", "A 2.5 mL aliquot was taken.", 1, None),
    ("decimal_pct", "Yield rose 3.5% over 2.25 h.", 1, None),
    ("eg_lower", "Samples (e.g. A1 and A2) were weighed.", 1, None),
    ("etal", "Smith et al. (2020) reported this.", 1, None),
    ("fig", "As Fig. 3 shows, the trend is clear.", 1, None),
    ("vs", "Control vs. treated groups differed.", 1, None),
    ("p_value", "A significant effect (p < .05) was found.", 1, None),
    ("n_value", "The sample size was n = 30.", 1, None),
    ("url", "See https://example.org/a.b for details.", 1, None),
    ("doi", "doi:10.1016/j.jbi.2020.103.", 1, None),
    ("semicolon", "It rose; then it fell.", 1, None),
    ("numbered", "1. Heat the sample. 2. Cool it.", 2, None),
    ("approx_caps", "Approx. 30 mL was added.", 1, None),
    ("initials", "J. Smith reported this.", 1, None),
    ("quoted", 'He said "Stop." Then he left.', 2, None),
    ("ellipsis", "Wait... what happened?", 1, None),
    ("parenthetical", "The value (see Fig. 2(a). p. 4) was high.", 1, None),
    ("equation", "Using F = ma. we computed the force.", 1, None),
    ("bullets_count", "Results:\n- Sample A was heated.\n- Sample B was cooled.", 2, None),
    ("heading_count", "Methods\n\nWe did X.", 1, None),
    ("word_final_p", "The pump was set up. The valve opened.", 2, None),
    ("table", "Table 1. Measured values.\nSample | Mass (g)\nA | 2.5", 0, None),
]


@pytest.mark.parametrize(
    "cid,text,expected,_reason",
    [
        pytest.param(cid, text, expected, reason, id=cid,
                     marks=[] if reason is None else
                     [pytest.mark.xfail(strict=True, reason=reason)])
        for cid, text, expected, reason in CASES
    ],
)
def test_sentence_count(cid, text, expected, _reason):
    assert len(M.sentences(text)) == expected


def test_bullet_header_is_not_part_of_the_first_sentence():
    sents = M.sentences("Results:\n- Sample A was heated.\n- Sample B was cooled.")
    assert sents[0] == "- Sample A was heated."


def test_heading_is_not_merged_into_a_body_sentence():
    sents = M.sentences("Methods\n\nWe did X.")
    assert sents == ["We did X."]


@pytest.mark.parametrize("text,expected", [
    ("", 0),
    ("   \n\t ", 0),
    ("...", 0),
    ("123 456", 0),
])
def test_no_text_means_no_sentences(text, expected):
    assert len(M.sentences(text)) == expected


def test_every_sentence_contains_a_word(sample):
    for sentence in M.sentences(sample[1]):
        assert M.WORD_RE.search(sentence)


def test_sentences_rejoin_to_the_original_words(sample):
    """Segmentation must not lose or invent tokens."""
    text = sample[1]
    joined = " ".join(M.sentences(text))
    assert M.tokenize(joined) == M.tokenize(text)


# ------------------------------------------------------- prose-view contracts
def test_short_sentence_case_paragraph_is_not_dropped_as_a_heading():
    text = "The results were inconclusive for the second trial"
    assert M.sentences(text) == [text]
    assert M.prose_text(text) == text


def test_markdown_heading_is_dropped_even_when_long():
    text = "# The effect of temperature on the rate of enzyme catalysed reactions\n\nBody text here."
    assert "effect of temperature" not in M.prose_text(text)


def test_equation_line_with_terminal_punctuation_is_kept():
    assert M.prose_text("We set n = 10.") == "We set n = 10."


def test_equation_line_without_punctuation_is_dropped():
    assert M.prose_text("E = mc2\n\nThe result held.") == "The result held."


def test_colon_lead_in_sentence_is_kept():
    text = "The following procedure was used:\n\nWe heated the sample. We cooled it slowly."
    assert "following procedure" in M.prose_text(text)
