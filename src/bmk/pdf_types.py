"""
This file is part of bmk.

bmk is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License as published by the Free Software Foundation,
either version 3 of the License, or (at your option) any later version.

bmk is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with
bmk. If not, see <https://www.gnu.org/licenses/>.
"""

from enum import StrEnum
from typing import Literal, NotRequired, TypedDict

__all__ = [
    "BBox",
    "BlockTuple",
    "ColorRGB",
    "DictBlock",
    "DictLine",
    "DictSpan",
    "DictTextBlock",
    "ExtractedText",
    "MatrixTuple",
    "PageDict",
    "Point",
    "RawBlock",
    "RawChar",
    "RawDict",
    "RawImageBlock",
    "RawLine",
    "RawSpan",
    "RawTextBlock",
    "TextExtractKind",
    "Word",
]


class TextExtractKind(StrEnum):
    """pymupdf.Page.get_text() `option` paraméterét szabja meg."""

    TEXT = "text"
    BLOCKS = "blocks"
    DICT = "dict"
    RAWDICT = "rawdict"
    WORDS = "words"


type ColorRGB = tuple[float, float, float]
type Point = tuple[float, float]
type BBox = tuple[float, float, float, float]
type MatrixTuple = tuple[float, float, float, float, float, float]
type Word = tuple[float, float, float, float, str, int, int, int]
type BlockTuple = tuple[float, float, float, float, str, int, int]


class RawChar(TypedDict):
    origin: Point
    bbox: BBox
    c: str
    synthetic: NotRequired[bool]


class RawSpan(TypedDict):
    size: float
    flags: int
    bidi: int
    char_flags: int
    font: str
    color: int
    alpha: int
    ascender: float
    descender: float
    chars: list[RawChar]
    origin: Point
    bbox: BBox


class RawLine(TypedDict):
    spans: list[RawSpan]
    wmode: int
    dir: Point
    bbox: BBox


class RawTextBlock(TypedDict):
    type: Literal[0]
    number: int
    flags: NotRequired[int]
    bbox: BBox
    lines: list[RawLine]


class RawImageBlock(TypedDict):
    type: Literal[1]
    number: int
    bbox: BBox
    width: int
    height: int
    ext: str
    colorspace: int
    xres: int
    yres: int
    bpc: int
    transform: MatrixTuple
    size: int
    image: bytes
    mask: bytes | None


type RawBlock = RawTextBlock | RawImageBlock


class RawDict(TypedDict):
    width: float
    height: float
    blocks: list[RawBlock]


class DictSpan(TypedDict):
    size: float
    flags: int
    bidi: int
    char_flags: int
    font: str
    color: int
    alpha: int
    ascender: float
    descender: float
    text: str
    origin: Point
    bbox: BBox


class DictLine(TypedDict):
    spans: list[DictSpan]
    wmode: int
    dir: Point
    bbox: BBox


class DictTextBlock(TypedDict):
    type: Literal[0]
    number: int
    flags: NotRequired[int]
    bbox: BBox
    lines: list[DictLine]


type DictBlock = DictTextBlock | RawImageBlock


class PageDict(TypedDict):
    width: float
    height: float
    blocks: list[DictBlock]


type ExtractedText = str | list[BlockTuple] | list[Word] | PageDict | RawDict
