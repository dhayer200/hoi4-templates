"""Top-level 'optimize one cell' orchestrator.

Enumerates line skeletons, then greedily adds support companies layer-by-layer
(TAOG 1.19 frontline / regimental / backline). Greedy search keeps the full
matrix run tractable while still exploring the expanded 1.19 support space.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from copy import copy
from dataclasses import dataclass
from itertools import combinations

from hoi4_templates.combat.template import (
    Template,
    TemplateLine,
    TemplateStats,
    aggregate_stats,
    support_contribution,
)
from hoi4_templates.optimize.enumerate import (
    MAX_BACKLINE_SUPPORT,
    MAX_FRONTLINE_SUPPORT,
    enumerate_line_templates,
)
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit

MAX_TOTAL_SUPPORTS = 6


@dataclass
class CellResult:
    template: Template
    stats: TemplateStats
    score: float


def _apply_one_support(
    stats: TemplateStats,
    name: str,
    contrib: dict[str, float],
    *,
    layer: str,
) -> TemplateStats:
    out = copy(stats)
    out.soft_attack += contrib["soft_attack"]
    out.hard_attack += contrib["hard_attack"]
    out.ap_attack += contrib["ap_attack"]
    out.air_attack += contrib["air_attack"]
    out.breakthrough += contrib["breakthrough"]
    out.defense += contrib["defense"]
    out.manpower += int(contrib["manpower"])
    out.build_cost_ic += contrib["build_cost_ic"]
    if layer == "frontline":
        out.frontline_support_companies += 1
    elif layer == "regimental":
        out.regimental_support_companies += 1
    else:
        out.support_companies += 1
    return out


def _greedy_supports(
    base: TemplateStats,
    *,
    frontline_increments: list[tuple[str, dict[str, float]]],
    regimental_increments: list[tuple[str, dict[str, float]]],
    backline_increments: list[tuple[str, dict[str, float]]],
    objective: Callable[[TemplateStats], float],
    ic_cap: float,
    max_frontline: int,
    max_backline: int,
) -> tuple[TemplateStats, list[str], str | None, list[str], float]:
    stats = copy(base)
    fl: list[str] = []
    reg: str | None = None
    bl: list[str] = []
    score = objective(stats)
    used: set[str] = set()

    # Regimental slot: pick the best single option (or none) before greedy adds.
    for name, contrib in regimental_increments:
        trial = _apply_one_support(stats, name, contrib, layer="regimental")
        if trial.build_cost_ic > ic_cap:
            continue
        trial_score = objective(trial)
        if trial_score > score:
            stats, reg, score = trial, name, trial_score
            used.add(name)

    improved = True
    while improved and stats.total_support_companies < MAX_TOTAL_SUPPORTS:
        improved = False
        best_gain = 0.0
        best_choice: tuple[str, dict[str, float], str] | None = None

        candidates: list[tuple[str, dict[str, float], str, int]] = []
        for name, contrib in frontline_increments:
            if name in used or len(fl) >= max_frontline:
                continue
            candidates.append((name, contrib, "frontline", len(fl)))
        for name, contrib in backline_increments:
            if name in used or len(bl) >= max_backline:
                continue
            candidates.append((name, contrib, "backline", len(bl)))

        for name, contrib, layer, _ in candidates:
            trial = _apply_one_support(stats, name, contrib, layer=layer)
            if trial.build_cost_ic > ic_cap:
                continue
            trial_score = objective(trial)
            gain = trial_score - score
            if gain > best_gain:
                best_gain = gain
                best_choice = (name, contrib, layer)

        if best_choice is not None and best_gain > 0:
            name, contrib, layer = best_choice
            stats = _apply_one_support(stats, name, contrib, layer=layer)
            used.add(name)
            if layer == "frontline":
                fl.append(name)
            else:
                bl.append(name)
            score += best_gain
            improved = True

    return stats, fl, reg, bl, score


def optimize_cell(
    *,
    line_pool: Iterable[str],
    frontline_support_pool: Iterable[str],
    regimental_support_pool: Iterable[str],
    support_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    width_target: float,
    width_tolerance: float = 2.0,
    objective: Callable[[TemplateStats], float],
    max_per_type: Mapping[str, int] | None = None,
    min_per_type: Mapping[str, int] | None = None,
    ic_cap: float = float("inf"),
    max_frontline_supports: int = MAX_FRONTLINE_SUPPORT,
    max_backline_supports: int = MAX_BACKLINE_SUPPORT,
) -> CellResult | None:
    """Search line skeletons; greedily attach the best support stack per skeleton."""

    def _prep(pool: Iterable[str]) -> list[tuple[str, dict[str, float]]]:
        out: list[tuple[str, dict[str, float]]] = []
        for name in pool:
            contrib = support_contribution(name, sub_units, equipment_for)
            if contrib is not None:
                out.append((name, contrib))
        return out

    frontline_increments = _prep(frontline_support_pool)
    regimental_increments = _prep(regimental_support_pool)
    backline_increments = _prep(support_pool)

    best: CellResult | None = None
    for skeleton in enumerate_line_templates(
        line_pool=line_pool,
        sub_units=sub_units,
        width_target=width_target,
        width_tolerance=width_tolerance,
        max_per_type=max_per_type,
        min_per_type=min_per_type,
    ):
        base = aggregate_stats(skeleton, sub_units, equipment_for)
        if base.build_cost_ic > ic_cap:
            continue
        stats, fl, reg, bl, score = _greedy_supports(
            base,
            frontline_increments=frontline_increments,
            regimental_increments=regimental_increments,
            backline_increments=backline_increments,
            objective=objective,
            ic_cap=ic_cap,
            max_frontline=max_frontline_supports,
            max_backline=max_backline_supports,
        )
        if best is None or score > best.score:
            template = Template(
                name=skeleton.name,
                line=list(skeleton.line),
                frontline_support=fl,
                regimental_support=reg,
                support=bl,
            )
            best = CellResult(template=template, stats=stats, score=score)
    return best


def optimize_hq_cell(
    *,
    line_pool: Iterable[str],
    frontline_support_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    objective: Callable[[TemplateStats], float],
    ic_cap: float = float("inf"),
    max_line_battalions: int = 2,
    max_hq_supports: int = 6,
) -> CellResult | None:
    """Optimize a TAOG Army HQ template (support-heavy, small width)."""
    hq_support_increments: list[tuple[str, dict[str, float]]] = []
    for name in frontline_support_pool:
        contrib = support_contribution(name, sub_units, equipment_for)
        if contrib is not None:
            hq_support_increments.append((name, contrib))

    best: CellResult | None = None
    line_types = [
        (name, sub_units[name])
        for name in line_pool
        if name in sub_units and sub_units[name].combat_width > 0
    ]

    support_subsets: list[list[tuple[str, dict[str, float]]]] = [[]]
    n = len(hq_support_increments)
    for r in range(1, min(max_hq_supports, n) + 1):
        for subset in combinations(range(n), r):
            support_subsets.append([hq_support_increments[i] for i in subset])

    def consider(skeleton: Template, support_subset: list[tuple[str, dict[str, float]]]) -> None:
        nonlocal best
        base = aggregate_stats(skeleton, sub_units, equipment_for)
        stats = copy(base)
        support_names: list[str] = []
        for name, c in support_subset:
            stats.soft_attack += c["soft_attack"]
            stats.hard_attack += c["hard_attack"]
            stats.ap_attack += c["ap_attack"]
            stats.air_attack += c["air_attack"]
            stats.breakthrough += c["breakthrough"]
            stats.defense += c["defense"]
            stats.manpower += int(c["manpower"])
            stats.build_cost_ic += c["build_cost_ic"]
            stats.frontline_support_companies += 1
            support_names.append(name)
        if stats.build_cost_ic > ic_cap:
            return
        score = objective(stats)
        if best is None or score > best.score:
            best = CellResult(
                template=Template(
                    name=skeleton.name,
                    line=list(skeleton.line),
                    frontline_support=support_names,
                ),
                stats=stats,
                score=score,
            )

    # Prefer at least hq_support_company when available.
    mandatory = [x for x in hq_support_increments if x[0] == "hq_support_company"]
    base_subsets = support_subsets
    if mandatory:
        base_subsets = [
            s for s in support_subsets if any(x[0] == "hq_support_company" for x in s)
        ] or support_subsets

    for support_subset in base_subsets:
        consider(Template(name="hq-support-only", line=[]), support_subset)

    for name, su in line_types:
        for count in range(1, max_line_battalions + 1):
            if count * su.combat_width > 6:
                break
            skeleton = Template(
                name=f"hq-{name}-{count}",
                line=[TemplateLine(sub_unit=name, count=count)],
            )
            for support_subset in base_subsets:
                consider(skeleton, support_subset)
    return best
