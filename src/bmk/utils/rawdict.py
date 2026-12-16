"""
This file is part of bmk.

bmk is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License as published by the Free Software Foundation,
either version 3 of the License, or (at your option) any later version.

bmk is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with bmk.
If not, see <https://www.gnu.org/licenses/>.
"""

from typing import TYPE_CHECKING, Literal, cast, overload

from ..pdf_types import Word

if TYPE_CHECKING:
    import re
    from collections.abc import Sequence

    import pymupdf

    from ..pdf_types import (
        BBox,
        BlockTuple,
        ExtractedText,
        PageDict,
        RawChar,
        RawDict,
        RawSpan,
        RawTextBlock,
        TextExtractKind,
    )

__all__ = [
    "Word",
    "block_idx_by_regex",
    "block_idx_by_text",
    "compute_substring_bounding_box",
    "extract_span_text",
    "extract_text_blocks",
    "find_numbers_next_to_text",
    "get_page_text",
    "line_idx_by_text",
    "search_rects",
]


def extract_text_blocks(raw_dict: RawDict) -> list[RawTextBlock]:
    return [block for block in raw_dict["blocks"] if block["type"] == 0]


def search_rects(
    page: pymupdf.Page,
    text: str,
    *,
    clip: pymupdf.Rect | None = None,
) -> list[pymupdf.Rect]:
    return cast("list[pymupdf.Rect]", page.search_for(text, clip=clip))


@overload
def get_page_text(page: pymupdf.Page, kind: Literal[TextExtractKind.TEXT]) -> str: ...


@overload
def get_page_text(
    page: pymupdf.Page, kind: Literal[TextExtractKind.BLOCKS]
) -> list[BlockTuple]: ...


@overload
def get_page_text(
    page: pymupdf.Page, kind: Literal[TextExtractKind.WORDS]
) -> list[Word]: ...


@overload
def get_page_text(
    page: pymupdf.Page, kind: Literal[TextExtractKind.DICT]
) -> PageDict: ...


@overload
def get_page_text(
    page: pymupdf.Page, kind: Literal[TextExtractKind.RAWDICT]
) -> RawDict: ...


def get_page_text(page: pymupdf.Page, kind: TextExtractKind) -> ExtractedText:
    return cast("ExtractedText", page.get_text(option=kind))


def extract_span_text(span: RawSpan) -> str:
    return "".join(char["c"] for char in span["chars"])


def compute_substring_bounding_box(span_chars: Sequence[RawChar]) -> BBox:
    x0: float = min(c["bbox"][0] for c in span_chars)
    y0: float = min(c["bbox"][1] for c in span_chars)
    x1: float = max(c["bbox"][2] for c in span_chars)
    y1: float = max(c["bbox"][3] for c in span_chars)

    return (x0, y0, x1, y1)


def block_idx_by_text(page_text: Sequence[RawTextBlock], substr: str) -> int:
    return next(
        (
            i
            for i, block in enumerate(page_text)
            if any(
                substr in extract_span_text(span)
                for line in block["lines"]
                for span in line["spans"]
            )
        ),
        -1,
    )


def line_idx_by_text(block: RawTextBlock, substr: str) -> int:
    return next(
        (
            i
            for i, line in enumerate(block["lines"])
            if any(substr in extract_span_text(span) for span in line["spans"])
        ),
        -1,
    )


def block_idx_by_regex(
    page_text: Sequence[RawTextBlock], regex: re.Pattern[str]
) -> int:
    return next(
        (
            i
            for i, block in enumerate(page_text)
            if any(
                regex.search(extract_span_text(span))
                for line in block["lines"]
                for span in line["spans"]
            )
        ),
        -1,
    )


def find_numbers_next_to_text(
    page: pymupdf.Page,
    label_text: str,
    page_text: Sequence[Word],
    regex: re.Pattern[str] | None = None,
) -> list[Word] | None:
    """Function returns with a list of words within the same line of the provided text or None if there cannot be found any.
    Also supports a positional argument called regex to apply to the contents of such words, if none is provided it defaults
    to returning all that can be found within the same line.

    Note: Important caveat is that the returned list cannot be empty,
    it will either be a list with at least a single element, or None."""
    label_rects = search_rects(page, label_text)
    if not label_rects:
        return None

    label_rect = label_rects[0]
    y_min = label_rect.y0 - 2
    y_max = label_rect.y1 + 2
    x_start = label_rect.x1

    words_in_line: list[Word] = []

    for word in page_text:
        w_x0, w_y0, _, w_y1 = word[:4]
        w_y_center: float = float(w_y0 + w_y1) / 2.0

        if (y_min <= w_y_center <= y_max) and (w_x0 >= x_start):
            words_in_line.append(word)

    if not words_in_line:
        return None

    words_in_line.sort(key=lambda w: w[0])

    if regex is None:
        return words_in_line

    fitting_words_in_line = [
        word_data for word_data in words_in_line if regex.match(word_data[4])
    ]
    return fitting_words_in_line or None
