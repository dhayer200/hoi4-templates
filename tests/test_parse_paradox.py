"""Tests for the generic Paradox text parser."""

from __future__ import annotations

from hoi4_templates.parse.paradox import Block, parse


def test_simple_pair() -> None:
    b = parse("key = value")
    assert b.items == [("key", "value")]


def test_int_and_float_coercion() -> None:
    b = parse("a = 5\nb = 3.14\nc = -2")
    assert b.get("a") == 5
    assert b.get("b") == 3.14
    assert b.get("c") == -2


def test_yes_no_to_bool() -> None:
    b = parse("active = yes\ndisabled = no")
    assert b.get("active") is True
    assert b.get("disabled") is False


def test_quoted_string_strips_quotes() -> None:
    b = parse('label = "Infantry Battalion"')
    assert b.get("label") == "Infantry Battalion"


def test_comments_are_skipped() -> None:
    text = """
    # leading comment
    key = value  # trailing comment
    # another
    other = 1
    """
    b = parse(text)
    assert b.get("key") == "value"
    assert b.get("other") == 1


def test_nested_block() -> None:
    b = parse("outer = { inner = 7 }")
    inner = b.get("outer")
    assert isinstance(inner, Block)
    assert inner.get("inner") == 7


def test_list_of_bare_values() -> None:
    b = parse("colors = { 255 128 0 }")
    assert b.get("colors") == [255, 128, 0]


def test_list_of_identifiers() -> None:
    b = parse("categories = { category_a category_b category_c }")
    assert b.get("categories") == ["category_a", "category_b", "category_c"]


def test_empty_block() -> None:
    b = parse("nothing = {}")
    inner = b.get("nothing")
    assert isinstance(inner, Block)
    assert inner.items == []


def test_repeated_keys_preserved() -> None:
    b = parse("x = 1\nx = 2\nx = 3")
    assert b.get_all("x") == [1, 2, 3]
    assert b.get("x") == 1


def test_deeply_nested() -> None:
    b = parse("a = { b = { c = { d = 42 } } }")
    a = b.get("a")
    assert isinstance(a, Block)
    bb = a.get("b")
    assert isinstance(bb, Block)
    cc = bb.get("c")
    assert isinstance(cc, Block)
    assert cc.get("d") == 42


def test_mixed_block_with_list_inside() -> None:
    text = """
    sub = {
        name = thing
        tags = { a b c }
        score = 0.5
    }
    """
    b = parse(text)
    sub = b.get("sub")
    assert isinstance(sub, Block)
    assert sub.get("name") == "thing"
    assert sub.get("tags") == ["a", "b", "c"]
    assert sub.get("score") == 0.5
