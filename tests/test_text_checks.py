"""
Tests for the reading-speed (US-07) and line-length (US-08) checks.

"""

from core.checks import ERROR, WARNING, check_line_length, check_reading_speed
from core.parser import parse_srt


def captions_from(*lines, end="00:00:03,000"):
    """One caption shown from 1 second to `end` (2 seconds by default), with these lines."""
    srt = "1\n00:00:01,000 --> " + end + "\n" + "\n".join(lines) + "\n"
    return parse_srt(srt).captions


# US-07: reading speed


def test_51_characters_in_2_seconds_is_too_fast():  # US-07 AC1
    issues = check_reading_speed(captions_from("a" * 25, "b" * 26))  # 51 characters

    assert len(issues) == 1
    assert issues[0].message == "Too fast to read: 25.5 characters per second (limit 17)"
    assert issues[0].severity == WARNING


def test_34_characters_in_2_seconds_is_not_flagged():  # US-07 AC2 (exactly the limit)
    assert check_reading_speed(captions_from("a" * 34)) == []


def test_line_breaks_are_not_counted():  # rule profile: "not line breaks"
    # 17 + 17 = 34 characters. Counting the line break would make it 35: too fast.
    assert check_reading_speed(captions_from("a" * 17, "b" * 17)) == []


def test_spaces_are_counted():  # rule profile: "counting spaces"
    issues = check_reading_speed(captions_from("a" * 17 + " " + "b" * 17))  # 35 with the space

    assert issues[0].message == "Too fast to read: 17.5 characters per second (limit 17)"


def test_caption_with_no_time_on_screen_does_not_crash():  # NFR-03: never crash
    assert check_reading_speed(captions_from("Hello", end="00:00:01,000")) == []


# US-08: line length


def test_second_line_of_43_characters_is_flagged():  # US-08 AC1
    issues = check_line_length(captions_from("A short first line", "c" * 43))

    assert len(issues) == 1
    assert issues[0].message == "Line 2 is 43 characters (limit 42)"
    assert issues[0].severity == ERROR


def test_line_of_exactly_42_characters_is_not_flagged():  # US-08 AC2
    assert check_line_length(captions_from("c" * 42)) == []


def test_every_long_line_is_flagged():  # US-08 AC1
    issues = check_line_length(captions_from("c" * 50, "d" * 45))

    assert [issue.message for issue in issues] == [
        "Line 1 is 50 characters (limit 42)",
        "Line 2 is 45 characters (limit 42)",
    ]