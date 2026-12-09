"""Change one caption inside a caption file's text (US-14)."""

from core.parser import Caption, format_timestamp


def replace_caption(
    text: str, caption: Caption, start_ms: int, end_ms: int, lines: list[str]
) -> str:
    """The file text with one caption's times and lines changed. Everything else stays as it was."""
    all_lines = text.removeprefix("\ufeff").splitlines()
    first = caption.line_no - 1  # line_no counts from 1, lists count from 0
    last = first
    while last < len(all_lines) and all_lines[last].strip():
        last += 1  # the caption's block ends at the next blank line

    old_block = all_lines[first:last]
    number_line = [old_block[0]] if old_block[0].strip().isdigit() else []
    timing = f"{format_timestamp(start_ms)} --> {format_timestamp(end_ms)}"
    new_block = number_line + [timing] + lines
    return "\n".join(all_lines[:first] + new_block + all_lines[last:]) + "\n"