/// Shared helpers for rendering matrix JSON into Typst documents.

#let matrix-path = "../data/derived/land_matrix.json"
#let matrix = json(matrix-path)

#let patch-label = "Patch 1.19 — Thunder at the Gates"

#let region-labels = (
  balkans: "Balkans",
  western_europe: "Western Europe",
  eastern_europe: "Eastern Europe",
  iberia_italy: "Iberia & Italy",
  scandinavia: "Scandinavia",
  north_africa: "North Africa",
  sub_saharan_africa: "Sub-Saharan Africa",
  middle_east: "Middle East",
  central_asia: "Central Asia",
  east_asia: "East Asia",
  southeast_asia: "Southeast Asia",
  south_asia: "South Asia",
  north_america: "North America",
  latin_america: "Latin America",
  pacific_islands: "Pacific Islands",
)

#let era-labels = (
  pre_1940: "Pre-1940",
  post_1940: "Post-1940",
)

#let wealth-labels = (
  poor: "Poor (<30 factories)",
  middle: "Middle (30–99)",
  rich: "Rich (100+)",
)

#let role-labels = (
  offensive: "Offensive",
  defensive: "Defensive",
  support: "Support / garrison",
  cost_efficient: "Cost-efficient",
  space_marine: "Space marine (heavy armor)",
  army_hq: "Army HQ (TAOG)",
)

#let stat-columns = (
  ("soft_attack", "Soft ATK"),
  ("hard_attack", "Hard ATK"),
  ("breakthrough", "Breakthrough"),
  ("defense", "Defense"),
  ("max_organisation", "Org"),
  ("build_cost_ic", "IC cost"),
  ("manpower", "Manpower"),
  ("combat_width", "Width"),
)

#let format-line(line) = {
  line.map(l => [#l.sub_unit ×#l.count]).join(", ")
}

#let format-supports(winner) = {
  let fl = winner.at("frontline_support", default: ())
  let reg = winner.at("regimental_support", default: none)
  let bl = winner.at("support", default: ())
  let parts = ()
  if fl.len() > 0 {
    parts.push("FL: " + fl.join(", "))
  }
  if reg != none {
    parts.push("Reg: " + reg)
  }
  if bl.len() > 0 {
    parts.push("BL: " + bl.join(", "))
  }
  if parts.len() == 0 {
    "—"
  } else {
    parts.join(" · ")
  }
}

#let template-card(row) = {
  let w = row.winner
  block(
    fill: luma(245),
    inset: 10pt,
    radius: 4pt,
    width: 100%,
    [
      *#region-labels.at(row.region)* · #era-labels.at(row.era) ·
      #wealth-labels.at(row.wealth) · #role-labels.at(row.role)

      #v(0.4em)

      *Line:* #format-line(w.line)

      #v(0.2em)

      *Support layers:* #format-supports(w)

      #v(0.4em)

      #table(
        columns: (1fr, 1fr, 1fr, 1fr),
        inset: 4pt,
        stroke: 0.5pt + luma(200),
        ..stat-columns.map(((key, label)) => table.cell[#label]).flatten(),
        ..stat-columns.map(((key, label)) => table.cell[
          #if key == "build_cost_ic" or key == "max_organisation" or key == "combat_width" {
            calc.round(w.stats.at(key), digits: 1)
          } else {
            calc.round(w.stats.at(key), digits: 0)
          }
        ]).flatten(),
      )
    ],
  )
}

#let rows-for-role(role) = matrix.filter(r => r.role == role)

#let rows-for-section(region, era, wealth) = {
  matrix.filter(r =>
    r.region == region and r.era == era and r.wealth == wealth
  )
}
