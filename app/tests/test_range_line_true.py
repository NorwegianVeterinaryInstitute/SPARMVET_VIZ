"""The range line under the number boxes says only what the data says (D-0915; words PROVISIONAL)."""
import datetime
import polars as pl
import pytest

from app.modules.t3_audit_engine import number_widget_limits, range_line_text

NO_NUMBER = "No number in this column (all missing)."


def _line(values, dtype):
    return range_line_text(pl.DataFrame({"x": pl.Series(values, dtype=dtype)}).lazy(), "x")


@pytest.mark.parametrize("values,dtype", [
    ([None, None], pl.Float64), ([float("nan"), float("nan")], pl.Float64),
    ([], pl.Float64), ([None, None], pl.Int64), ([], pl.Int64),
])
def test_no_number_is_said_plainly(values, dtype):
    assert _line(values, dtype) == NO_NUMBER


@pytest.mark.parametrize("values,dtype,text", [
    ([5.0, 5.0], pl.Float64, "All values are 5."),
    ([3, 3], pl.Int64, "All values are 3."),
    ([2.5, 2.5], pl.Float64, "All values are 2.5."),
])
def test_one_distinct_value_is_not_a_range(values, dtype, text):
    assert _line(values, dtype) == text


def test_real_range_and_missing_counted():
    assert _line([None, 2.5, 7.0], pl.Float64) == "The column runs from 2.5 to 7.0. (1 missing, not counted)"
    assert _line([1, 9, 4], pl.Int64) == "The column runs from 1 to 9."
    assert "1 NaN" in _line([1.5, float("nan"), 3.5], pl.Float64)


def test_constant_with_missing_still_true():
    assert _line([4, None], pl.Int64).startswith("All values are 4.")


def test_widget_limits_never_narrower_and_never_invented():
    lf = pl.DataFrame({"x": [3.0, 3.0]}).lazy()
    assert number_widget_limits(lf, "x")[:2] == (3.0, 3.0)
    lf = pl.DataFrame({"x": pl.Series([None], dtype=pl.Float64)}).lazy()
    assert number_widget_limits(lf, "x")[:2] == (None, None)
    lf = pl.DataFrame({"x": [-2, 10]}).lazy()
    lo, hi, _ = number_widget_limits(lf, "x")
    assert lo <= -2 and hi >= 10


def test_handler_source_has_no_prefilled_value_or_widget_text():
    import inspect
    from app.handlers import filter_and_audit_handlers as h
    src = inspect.getsource(h)
    assert "value=col_min" not in src
    assert "col_max = col_min + 1" not in src
