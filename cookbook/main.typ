#import "lib.typ": *

#set document(title: "The HOI4 Division Template Cookbook")
#set page(paper: "us-letter", margin: 0.85in)
#set text(size: 10pt, font: "New Computer Modern")
#set par(justify: true, leading: 0.62em)
#set heading(numbering: "1.")

#align(center)[
  #text(size: 26pt, weight: "bold")[The HOI4 Meta Cookbook]

  #v(0.5em)
  #text(size: 13pt)[#patch-label]

  #v(0.4em)
  #text(size: 10pt, style: "italic")[
    Optimal land templates from game-file math — not forum opinion.
  ]

  #v(0.3em)
  #text(size: 9pt)[
    #matrix.len() cells · generated from `data/derived/land_matrix.json`
  ]
]

#pagebreak()

= How to use this book

Each entry is the optimizer's best division template for one cell in the design space:

*region* × *era* × *country wealth* × *tactical role*.

Templates follow TAOG 1.19's three support layers:

- *Frontline support* — engineer, recon, anti-tank, anti-air
- *Regimental support* — field guns, fire support, rocket batteries (one slot)
- *Backline support* — divisional artillery, logistics, hospitals, signal

The hard cap of five support companies is gone in 1.19, but stacking supports without enough frontline battalions to *shield* them leaves you vulnerable to enemy indirect fire. Our optimizer models that trade-off.

*Wealth tiers* approximate industrial capacity: poor (under 30 military factories), middle (30–99), rich (100+). *Era* selects equipment available through pre-1940 vs post-1940 tech cutoffs.

#pagebreak()

= Land templates by role

#for role in ("offensive", "defensive", "cost_efficient", "support", "space_marine", "army_hq") [
  == #role-labels.at(role)

  #let role-rows = rows-for-role(role)
  #text(size: 9pt, fill: luma(100))[ #role-rows.len() cells ]

  #v(0.5em)

  #for row in role-rows [
    #template-card(row)
    #v(0.6em)
  ]

  #pagebreak()
]

= Coming soon

== Air wings (Phase 12)

Fighter superiority, CAS stacks, and strategic bomber mixes will use the same matrix approach once plane designer parsers land.

== Naval task forces (Phase 13)

Screen / capital / submarine ratios and carrier air wings are planned for a follow-on release — the website will unify all three domains.
