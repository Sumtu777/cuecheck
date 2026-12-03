"""
Tests for running every check together (US-12) 
and for showing times like SRT

"""

from hypothesis import given
from hypothesis import strategies as st

from core.checks import ERROR, WARNING, run_all_checks
from core.parser import format_timestamp, parse_srt, to_ms

# Caption 1 is too fast to read (a warning at 1 s). Caption 2 has a line too long (an error
# at 4 s). Captions 3 and 4 overlap (errors at 8 s and 8.5 s).
TOO_FAST = "1\n00:00:01,000 --> 00:00:03,000\n" + "a" * 25 + "\n" + "b" * 26 + "\n"
TOO_LONG = "2\n00:00:04,000 --> 00:00:07,000\n" + "c" * 45 + "\n"
OVERLAP_A = "3\n00:00:08,000 --> 00:00:09,000\nHello\n"
OVERLAP_B = "4\n00:00:08,500 --> 00:00:10,000\nHello\n"
SRT = "\n".join([TOO_FAST, TOO_LONG, OVERLAP_A, OVERLAP_B])


def test_errors_first_then_warnings_each_in_time_order():  # US-12 AC2
    issues = run_all_checks(parse_srt(SRT).captions)

    assert [(issue.severity, issue.start_ms) for issue in issues] == [
        (ERROR, 4000),
        (ERROR, 8000),
        (ERROR, 8500),
        (WARNING, 1000),
    ]


def test_clean_captions_have_no_problems():  # US-12 AC3
    clean = "1\n00:00:01,000 --> 00:00:03,000\nHello there\n"

    assert run_all_checks(parse_srt(clean).captions) == []


def test_times_are_shown_like_srt():  # US-12 AC1 (start time)
    assert format_timestamp(7200) == "00:00:07,200"
    assert format_timestamp(3_723_456) == "01:02:03,456"


@given(st.integers(min_value=0, max_value=99 * 3_600_000 - 1))
def test_showing_a_time_then_reading_it_back_gives_the_same_time(ms):  # property-based
    assert to_ms(format_timestamp(ms)) == ms