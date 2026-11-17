"""Tests for the caption parser. Each test names the acceptance criterion it proves."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from core.parser import parse_srt

VALID_SRT = """1
00:00:01,000 --> 00:00:03,500
Welcome to this week's lecture.

2
00:00:03,600 --> 00:00:06,000
Today we're looking at
accessibility.
"""

# Line 14 holds a broken timestamp (no milliseconds); the other four captions are fine.
BROKEN_SRT = """1
00:00:01,000 --> 00:00:02,000
One

2
00:00:03,000 --> 00:00:04,000
Two

3
00:00:05,000 --> 00:00:06,000
Three

4
00:00:07 --> 00:00:08
Four

5
00:00:09,000 --> 00:00:10,000
Five
"""


def messages(result):
    return [str(error) for error in result.errors]


# US-05: read SRT files


def test_reads_start_end_and_text_of_each_caption():  # US-05 AC1
    result = parse_srt(VALID_SRT)

    assert result.errors == []
    first, second = result.captions
    assert (first.start_ms, first.end_ms) == (1000, 3500)
    assert first.lines == ("Welcome to this week's lecture.",)
    assert (second.start_ms, second.end_ms) == (3600, 6000)
    assert second.lines == ("Today we're looking at", "accessibility.")


def test_reads_all_120_captions():  # US-05 AC1
    blocks = []
    for i in range(1, 121):
        stamp = f"00:{i // 60:02d}:{i % 60:02d}"  # 00:00:01, 00:00:02 ... 00:02:00
        blocks.append(f"{i}\n{stamp},000 --> {stamp},500\nCaption {i}\n")
    result = parse_srt("\n".join(blocks))

    assert result.errors == []
    assert len(result.captions) == 120
    assert result.captions[-1].lines == ("Caption 120",)


def test_handles_windows_line_endings_and_byte_order_mark():  # US-05 AC3
    result = parse_srt("\ufeff" + VALID_SRT.replace("\n", "\r\n"))

    assert result.errors == []
    assert len(result.captions) == 2


# US-06: line numbers for broken entries


def test_unreadable_timestamp_is_reported_with_its_line_number():  # US-06 AC1
    result = parse_srt(BROKEN_SRT)

    assert messages(result) == ["Line 14: timestamp not recognised"]


def test_other_captions_still_load_when_one_is_broken():  # US-06 AC1
    result = parse_srt(BROKEN_SRT)

    assert [caption.lines for caption in result.captions] == [
        ("One",),
        ("Two",),
        ("Three",),
        ("Five",),
    ]


def test_end_time_before_start_time_is_reported():  # US-06 AC2
    result = parse_srt("1\n00:00:05,000 --> 00:00:04,000\nBackwards\n")

    assert messages(result) == ["Line 2: end time is before start time"]
    assert result.captions == []


@pytest.mark.parametrize("text", ["", "\n\n   \n", "\ufeff"])
def test_empty_file_has_no_captions(text):  # US-06 AC3
    assert messages(parse_srt(text)) == ["This file has no captions"]


# NFR-03: never crash on a malformed file


@given(st.text())
def test_never_crashes_on_any_text(text):  # NFR-03 (property-based)
    result = parse_srt(text)

    assert isinstance(result.captions, list)
    assert isinstance(result.errors, list)