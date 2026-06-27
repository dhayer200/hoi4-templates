import type { AirMatrixRow, LandMatrixRow, NavyMatrixRow } from "../types";
import {
  AIR_ROLE_LABELS,
  AIR_STAT_COLUMNS,
  ERA_LABELS,
  formatLandSupports,
  formatLine,
  formatStat,
  LAND_ROLE_LABELS,
  LAND_STAT_COLUMNS,
  NAVY_ROLE_LABELS,
  NAVY_STAT_COLUMNS,
  REGION_LABELS,
  WEALTH_LABELS,
} from "../labels";

export function LandTemplateCard({ row }: { row: LandMatrixRow }) {
  const w = row.winner;
  if (!w) {
    return (
      <article className="template-card empty">
        <p>No template found for this cell.</p>
      </article>
    );
  }

  return (
    <article className="template-card">
      <header className="template-header">
        <h2>{LAND_ROLE_LABELS[row.role]}</h2>
        <p className="template-meta">
          {REGION_LABELS[row.region]} · {ERA_LABELS[row.era]} ·{" "}
          {WEALTH_LABELS[row.wealth]}
        </p>
      </header>
      <div className="template-section">
        <h3>Line battalions</h3>
        <p className="mono">{formatLine(w.line) || "—"}</p>
      </div>
      <div className="template-section">
        <h3>Support layers</h3>
        <p className="mono">{formatLandSupports(w)}</p>
      </div>
      <StatsGrid
        columns={LAND_STAT_COLUMNS}
        stats={w.stats as unknown as Record<string, number>}
      />
      <footer className="template-footer">
        <span>Width target {row.width_target.toFixed(1)}</span>
        <span>
          IC cap {row.ic_cap === null ? "unlimited" : row.ic_cap.toLocaleString()}
        </span>
        <span className="mono">score {w.score.toFixed(2)}</span>
      </footer>
    </article>
  );
}

export function AirWingCard({ row }: { row: AirMatrixRow }) {
  const w = row.winner;
  if (!w) {
    return (
      <article className="template-card empty">
        <p>No wing found for this cell.</p>
      </article>
    );
  }

  return (
    <article className="template-card">
      <header className="template-header">
        <h2>{AIR_ROLE_LABELS[row.role]}</h2>
        <p className="template-meta">
          {REGION_LABELS[row.region]} · {ERA_LABELS[row.era]} ·{" "}
          {WEALTH_LABELS[row.wealth]}
        </p>
      </header>
      <div className="template-section">
        <h3>Wing composition</h3>
        <p className="mono">
          {w.wing_type} × {w.plane_count} planes
        </p>
      </div>
      <StatsGrid columns={AIR_STAT_COLUMNS} stats={w.stats} />
      <footer className="template-footer">
        <span>
          IC cap {row.ic_cap === null ? "unlimited" : row.ic_cap.toLocaleString()}
        </span>
        <span className="mono">score {w.score.toFixed(2)}</span>
      </footer>
    </article>
  );
}

export function NavyTaskForceCard({ row }: { row: NavyMatrixRow }) {
  const w = row.winner;
  if (!w) {
    return (
      <article className="template-card empty">
        <p>No task force found for this cell.</p>
      </article>
    );
  }

  return (
    <article className="template-card">
      <header className="template-header">
        <h2>{NAVY_ROLE_LABELS[row.role]}</h2>
        <p className="template-meta">
          {REGION_LABELS[row.region]} · {ERA_LABELS[row.era]} ·{" "}
          {WEALTH_LABELS[row.wealth]}
        </p>
      </header>
      <div className="template-section">
        <h3>Task force</h3>
        <p className="mono">
          {w.count} × {w.ship_type}
        </p>
      </div>
      <StatsGrid columns={NAVY_STAT_COLUMNS} stats={w.stats} />
      <footer className="template-footer">
        <span>
          IC cap {row.ic_cap === null ? "unlimited" : row.ic_cap.toLocaleString()}
        </span>
        <span className="mono">score {w.score.toFixed(2)}</span>
      </footer>
    </article>
  );
}

function StatsGrid({
  columns,
  stats,
}: {
  columns: readonly (readonly [string, string])[];
  stats: Record<string, number>;
}) {
  return (
    <div className="stats-grid">
      {columns.map(([key, label]) => (
        <div key={key} className="stat">
          <span className="stat-label">{label}</span>
          <span className="stat-value">
            {formatStat(stats[key] ?? 0, key)}
          </span>
        </div>
      ))}
    </div>
  );
}
