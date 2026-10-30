"""zh-layer core contracts: detection, sentence split, prose view, punctuation.

These tests cover the language primitives only; metrics/detector/guard/
citecheck integration tests arrive with phase 3.
"""
import os

import pytest

from conftest import ROOT
from acadwrite import zh


def read_sample(name):
    with open(os.path.join(ROOT, "samples", name + ".txt"), encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------ language
def test_detects_chinese_english_and_mixed():
    assert zh.detect_lang(read_sample("sample_zh_academic")) == "zh"
    assert zh.detect_lang(read_sample("test_converged")) == "en"
    assert zh.detect_lang("這是中文 with some English words") == "zh"
    assert zh.detect_lang("The sample, 很 small sprinkle, was heated.") == "en"
    assert zh.detect_lang("") == "en"


# ------------------------------------------------------------------ sentences
def test_sentence_split_on_chinese_terminals():
    sents = zh.sentences("第一句。第二句！第三句？未完的尾巴")
    assert len(sents) == 4
    assert sents[0].endswith("。") and sents[3] == "未完的尾巴"


def test_sentence_split_keeps_quote_closers_inside():
    sents = zh.sentences("他說：「此乃定論。」其後再無異議。")
    assert len(sents) == 2
    assert sents[0].endswith("」")


def test_no_empty_sentences():
    sents = zh.sentences("  。 \n\n ？實句。")
    assert all(s.strip() for s in sents)
    assert any("實句" in s for s in sents)


# ------------------------------------------------------------------ counting
def test_char_count_is_hanzi_only():
    text = "科舉取士，凡 1200 年；此乃事實。"
    assert zh.char_count(text) == len([c for c in "科舉取士凡年此乃事實"])


def test_bigrams_length():
    assert zh.bigrams("科舉取士") == ["科舉", "舉取", "取士"]


# ------------------------------------------------------------------ prose view
def test_prose_view_drops_headings_tables_labels():
    text = ("# 第一章 緒論\n\n"
            "| 項目 | 數值 |\n|---|---|\n| 進士 | 三百人 |\n\n"
            "研究方法：\n\n"
            "本文以宋代史料為基礎，考察科舉與社會流動的關係。")
    units = zh.prose_view(text)
    assert len(units) == 1 and "史料" in units[0]
    assert not any("緒論" in u or "項目" in u or "研究方法" in u for u in units)


def test_prose_view_keeps_bullets_as_units():
    units = zh.prose_view("- 其一，糊名。\n- 其二，謄錄。\n\n結論如下。")
    assert len(units) == 3


def test_short_punctuationless_block_is_a_heading():
    assert zh.prose_view("宋代科舉制度\n\n正文第一句。") == ["正文第一句。"]


# ------------------------------------------------------------------ punctuation
def test_punctuation_stats_counts_and_ratio():
    stats = zh.punctuation_stats("科舉，取士。科舉，取士，凡三十年。")
    assert stats["full"] == 5          # three ， and two 。
    assert stats["comma_ratio"] == pytest.approx(3 / 2)
    assert stats["per_1000"] > 0


def test_width_mix_detects_half_width_next_to_hanzi():
    assert zh.width_mix("你好,世界。") == 1.0
    assert zh.width_mix("你好，世界。") == 0.0


def test_emdash_count():
    assert zh.emdash_count("此乃——強調……也。") == 2


def test_normalize_width_full_width_digits():
    assert zh.normalize_width("共５０％") == "共50%"


def test_book_title_regex():
    assert zh.BOOK_TITLE_RE.findall("見《國史大綱》新版。") == ["《國史大綱》"]


# ------------------------------------------------------------------ lexicons
def test_load_json_returns_none_when_absent():
    assert zh.load_json("definitely_missing_zh.json") is None


def test_spoken_markers_missing_data_is_empty():
    if os.path.isfile(os.path.join(ROOT, "data", "spoken_zh.json")):
        pytest.skip("data installed; covered by integration tests")
    assert zh.spoken_markers() == ([], [])


def test_simplified_ratio_is_a_float():
    assert isinstance(zh.simplified_ratio("國家与人民"), float)


def test_simplified_ratio_detects_simplified_chars_when_list_present():
    if not os.path.isfile(os.path.join(ROOT, "data", "simplified_chars.txt")):
        pytest.skip("simplified list not installed yet")
    assert zh.simplified_ratio("国家与体") > 0.0
    assert zh.simplified_ratio("國家與體") == 0.0
