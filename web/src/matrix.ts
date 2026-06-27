import type { CellKey } from "./types";

export interface MatrixRowBase extends CellKey<string> {
  ic_cap: number | null;
  winner: unknown;
}

export function indexMatrix<T extends MatrixRowBase>(
  rows: T[],
): Map<string, T> {
  const map = new Map<string, T>();
  for (const row of rows) {
    map.set(`${row.region}|${row.era}|${row.wealth}|${row.role}`, row);
  }
  return map;
}

export function lookupCell<T extends MatrixRowBase>(
  index: Map<string, T>,
  key: CellKey<string>,
): T | undefined {
  return index.get(`${key.region}|${key.era}|${key.wealth}|${key.role}`);
}
