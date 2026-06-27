"""Tests for the role catalog."""

from __future__ import annotations

from hoi4_templates.optimize.roles import ROLES, roles_for_cell


def test_roles_have_unique_names() -> None:
    names = [r.name for r in ROLES]
    assert len(names) == len(set(names))


def test_space_marine_only_applies_to_rich_post_1940() -> None:
    cells_with_marine = []
    for era in ("pre_1940", "post_1940"):
        for wealth in ("poor", "middle", "rich"):
            applicable = {r.name for r in roles_for_cell(era, wealth)}
            if "space_marine" in applicable:
                cells_with_marine.append((era, wealth))
    assert cells_with_marine == [("post_1940", "rich")]


def test_every_cell_has_at_least_one_role() -> None:
    for era in ("pre_1940", "post_1940"):
        for wealth in ("poor", "middle", "rich"):
            roles = roles_for_cell(era, wealth)
            assert roles, (era, wealth)


def test_offensive_pool_has_armor() -> None:
    offensive = next(r for r in ROLES if r.name == "offensive")
    assert "light_armor" in offensive.line_pool
    assert "medium_armor" in offensive.line_pool


def test_space_marine_requires_heavy_armor() -> None:
    marine = next(r for r in ROLES if r.name == "space_marine")
    assert marine.min_per_type.get("heavy_armor", 0) >= 1


def test_army_hq_only_applies_to_rich_post_1940() -> None:
    cells_with_hq = []
    for era in ("pre_1940", "post_1940"):
        for wealth in ("poor", "middle", "rich"):
            applicable = {r.name for r in roles_for_cell(era, wealth)}
            if "army_hq" in applicable:
                cells_with_hq.append((era, wealth))
    assert cells_with_hq == [("post_1940", "rich")]


def test_offensive_pool_narrows_per_cell() -> None:
    """Offensive uses a smaller per-(era, wealth) pool to bound enumeration."""
    offensive = next(r for r in ROLES if r.name == "offensive")
    # Default pool has 10 entries; every per-cell override should be smaller
    # and should drop redundant armor classes.
    assert len(offensive.line_pool) >= 10
    for era in ("pre_1940", "post_1940"):
        for wealth in ("poor", "middle", "rich"):
            cell_pool = offensive.line_pool_for(era, wealth)
            assert len(cell_pool) <= 7, (era, wealth, cell_pool)
            # No cell mixes multiple armor classes (light / medium / modern).
            armor_classes = {
                n
                for n in cell_pool
                if n in ("light_armor", "medium_armor", "modern_armor")
            }
            assert len(armor_classes) <= 1, (era, wealth, armor_classes)
