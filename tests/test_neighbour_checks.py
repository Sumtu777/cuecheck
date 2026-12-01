"""
Tests for the overlap, order and gap check (US-11).

"""

from core.checks import ERROR, WARNING, check_neighbours
from core.parser import parse_srt


def captions_at(*times):
    """
    Captions with these (start, end) times, in this order. 
    Each one just says "Hello".
    
    """
    blocks = []
    for number, (start, end) in enumerate(times, start=1):
        blocks.append(f"{number}\n00:00:{start} --> 00:00:{end}\nHello\n")
    return parse_srt("\n".join(blocks)).captions


def test_overlapping_captions_are_both_flagged():  # US-11 AC1
    # Caption 1 ends at 3 s, but caption 2 starts at 2.5 s.
    issues = check_neighbours(captions_at(("01,000", "03,000"), ("02,500", "04,000")))

    assert [(issue.caption_number, issue.message) for issue in issues] == [
        (1, "Overlaps caption 2"),
        (2, "Overlaps caption 1"),
    ]
    assert {issue.severity for issue in issues} == {ERROR}


def test_caption_that_starts_before_the_one_above_is_out_of_order():  # US-11 AC2
    # Caption 2 starts at 1 s, before caption 1 (5 s).
    issues = check_neighbours(captions_at(("05,000", "06,000"), ("01,000", "02,000")))

    assert len(issues) == 1
    assert issues[0].caption_number == 2
    assert issues[0].message == "Out of order: starts before caption 1"
    assert issues[0].severity == ERROR


def test_gap_of_40_ms_is_flagged_on_the_second_caption():  # US-11 AC3
    issues = check_neighbours(captions_at(("01,000", "02,000"), ("02,040", "03,000")))

    assert len(issues) == 1
    assert issues[0].caption_number == 2
    assert issues[0].message == "Gap of 40 ms (minimum 80 ms)"
    assert issues[0].severity == WARNING


def test_gap_of_exactly_80_ms_is_not_flagged():  # US-11 AC3 (the boundary)
    assert check_neighbours(captions_at(("01,000", "02,000"), ("02,080", "03,000"))) == []


def test_one_caption_or_none_has_nothing_to_compare():  # NFR-03: never crash
    assert check_neighbours(captions_at(("01,000", "02,000"))) == []
    assert check_neighbours([]) == []