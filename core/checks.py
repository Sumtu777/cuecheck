from dataclasses import dataclass

from core.parser import Caption

ERROR = "error"
WARNING = "warning"

MAX_LINES = 2
@dataclass(frozen=True)
class Issue:
    """One problem in one caption."""

    caption_number: int
    start_ms: int
    severity: str
    message: str

def check_line_count(captions: list[Caption], max_lines: int = MAX_LINES) -> list[Issue]:
    """Flag captions that have more lines than the limit (US-09)."""

    issues = []
    for caption in captions:
        line_count = len(caption.lines)
    if line_count > max_lines:
            issues.append(
                Issue(
                    caption_number=caption.number,
                    start_ms=caption.start_ms,
                    severity=ERROR,
                    message=f"{line_count} lines (limit {max_lines})",
                )
            )
    return issues



MAX_CHARS_PER_SECOND = 17  # default rule profile: reading speed
MAX_LINE_LENGTH = 42  # default rule profile: characters per line


def check_reading_speed(
    captions: list[Caption], max_cps: int = MAX_CHARS_PER_SECOND
) -> list[Issue]:
    """Flag captions with too much text for the time they are on screen (US-07).

    Spaces count as characters; line breaks don't.
    """
    issues = []
    for caption in captions:
        duration = caption.end_ms - caption.start_ms
        if duration <= 0:
            continue  # no time to read at all; the display-time check already flags it
        characters = len("".join(caption.lines))  # joining the lines leaves out the line breaks
        # characters / seconds > limit is the same as characters * 1000 > limit * milliseconds,
        # and comparing whole numbers avoids dividing (no rounding errors, no dividing by zero).
        if characters * 1000 > max_cps * duration:
            cps = characters * 1000 / duration
            issues.append(
                Issue(
                    caption_number=caption.number,
                    start_ms=caption.start_ms,
                    severity=WARNING,
                    message=f"Too fast to read: {cps:.1f} characters per second (limit {max_cps})",
                )
            )
    return issues


def check_line_length(captions: list[Caption], max_length: int = MAX_LINE_LENGTH) -> list[Issue]:
    """Flag every line that is longer than the limit (US-08)."""
    issues = []
    for caption in captions:
        for line_number, line in enumerate(caption.lines, start=1):
            length = len(line)
            if length > max_length:
                issues.append(
                    Issue(
                        caption_number=caption.number,
                        start_ms=caption.start_ms,
                        severity=ERROR,
                        message=f"Line {line_number} is {length} characters (limit {max_length})",
                    )
                )
    return issues