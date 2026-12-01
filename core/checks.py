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