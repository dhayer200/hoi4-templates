#import "../cookbook/lib.typ": *

#set document(title: "Optimal Division Templates in Hearts of Iron IV")
#set page(paper: "us-letter", margin: 1in)
#set text(size: 11pt, font: "New Computer Modern")
#set par(justify: true, leading: 0.65em)
#set heading(numbering: "1.")

#align(center)[
  #text(size: 18pt, weight: "bold")[
    Optimal Division Templates in Hearts of Iron IV
  ]

  #v(0.4em)
  #text(size: 12pt)[A multi-objective optimization study — #patch-label]

  #v(0.4em)
  #text(size: 10pt, style: "italic")[
    #matrix.len() optimized cells across 15 regions
  ]
]

= Abstract

Hearts of Iron IV's division designer changed substantially in patch 1.19 (*Thunder at the Gates*): Army HQ templates, a regimental support slot, infantry guns and fire-support companies, removal of the five-support cap, and indirect-fire mechanics that punish over-stacked support companies. We treat template selection as a constrained multi-objective optimization problem over game-file stats, then publish the resulting matrix as both this paper and a practical cookbook.

= Introduction

Community HOI4 meta guides rarely cite the underlying combat equations. They also go stale quickly — the NCNS (1.17) artillery width changes and TAOG (1.19) support-layer rework invalidated most template spreadsheets. This project parses Paradox game files directly, rolls up battalion stats (including support-company modifiers), and searches the feasible template space per cell.

= Model

== Decision variables

For each cell we choose:

+ *Line battalions* — frontline infantry, armor, and combat-support brigades subject to combat-width and per-type caps.
+ *Frontline support* — up to four companies (engineer, recon, AT, AA).
+ *Regimental support* — zero or one company (field guns, fire support, rockets, …).
+ *Backline support* — up to eight companies (artillery, logistics, …).

== Constraints

- Combat width within ±2 of a terrain-weighted target (clamped to 20–30).
- Industrial cost ≤ wealth-tier IC cap (unbounded for rich countries).
- Equipment availability per era cutoff (1939 / 1945 equipment picks).

== Objectives

Each *role* maximizes a different scalar score: offensive breakthrough, defensive holding power, garrison cost-efficiency, IC-per-attack, heavy-armor showcase, or HQ command value.

== TAOG 1.19 indirect-fire shielding

When support companies exceed one per three frontline battalions, we apply a soft penalty to every objective — mirroring the vulnerability of unshielded supports to enemy artillery.

= Methodology

1. Parse `common/units`, equipment, and terrain from a local HOI4 install.
2. Enumerate feasible line skeletons; combine support-layer subsets.
3. Score with role objectives; persist winners to `land_matrix.json`.
4. Render PDFs with Typst.

= Results snapshot

The matrix contains #matrix.len() rows. Below: one illustrative winner per role (Balkans, post-1940, middle wealth).

#table(
  columns: (1.2fr, 2fr, 1fr, 1fr),
  inset: 6pt,
  stroke: 0.5pt,
  table.header([*Role*], [*Line*], [*Width*], [*IC*]),
  ..("offensive", "defensive", "cost_efficient", "support").map(role => {
    let row = matrix.find(r =>
      r.region == "balkans" and r.era == "post_1940"
        and r.wealth == "middle" and r.role == role
    )
    let w = row.winner
    (
      role-labels.at(role),
      format-line(w.line),
      str(calc.round(w.stats.combat_width, digits: 0)),
      str(calc.round(w.stats.build_cost_ic, digits: 0)),
    )
  }).flatten(),
)

Full tables appear in the companion *HOI4 Meta Cookbook*.

= Discussion

== What changed in 1.19

- *Army HQ* templates are optimized separately (`army_hq` role) for TAOG's frontline command system.
- *Regimental support* introduces cheap indirect-fire options early; field guns and fire support appear in cost-efficient cells.
- *Support modifiers* (e.g. artillery `soft_attack = -0.4`) are now applied — prior versions over-estimated support-company combat power.

== Limitations

Technology bonuses are parsed but not yet applied to stats. Terrain combat modifiers are not in the roll-up. Air and navy domains are documented as future phases.

= Conclusion

Parsing plus search beats hand-tuned templates for staying current with Paradox patches. The pipeline targets a unified web reference (land, air, navy) built from the same JSON matrices.

= Appendix: matrix dimensions

#table(
  columns: (1fr, 1fr),
  inset: 6pt,
  [Regions], [15],
  [Eras], [2],
  [Wealth tiers], [3],
  [Roles], [6 (incl. Army HQ, space marine gated)],
  [Total cells], [str(matrix.len())],
)
