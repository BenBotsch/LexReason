"""Tests of the metric for evidence spans."""

import pytest

from lexreason.spans import Span, SpanScore, locate, score


def span(start: int, end: int, *, version: str = "v1", address: str = "a") -> Span:
    return Span(version, address, start, end)


def test_long_hit_precision() -> None:
    """The example of the guide: 300 returned characters around 60 relevant ones."""
    result = score([span(0, 300)], [span(100, 160)])
    assert result.precision == pytest.approx(0.2)
    assert result.recall == 1
    assert result.f1 == pytest.approx(1 / 3)


def test_span_union() -> None:
    """Overlapping, repeated and adjacent intervals count every character once."""
    returned = [span(0, 6), span(4, 10), span(4, 10)]
    reference = [span(5, 10), span(10, 15), span(8, 12)]
    assert score(returned, reference) == SpanScore(precision=0.5, recall=0.5, f1=0.5)


def test_units_do_not_share_positions() -> None:
    result = score([span(0, 10), span(0, 10, address="b")], [span(0, 10, address="b")])
    assert result == SpanScore(precision=0.5, recall=1, f1=pytest.approx(2 / 3))


def test_missing_output() -> None:
    assert score([], [span(0, 5)]) == SpanScore(precision=None, recall=0, f1=0)


def test_output_without_evidence_has_a_defined_precision() -> None:
    assert score([span(5, 9)], [span(0, 5)]) == SpanScore(precision=0, recall=0, f1=0)


def test_wrong_version_no_overlap() -> None:
    result = score([span(0, 5, version="v2")], [span(0, 5, version="v1")])
    assert result == SpanScore(precision=0, recall=0, f1=0)


def test_empty_reference_is_refused() -> None:
    with pytest.raises(ValueError, match="no reference"):
        score([span(0, 5)], [])


@pytest.mark.parametrize("quote", ["Ja.", "aa", "fehlt", ""])
def test_ambiguous_quote_is_refused(quote: str) -> None:
    """The overlapping occurrences of `aa` in `aaa` count as two."""
    with pytest.raises(ValueError, match="exactly once"):
        locate("v1", "a", "Ja. Nein. Ja. aaa", quote)


def test_quote_is_counted_in_code_points() -> None:
    assert locate("v1", "a", "Für 😀 Gäste.", "Gäste") == span(6, 11)


@pytest.mark.parametrize(("start", "end"), [(3, 3), (4, 3), (-1, 3)])
def test_impossible_interval_is_refused(start: int, end: int) -> None:
    with pytest.raises(ValueError, match="empty or negative"):
        span(start, end)
