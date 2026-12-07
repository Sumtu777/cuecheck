"""Write captions as WebVTT, the caption format browsers can show on a video (US-13)."""

from core.parser import Caption, format_timestamp


def vtt_timestamp(ms: int) -> str:
    """WebVTT uses a full stop where SRT uses a comma: 72000 -> '00:01:12.000'."""
    return format_timestamp(ms).replace(",", ".")


def to_webvtt(captions: list[Caption]) -> str:
    """Turn parsed captions into the text of a WebVTT file."""
    parts = ["WEBVTT"]
    for caption in captions:
        timing = f"{vtt_timestamp(caption.start_ms)} --> {vtt_timestamp(caption.end_ms)}"
        parts.append(f"{caption.number}\n{timing}\n" + "\n".join(caption.lines))
    return "\n\n".join(parts) + "\n"