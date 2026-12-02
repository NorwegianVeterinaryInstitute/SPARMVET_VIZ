"""D-0865 (words PROVISIONAL): an empty text is not counted as missing, and the dialog says so with the recipe's words."""
import polars as pl

from utils.missing_values import count_empty_text, dialog_lines, empty_text_sentence, column_missing_words


RAW = {
    "data_schemas": {
        "A": {"null_values": ["NA", "-"], "input_fields": {"x": {}, "o": {"null_values": ["?"]}}},
        "B": {"null_values": ["n/a"], "input_fields": {"y": {}}},
        "C": {"null_values": [], "input_fields": {"z": {}}},
    },
    "metadata_schema": {"null_values": ["NA"], "input_fields": {"x": {}}},
}


def test_words_are_those_of_the_table_the_column_comes_from():
    assert column_missing_words(RAW, "y") == ["n/a"]
    assert column_missing_words(RAW, "z") == []
    assert column_missing_words(RAW, "o") == ["?"]  # the field's own words win, as in the ingestion


def test_unknown_when_no_single_answer():
    assert column_missing_words(RAW, "x") is None  # two tables declare x with different words
    assert column_missing_words(RAW, "computed") is None
    assert column_missing_words(None, "y") is None
    assert column_missing_words({"data_schemas": {"A": {"input_fields": {"x": {}}}}}, "x") is None


def test_dialog_names_only_the_words_of_the_columns_table():
    df = pl.DataFrame({"y": ["a", ""], "z": ["a", ""]})
    ly = dialog_lines(df, "y", "eq", "remove", column_missing_words(RAW, "y")).lines
    assert any("only 'n/a' count" in x and "'NA'" not in x for x in ly)
    lz = dialog_lines(df, "z", "eq", "remove", column_missing_words(RAW, "z")).lines
    assert any("Treated as text" in x and "only" not in x for x in lz)
    lu = dialog_lines(df, "z", "eq", "remove", None, words_unknown=True).lines
    assert any(x.endswith("not counted as missing.") for x in lu)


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
