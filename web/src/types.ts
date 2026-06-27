export type Era = "pre_1940" | "post_1940";
export type Wealth = "poor" | "middle" | "rich";

export type Region =
  | "balkans"
  | "western_europe"
  | "eastern_europe"
  | "iberia_italy"
  | "scandinavia"
  | "north_africa"
  | "sub_saharan_africa"
  | "middle_east"
  | "central_asia"
  | "east_asia"
  | "southeast_asia"
  | "south_asia"
  | "north_america"
  | "latin_america"
  | "pacific_islands";

export type LandRole =
  | "offensive"
  | "defensive"
  | "support"
  | "cost_efficient"
  | "space_marine"
  | "army_hq";

export type AirRole =
  | "air_superiority"
  | "close_air_support"
  | "strategic_bombing"
  | "naval_strike"
  | "cost_efficient";

export type NavyRole =
  | "screen"
  | "capital"
  | "submarine"
  | "balanced"
  | "cost_efficient";

export type Role = LandRole | AirRole | NavyRole;

export interface LineEntry {
  sub_unit: string;
  count: number;
}

export interface TemplateStats {
  combat_width: number;
  soft_attack: number;
  hard_attack: number;
  breakthrough: number;
  defense: number;
  max_organisation: number;
  build_cost_ic: number;
  manpower: number;
  total_support_companies?: number;
}

export interface LandWinner {
  line: LineEntry[];
  frontline_support?: string[];
  regimental_support?: string | null;
  support?: string[];
  objective: string;
  score: number;
  stats: TemplateStats;
}

export interface LandMatrixRow {
  region: Region;
  era: Era;
  wealth: Wealth;
  role: LandRole;
  width_target: number;
  ic_cap: number | null;
  winner: LandWinner | null;
}

export interface AirWinner {
  wing_type: string;
  plane_count: number;
  objective: string;
  score: number;
  stats: {
    plane_count: number;
    air_attack: number;
    air_agility: number;
    air_ground_attack: number;
    strategic_bombing: number;
    naval_strike_attack: number;
    build_cost_ic: number;
  };
}

export interface AirMatrixRow {
  region: Region;
  era: Era;
  wealth: Wealth;
  role: AirRole;
  ic_cap: number | null;
  winner: AirWinner | null;
}

export interface NavyWinner {
  ship_type: string;
  count: number;
  objective: string;
  score: number;
  stats: {
    count: number;
    build_cost_ic: number;
    naval_dominance: number;
    lg_armor_piercing: number;
    anti_air_attack: number;
  };
}

export interface NavyMatrixRow {
  region: Region;
  era: Era;
  wealth: Wealth;
  role: NavyRole;
  ic_cap: number | null;
  winner: NavyWinner | null;
}

export type Domain = "land" | "air" | "navy";

export interface CellKey<R extends string = Role> {
  region: Region;
  era: Era;
  wealth: Wealth;
  role: R;
}

export function cellKey(row: CellKey): string {
  return `${row.region}|${row.era}|${row.wealth}|${row.role}`;
}
