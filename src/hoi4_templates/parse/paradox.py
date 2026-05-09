"""Generic Paradox text-format parser.

Handles the .txt files in HOI4's common/ tree: nested key = value blocks,
identifiers and numbers as bare tokens, RGB triples as lists, # comments,
yes/no booleans, quoted strings.

Grammar is small enough that a hand-rolled tokenizer plus recursive-descent
parser fits in one file. We intentionally do not implement scripted-effect
operators (<, >, <=, >=) since the data files we read use only `=`.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Union

Value = Union[str, int, float, bool, "Block", list["Value"]]


@dataclass
class Block:
    """Ordered list of (key, value) pairs.

    Paradox blocks can have repeated keys (e.g. multiple `categories = ...`)
    so a plain dict is not enough. We keep insertion order and allow duplicates.
    """

    items: list[tuple[str, Value]] = field(default_factory=list)

    def get(self, key: str) -> Value | None:
        for k, v in self.items:
            if k == key:
                return v
        return None

    def get_all(self, key: str) -> list[Value]:
        return [v for k, v in self.items if k == key]

    def keys(self) -> list[str]:
        return [k for k, _ in self.items]


_TOKEN_RE = re.compile(
    r"""
    \#[^\n]*               # comment (skipped during tokenization)
    | "(?:[^"\\]|\\.)*"    # quoted string
    | <=|>=|!=             # multi-char comparison operators
    | [{}=<>]              # single-char punctuation and comparison
    | [^\s{}=<>"#]+        # bare identifier or number
    """,
    re.VERBOSE,
)


# Operators we treat as "assigns a value to this key". Paradox uses < / > / <=
# / >= / != inside constraint blocks (e.g. `count < 2` in module_count_limit).
# We intentionally collapse all of them to plain assignment for now: consumers
# that care about constraint semantics can re-derive them by re-parsing those
# blocks at a higher level. For data extraction this is enough.
_ASSIGN_OPS = frozenset({"=", "<", ">", "<=", ">=", "!="})


def _tokenize(text: str) -> Iterator[str]:
    for match in _TOKEN_RE.finditer(text):
        tok = match.group(0)
        if tok.startswith("#"):
            continue
        yield tok


def _coerce(token: str) -> Value:
    if token.startswith('"') and token.endswith('"'):
        return token[1:-1]
    if token == "yes":
        return True
    if token == "no":
        return False
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        pass
    return token


class _Parser:
    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.i = 0

    def _peek(self) -> str | None:
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def _consume(self) -> str:
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def parse_top(self) -> Block:
        result = self._parse_until(terminator=None)
        assert isinstance(result, Block)
        return result

    def _parse_value(self) -> Value:
        tok = self._peek()
        if tok == "{":
            self._consume()
            return self._parse_until(terminator="}")
        return _coerce(self._consume())

    def _parse_until(self, terminator: str | None) -> Value:
        """Parse contents until terminator ('}' inside a block, None at EOF).

        Paradox blocks can mix `key = value` pairs with bare values. Examples:

            enable_equipments = {
                limit = { has_dlc = "By Blood Alone" }
                jet_fighter_equipment_2
            }

        We track whether everything in the block is bare. If so we return a
        plain list (`{ 1 2 3 }` style). Otherwise we return a Block, with bare
        items stored under an empty key so callers that walk `block.items`
        can still see them.
        """
        items: list[tuple[str, Value]] = []
        bare_only = True
        while True:
            tok = self._peek()
            if tok is None:
                if terminator is None:
                    break
                raise ValueError(f"unexpected EOF, expected {terminator!r}")
            if tok == terminator:
                self._consume()
                break
            if tok == "{":
                # Nested block as a bare value (rare, but legal).
                self._consume()
                items.append(("", self._parse_until("}")))
                continue
            nxt = (
                self.tokens[self.i + 1]
                if self.i + 1 < len(self.tokens)
                else None
            )
            if nxt in _ASSIGN_OPS:
                key = self._consume()
                self._consume()  # operator
                items.append((key, self._parse_value()))
                bare_only = False
            else:
                items.append(("", _coerce(self._consume())))

        if terminator is None:
            return Block(items)
        if not items:
            return Block(items)
        if bare_only:
            return [v for _, v in items]
        return Block(items)


def parse(text: str) -> Block:
    """Parse Paradox text into a Block tree."""
    return _Parser(list(_tokenize(text))).parse_top()


def parse_file(path: Path) -> Block:
    """Parse a Paradox text file (handles UTF-8 BOM)."""
    return parse(path.read_text(encoding="utf-8-sig"))
