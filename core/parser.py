"""" Read caption files into objects (US-5, US-6)

"""
import re
from collections.abc import Iterator
from dataclasses import dataclass, field

# 00:00:01,000 --> 00:00:03,500 (SRT use a comma, a full stop is accepted too)

TIMING = re.compile(
    r"^\s*(?P<start>[0-9]{2}:[0-9]{2}:[0-9]{2}[,.][0-9]{3})"
    r"\s*-->\s*"
    r"(?P<end>[0-9]{2}:[0-9]{2}:[0-9]{2}[,.][0-9]{3})\s*$"
)

TIMESTAMP = re.compile(r"([0-9]{2}):([0-9]{2}):([0-9]{2})[,.]([0-9]{3})")

@dataclass(frozen=True)

class Caption:

    # 1, 2, 3, ... in the order the caption commes up in the file
    number: int 
    start_ms: int
    end_ms: int
    lines: tuple[str, ...]
    line_no: int  # line where this caption starts

@dataclass(frozen=True)
class ParseError:
    line_no: int | None # when whole file is the problem
    message: str

    def __str__(self) -> str:
        if self.line_no is None:
            return self.message

        return f"Line {self.line_no}: {self.message}"

@dataclass
class ParseResult:
    captions: list[Caption] = field (default_factory=list)
    errors: list[ParseError] = field(default_factory=list)


def to_ms(timestamp: str) -> int:
    ## Turn '01:02:03,456' into milliseconds

    match = TIMESTAMP.fullmatch(timestamp)
    hours, mintues, seconds, millis = (int(part) for part in match.groups())
    return ((hours*60 + mintues)* 60 + seconds)* 1000 + millis

def parse_srt(text: str) -> ParseResult:
    """" read SRT file
    broken captions raise errors
    rest still load (US-06)
    """
    result = ParseResult()
    lines = text.removeprefix("\ufeff").splitlines()

    if not any(line.strip() for line in lines):
        result.errors.append(ParseError(None, "This file has no captions"))
        return result

    for first_line_no, block in _blocks(lines):
        item = _parse_srt_block(block, first_line_no, number=len(result.captions)+1)
        if isinstance(item, Caption):
            result.captions.append(item)

        else:
            result.errors.append(item)

    return result

def _blocks(lines: list[str]) -> Iterator[tuple[int, list[str]]]:
    """
    group lines into blocks separated by blank lines
    with each block's first line number
    """
    block: list[str] = []
    first_line_no = 0

    for line_no, line in enumerate(lines, start= 1):
        if line.strip():
            if not block:
                first_line_no = line_no
            block.append(line)

        elif block:
            yield first_line_no, block
            block = []

    if block:
        yield first_line_no, block

def _parse_srt_block(block: list[str], first_line_no: int, number: int) -> Caption | ParseError:
    """one SRT block: an option number line, a timng line, then one or more text lines"""

    timing_index = 1 if block[0].strip().isdigit() else 0
    if timing_index >= len(block):
        return ParseError(first_line_no, "Timing line missing")

    timing_line_no = first_line_no + timing_index
    match = TIMING.match(block[timing_index])

    if match is None:
        return ParseError(timing_line_no, "timestamp not recognised")

    start_ms, end_ms = to_ms(match["start"]), to_ms(match["end"])

    if end_ms < start_ms:
        return ParseError(timing_line_no,"end time is before start time")

    text = tuple(line.strip() for line in block[timing_index +1 :])

    if not text:
        return ParseError( first_line_no, "caption has no text")

    return Caption(number, start_ms, end_ms, text, first_line_no) 
                



def format_timestamp(ms: int) -> str:
    """Turn milliseconds into an SRT time: 7200 -> '00:00:07,200'. The opposite of to_ms."""
    hours, rest = divmod(ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"