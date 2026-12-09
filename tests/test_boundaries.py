"""
Boundary tests for the caption checks: one test just past each limit.
The tests for US-07 to US-11 already check that a caption exactly at a limit
is not flagged.
These check the other side: one step past the limit is flagged.
"""
from core.checks import ERROR, WARNING, check_display_time, check_neighbours, check_reading_speed
from core.parser import parse_srt


def captions(srt):
    """Read caption file text and return its captions."""
    return parse_srt(srt).captions


def test_832_ms_is_too_brief():  # US-10 AC1, 1 ms under the 833 ms minimum
    issues = check_display_time(captions("1\n00:00:01,000 --> 00:00:01,832\nHello\n"))
    assert len(issues) == 1
    assert issues[0].message == "On screen too briefly: 0.832 s (minimum 0.833 s)"
    assert issues[0].severity == ERROR


def test_7001_ms_is_too_long():  # US-10 AC3, 1 ms over the 7 s maximum
    issues = check_display_time(captions("1\n00:00:01,000 --> 00:00:08,001\nHello\n"))
    assert len(issues) == 1
    assert issues[0].message == "On screen too long: 7.001 s (maximum 7 s)"
    assert issues[0].severity == WARNING


def test_gap_of_79_ms_is_flagged():  # US-11 AC3, 1 ms under the 80 ms minimum
    srt = "1\n00:00:01,000 --> 00:00:02,000\nHi\n\n2\n00:00:02,079 --> 00:00:03,000\nHi\n"
    issues = check_neighbours(captions(srt))
    assert len(issues) == 1
    assert issues[0].message == "Gap of 79 ms (minimum 80 ms)"


def test_touching_captions_do_not_overlap():  # US-11 AC1: ending exactly when the next starts
    srt = "1\n00:00:01,000 --> 00:00:02,000\nHi\n\n2\n00:00:02,000 --> 00:00:03,000\nHi\n"
    issues = check_neighbours(captions(srt))
    assert [issue.message for issue in issues] == ["Gap of 0 ms (minimum 80 ms)"]


def test_just_over_17_characters_per_second_is_flagged():  # US-07 AC1
    # 34 characters in 1.999 s is 17.008 characters per second: just over the limit.
    srt = "1\n00:00:01,000 --> 00:00:02,999\n" + "a" * 34 + "\n"
    issues = check_reading_speed(captions(srt))
    assert len(issues) == 1
    # The message rounds to one decimal place, so it says 17.0 although the speed is over 17.
    assert issues[0].message == "Too fast to read: 17.0 characters per second (limit 17)"