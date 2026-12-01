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