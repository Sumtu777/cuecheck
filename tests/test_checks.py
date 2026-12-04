from core.checks import ERROR, check_line_count
from core.parser import parse_srt

TWO_LINES = """1
00:00:01,000 --> 00:00:04,000
First line
Second line
"""
THREE_LINES = """1
00:00:01,000 --> 00:00:04,000
First line
Second line
Third line
"""
MIXED = """1
00:00:01,000 --> 00:00:04,000
First line
Second line

2
00:00:05,000 --> 00:00:08,000
First line
Second line
Third line
"""

# Caption 1 has three lines (too many); caption 2 has two (fine).
MIXED_BAD_FIRST = """1
00:00:01,000 --> 00:00:04,000
First line
Second line
Third line

2
00:00:05,000 --> 00:00:08,000
First line
Second line
"""



def test_three_lines_are_flagged():
    captions = parse_srt(THREE_LINES).captions

    issues = check_line_count(captions)

    assert len(issues) == 1
    assert issues[0].message == "3 lines (limit 2)"
    assert issues[0].caption_number == 1
    assert issues[0].start_ms == 1000
    assert issues[0].severity == ERROR
    
def test_two_lines_are_not_flagged():  # US-09 AC2
     captions = parse_srt(TWO_LINES).captions
     assert check_line_count(captions) == []

def test_only_the_caption_with_too_many_lines_is_flagged():
     captions = parse_srt(MIXED).captions

     issues = check_line_count(captions)

     assert [issue.caption_number for issue in issues] == [2]

def test_the_limit_can_be_changed():
    captions = parse_srt(TWO_LINES).captions

    issues = check_line_count(captions, max_lines=1)

    assert [issue.message for issue in issues] == ["2 lines (limit 1)"]

    # Regression tests: the bug where only the last caption was checked


def test_caption_with_too_many_lines_is_flagged_even_when_it_is_not_last():  # US-09 AC1
    captions = parse_srt(MIXED_BAD_FIRST).captions

    issues = check_line_count(captions)

    assert [issue.caption_number for issue in issues] == [1]


def test_no_captions_gives_no_issues():  # NFR-03: never crash
    assert check_line_count([]) == []
