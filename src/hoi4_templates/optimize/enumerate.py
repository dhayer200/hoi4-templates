"""Enumerate feasible division templates within combat-width and battalion budgets.

For a given pool of line battalion types and a target combat width, we yield
every multiset of battalions whose total combat width sits in a tolerance
band around the target and whose total battalion count is at most the
HOI4 division-builder limit (25 line battalions).

The enumeration is recursive: at each step we pick how many battalions of
the next type to include, then recurse on the remaining types. We prune
aggressively against width and count budgets so the search stays tractable
even for width 80.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import replace

from hoi4_templates.combat.template import Template, TemplateLine
from hoi4_templates.parse.units import SubUnit

# HOI4 hard cap on line battalions per division.
MAX_LINE_BATTALIONS = 25

# TAOG 1.19 removed the hard 5-support cap. We still bound enumeration for
# tractability and model artillery vulnerability via objective shielding.
MAX_FRONTLINE_SUPPORT = 4
MAX_BACKLINE_SUPPORT = 8
# Legacy alias used by attach_supports in tests.
MAX_SUPPORT_COMPANIES = MAX_BACKLINE_SUPPORT


def enumerate_line_templates(
    line_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    width_target: float,
    width_tolerance: float = 2.0,
    max_battalions: int = MAX_LINE_BATTALIONS,
    max_per_type: Mapping[str, int] | None = None,
    min_per_type: Mapping[str, int] | None = None,
) -> Iterator[Template]:
    """Yield Templates whose combat_width is in [target - tol, target + tol].

    The pool is filtered to sub_units that exist in `sub_units` and have
    combat_width > 0 (line battalions). `max_per_type` lets the caller cap
    counts per battalion type (e.g. at most 5 artillery_brigade) and
    `min_per_type` requires at least N of a given type (e.g. min 4
    light_armor for an armor-led cell).

    Yielded templates have empty `support` (support enumeration is a
    separate step in `enumerate_supports`).
    """
    types: list[tuple[str, SubUnit]] = []
    for name in line_pool:
        su = sub_units.get(name)
        if su is None or su.combat_width <= 0:
            continue
        types.append((name, su))

    caps = dict(max_per_type or {})
    mins = dict(min_per_type or {})

    def recurse(
        index: int,
        remaining_width_low: float,
        remaining_width_high: float,
        remaining_battalions: int,
        chosen: list[TemplateLine],
    ) -> Iterator[list[TemplateLine]]:
        if remaining_width_low <= 0 <= remaining_width_high:
            yield list(chosen)
        if index >= len(types) or remaining_battalions <= 0:
            return
        name, su = types[index]
        cap = caps.get(name, max_battalions)
        max_count = min(
            cap,
            remaining_battalions,
            int(remaining_width_high // su.combat_width)
            if su.combat_width > 0
            else 0,
        )
        for count in range(0, max_count + 1):
            new_low = remaining_width_low - count * su.combat_width
            new_high = remaining_width_high - count * su.combat_width
            if new_high < 0:
                break
            new_chosen = chosen
            if count > 0:
                new_chosen = chosen + [TemplateLine(sub_unit=name, count=count)]
            yield from recurse(
                index + 1,
                new_low,
                new_high,
                remaining_battalions - count,
                new_chosen,
            )

    seen: set[tuple[tuple[str, int], ...]] = set()
    for line in recurse(
        index=0,
        remaining_width_low=width_target - width_tolerance,
        remaining_width_high=width_target + width_tolerance,
        remaining_battalions=max_battalions,
        chosen=[],
    ):
        if not line:
            continue
        if mins:
            counts = {entry.sub_unit: entry.count for entry in line}
            if any(counts.get(name, 0) < req for name, req in mins.items()):
                continue
        key = tuple(sorted((entry.sub_unit, entry.count) for entry in line))
        if key in seen:
            continue
        seen.add(key)
        yield Template(name="", line=list(line))


def attach_supports(
    template: Template,
    support_pool: Iterable[str],
    max_supports: int = MAX_SUPPORT_COMPANIES,
) -> Iterator[Template]:
    """Yield variants of `template` with every subset of the support pool
    of size <= max_supports. The empty subset is included.
    """
    pool = list(support_pool)
    n = len(pool)

    def subsets() -> Iterator[list[str]]:
        for mask in range(1 << n):
            chosen = [pool[i] for i in range(n) if mask & (1 << i)]
            if len(chosen) <= max_supports:
                yield chosen

    for subset in subsets():
        yield replace(template, support=subset)
