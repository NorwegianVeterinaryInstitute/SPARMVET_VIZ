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


def test_range_text():
    assert whole_column_range_text(2020.0, 2024.0) == ("2020", "2024")
    assert whole_column_range_text(2020.0, 2024.5) == ("2020.0", "2024.5")
    assert whole_column_range_text(0.5, 1.0) == ("0.5", "1.0")
