"""D-0812: a decimal column whose values are all whole numbers is listed as whole numbers in the filter dialog; the stored value is unchanged."""
import polars as pl

from app.modules.t3_audit_engine import value_choices, whole_column_range_text


def test_whole_decimal_column_is_listed_without_point_zero_and_keeps_float_values():
    lf = pl.LazyFrame({"Year": [2024.0, 2023.0, None, 2024.0]})
    choices = value_choices(lf, "Year")
    assert list(choices) == ["2023", "2024"]
    assert choices["2024"] == 2024.0 and isinstance(choices["2024"], float)


def test_one_fraction_keeps_every_label_as_written():
    lf = pl.LazyFrame({"x": [1.0, 2.5, 3.0]})
    assert list(value_choices(lf, "x")) == ["1.0", "2.5", "3.0"]


def test_integer_column_unchanged_and_nan_does_not_count_as_a_value():
    assert list(value_choices(pl.LazyFrame({"n": [3, 1]}), "n")) == ["1", "3"]
    assert list(value_choices(pl.LazyFrame({"x": [1.0, float("nan"), 2.0]}), "x")) == ["1", "2"]


def test_range_text_follows_every_value_not_the_ends():
    whole = pl.LazyFrame({"x": [2020.0, 2024.0, None]})
    assert whole_column_range_text(whole, "x", 2020.0, 2024.0) == ("2020", "2024")
    mixed = pl.LazyFrame({"x": [2020.0, 2022.5, 2024.0]})
    assert whole_column_range_text(mixed, "x", 2020.0, 2024.0) == ("2020.0", "2024.0")
    assert list(value_choices(mixed, "x")) == ["2020.0", "2022.5", "2024.0"]


def test_range_text_empty_and_int_columns():
    empty = pl.LazyFrame({"x": pl.Series([None, None], dtype=pl.Float64)})
    assert whole_column_range_text(empty, "x", 0.0, 1.0) == ("0.0", "1.0")
    assert whole_column_range_text(pl.LazyFrame({"n": [1, 3]}), "n", 1, 3) == ("1", "3")


def test_handler_uses_the_column_aware_function():
    import inspect
    from app.handlers import filter_and_audit_handlers as h
    from app.modules import t3_audit_engine as e
    assert "range_line_text(lf, col)" in inspect.getsource(h)
    assert "whole_column_range_text(lf, column," in inspect.getsource(e.range_line_text)
