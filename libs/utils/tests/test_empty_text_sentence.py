"""D-0865 (words PROVISIONAL): an empty text is not counted as missing, and the dialog says so with the recipe's words."""
import polars as pl

from utils.missing_values import count_empty_text, dialog_lines, empty_text_sentence, recipe_missing_words


def test_recipe_words_are_collected_once_in_order():
    raw = {"data_schemas": {"a": {"null_values": ["NA", "-"]}, "b": {"null_values": ["-", "n/a"]}},
           "metadata_schema": {"null_values": ["NA", "?"]}}
    assert recipe_missing_words(raw) == ["NA", "-", "n/a", "?"]
    assert recipe_missing_words({"data_schemas": {"a": {"null_values": []}}}) == []
    assert recipe_missing_words(None) == []


def test_count_empty_text_only_for_text_and_not_null():
    df = pl.DataFrame({"t": ["a", "", "", None], "n": [1, 2, 3, 4]})
    assert count_empty_text(df, "t") == 2
    assert count_empty_text(df, "n") == 0
    assert count_empty_text(df, "absent") == 0


def test_sentence_no_list_and_with_list_and_none():
    s = empty_text_sentence("t", 2, [])
    assert s.startswith("Empty t: 2 rows") and "not counted as missing" in s and s.endswith("Treated as text in this recipe.")
    w = empty_text_sentence("t", 1, ["NA"])
    assert "1 row" in w and "only 'NA' count as missing" in w
    assert empty_text_sentence("t", 0, []) is None


def test_dialog_lines_adds_the_sentence_only_when_words_are_given():
    df = pl.DataFrame({"t": ["a", ""]})
    assert not any("Empty t" in x for x in dialog_lines(df, "t", "eq", "remove").lines)
    assert any("Empty t" in x for x in dialog_lines(df, "t", "eq", "remove", []).lines)
    assert not any("Empty" in x for x in dialog_lines(pl.DataFrame({"t": ["a", None]}), "t", "eq", "remove", []).lines)
