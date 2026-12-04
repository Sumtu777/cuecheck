"""
Tests for the display-time check (US-10). Each test names the acceptance criterion it proves.
"""

from core.checks import ERROR, WARNING, check_display_time
from core.parser import parse_srt

# Each caption starts at 1 second; its end time sets how long it stays on screen.
HALF_A_SECOND = "1\n00:00:01,000 --> 00:00:01,500\nHello\n"  # 500 ms
EXACTLY_833_MS = "1\n00:00:01,000 --> 00:00:01,833\nHello\n"  # 833 ms
SEVEN_AND_A_HALF_SECONDS = "1\n00:00:01,000 --> 00:00:08,500\nHello\n"  # 7500 ms
EXACTLY_7_SECONDS = "1\n00:00:01,000 --> 00:00:08,000\nHello\n"  # 7000 ms


def issues_for(srt):
    """Read the caption file text, then run the display-time check on it."""
    return check_display_time(parse_srt(srt).captions)


def test_half_a_second_is_too_brief():  # US-10 AC1
    issues = issues_for(HALF_A_SECOND)

    assert len(issues) == 1
    assert issues[0].message == "On screen too briefly: 0.5 s (minimum 0.833 s)"
    assert issues[0].severity == ERROR


def test_exactly_833_ms_is_not_flagged():  # US-10 AC2
    assert issues_for(EXACTLY_833_MS) == []


def test_seven_and_a_half_seconds_is_too_long():  # US-10 AC3
    issues = issues_for(SEVEN_AND_A_HALF_SECONDS)

    assert len(issues) == 1
    assert issues[0].message == "On screen too long: 7.5 s (maximum 7 s)"
    assert issues[0].severity == WARNING


def test_exactly_7_seconds_is_not_flagged():  # US-10 AC3 (the boundary)
    assert issues_for(EXACTLY_7_SECONDS) == []