import type { AirRole, Era, LandRole, NavyRole, Region, Wealth } from "./types";

export const PATCH_LABEL = "Patch 1.19 — Thunder at the Gates";

export const REGION_LABELS: Record<Region, string> = {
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
};

export const ERA_LABELS: Record<Era, string> = {
  pre_1940: "Pre-1940",
  post_1940: "Post-1940",
};

export const WEALTH_LABELS: Record<Wealth, string> = {
  poor: "Poor (<30 factories)",
  middle: "Middle (30–99)",
  rich: "Rich (100+)",
};

export const LAND_ROLE_LABELS: Record<LandRole, string> = {
  offensive: "Offensive",
  defensive: "Defensive",
  support: "Support / garrison",
  cost_efficient: "Cost-efficient",
  space_marine: "Space marine",
  army_hq: "Army HQ (TAOG)",
};

export const AIR_ROLE_LABELS: Record<AirRole, string> = {
  air_superiority: "Air superiority",
  close_air_support: "Close air support",
  strategic_bombing: "Strategic bombing",
  naval_strike: "Naval strike",
  cost_efficient: "Cost-efficient",
};

export const NAVY_ROLE_LABELS: Record<NavyRole, string> = {
  screen: "Screen fleet",
  capital: "Capital ships",
  submarine: "Submarine wolfpack",
  balanced: "Balanced task force",
  cost_efficient: "Cost-efficient",
};

export const REGIONS = Object.keys(REGION_LABELS) as Region[];
export const ERAS = Object.keys(ERA_LABELS) as Era[];
export const WEALTHS = Object.keys(WEALTH_LABELS) as Wealth[];

export const LAND_ROLES = Object.keys(LAND_ROLE_LABELS) as LandRole[];
export const AIR_ROLES = Object.keys(AIR_ROLE_LABELS) as AirRole[];
export const NAVY_ROLES = Object.keys(NAVY_ROLE_LABELS) as NavyRole[];

export function landRolesForCell(era: Era, wealth: Wealth): LandRole[] {
  const base: LandRole[] = [
    "offensive",
    "defensive",
    "support",
    "cost_efficient",
  ];
  if (era === "post_1940" && wealth === "rich") {
    return [...base, "space_marine", "army_hq"];
  }
  return base;
}

export function formatLine(line: { sub_unit: string; count: number }[]): string {
  return line.map((l) => `${l.sub_unit} ×${l.count}`).join(", ");
}

export function formatLandSupports(winner: {
  frontline_support?: string[];
  regimental_support?: string | null;
  support?: string[];
}): string {
  const parts: string[] = [];
  const fl = winner.frontline_support ?? [];
  const bl = winner.support ?? [];
  if (fl.length) parts.push(`Frontline: ${fl.join(", ")}`);
  if (winner.regimental_support) parts.push(`Regimental: ${winner.regimental_support}`);
  if (bl.length) parts.push(`Backline: ${bl.join(", ")}`);
  return parts.length ? parts.join(" · ") : "None";
}

export function formatStat(value: number, key: string): string {
  if (["build_cost_ic", "max_organisation", "combat_width"].includes(key)) {
    return value.toFixed(1);
  }
  return Math.round(value).toString();
}

export const LAND_STAT_COLUMNS = [
  ["soft_attack", "Soft ATK"],
  ["hard_attack", "Hard ATK"],
  ["breakthrough", "Breakthrough"],
  ["defense", "Defense"],
  ["max_organisation", "Org"],
  ["build_cost_ic", "IC cost"],
  ["manpower", "Manpower"],
  ["combat_width", "Width"],
] as const;

export const AIR_STAT_COLUMNS = [
  ["air_attack", "Air ATK"],
  ["air_agility", "Agility"],
  ["air_ground_attack", "Ground ATK"],
  ["strategic_bombing", "Strat bomb"],
  ["naval_strike_attack", "Naval strike"],
  ["build_cost_ic", "IC cost"],
] as const;

export const NAVY_STAT_COLUMNS = [
  ["naval_dominance", "Dominance"],
  ["lg_armor_piercing", "Light pierce"],
  ["anti_air_attack", "AA"],
  ["build_cost_ic", "IC cost"],
] as const;
