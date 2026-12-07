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



MIN_GAP_MS = 80  # default rule profile: at least 80 ms between captions (2 frames at 25 fps)


def issue_for(caption: Caption, severity: str, message: str) -> Issue:
    """Build an Issue for one caption."""
    return Issue(
        caption_number=caption.number,
        start_ms=caption.start_ms,
        severity=severity,
        message=message,
    )


def check_neighbours(captions: list[Caption], min_gap_ms: int = MIN_GAP_MS) -> list[Issue]:
    """Compare each caption with the one before it: order, overlaps and gaps (US-11)."""
    issues = []
    for i in range(1, len(captions)):
        previous = captions[i - 1]
        current = captions[i]
        if current.start_ms < previous.start_ms:
            message = f"Out of order: starts before caption {previous.number}"
            issues.append(issue_for(current, ERROR, message))
        elif current.start_ms < previous.end_ms:
            issues.append(issue_for(previous, ERROR, f"Overlaps caption {current.number}"))
            issues.append(issue_for(current, ERROR, f"Overlaps caption {previous.number}"))
        else:
            gap = current.start_ms - previous.end_ms
            if gap < min_gap_ms:
                message = f"Gap of {gap} ms (minimum {min_gap_ms} ms)"
                issues.append(issue_for(current, WARNING, message))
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



MIN_DISPLAY_MS = 833  # default rule profile: at least 5/6 of a second on screen
MAX_DISPLAY_MS = 7000  # and at most 7 seconds


def seconds(ms: int) -> str:
    """Show milliseconds as seconds without extra zeros: 500 -> "0.5", 7000 -> "7"."""
    return f"{ms / 1000:g}"


def check_display_time(
    captions: list[Caption], min_ms: int = MIN_DISPLAY_MS, max_ms: int = MAX_DISPLAY_MS
) -> list[Issue]:
    """Flag captions shown too briefly to read, or for so long they linger (US-10).

    Too brief is an error, because viewers can't read the caption at all.
    Too long is a warning: the caption can still be read, it just stays too long.
    """
    issues = []
    for caption in captions:
        duration = caption.end_ms - caption.start_ms
        if duration < min_ms:
            severity = ERROR
            message = f"On screen too briefly: {seconds(duration)} s (minimum {seconds(min_ms)} s)"
        elif duration > max_ms:
            severity = WARNING
            message = f"On screen too long: {seconds(duration)} s (maximum {seconds(max_ms)} s)"
        else:
            continue  # within the limits, so nothing to flag; move on to the next caption
        issues.append(
            Issue(
                caption_number=caption.number,
                start_ms=caption.start_ms,
                severity=severity,
                message=message,
            )
        )
    return issues

# US-12: every check together. Add check_display_time to this list once US-10 is merged.
ALL_CHECKS = [
    check_line_count,
    check_display_time,
    check_line_length,
    check_reading_speed,
    check_neighbours,
]


def problem_order(issue: Issue) -> tuple[int, int, int]:
    """Sort key: errors (0) before warnings (1), then earliest first."""
    severity_rank = 0 if issue.severity == ERROR else 1
    return (severity_rank, issue.start_ms, issue.caption_number)


def run_all_checks(captions: list[Caption]) -> list[Issue]:
    """Run every check and list the problems: errors first, then warnings, each in time order."""
    issues = []
    for check in ALL_CHECKS:
        issues.extend(check(captions))
    return sorted(issues, key=problem_order)