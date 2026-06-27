import { useEffect, useMemo, useState } from "react";
import landData from "@matrix";
import airData from "@air-matrix";
import navyData from "@navy-matrix";
import { DomainTabs } from "./components/DomainTabs";
import {
  AirFilterBar,
  LandFilterBar,
  NavyFilterBar,
} from "./components/FilterBar";
import {
  AirWingCard,
  LandTemplateCard,
  NavyTaskForceCard,
} from "./components/TemplateCard";
import {
  landRolesForCell,
  PATCH_LABEL,
} from "./labels";
import { indexMatrix, lookupCell } from "./matrix";
import type {
  AirMatrixRow,
  AirRole,
  Domain,
  Era,
  LandMatrixRow,
  LandRole,
  NavyMatrixRow,
  NavyRole,
  Region,
  Wealth,
} from "./types";

const landMatrix = landData as LandMatrixRow[];
const airMatrix = airData as AirMatrixRow[];
const navyMatrix = navyData as NavyMatrixRow[];

export function App() {
  const landIndex = useMemo(() => indexMatrix(landMatrix), []);
  const airIndex = useMemo(() => indexMatrix(airMatrix), []);
  const navyIndex = useMemo(() => indexMatrix(navyMatrix), []);

  const [domain, setDomain] = useState<Domain>("land");
  const [region, setRegion] = useState<Region>("balkans");
  const [era, setEra] = useState<Era>("post_1940");
  const [wealth, setWealth] = useState<Wealth>("middle");
  const [landRole, setLandRole] = useState<LandRole>("offensive");
  const [airRole, setAirRole] = useState<AirRole>("air_superiority");
  const [navyRole, setNavyRole] = useState<NavyRole>("screen");

  useEffect(() => {
    const allowed = landRolesForCell(era, wealth);
    if (!allowed.includes(landRole)) {
      setLandRole(allowed[0]);
    }
  }, [era, wealth, landRole]);

  const landRow = lookupCell(landIndex, {
    region,
    era,
    wealth,
    role: landRole,
  });
  const airRow = lookupCell(airIndex, {
    region,
    era,
    wealth,
    role: airRole,
  });
  const navyRow = lookupCell(navyIndex, {
    region,
    era,
    wealth,
    role: navyRole,
  });

  const cellCount =
    domain === "land"
      ? landMatrix.length
      : domain === "air"
        ? airMatrix.length
        : navyMatrix.length;

  return (
    <div className="app">
      <header className="site-header">
        <div className="header-inner">
          <div>
            <p className="eyebrow">Game-file math, not forum opinion</p>
            <h1>HOI4 Meta Atlas</h1>
            <p className="subtitle">{PATCH_LABEL}</p>
          </div>
          <div className="header-stat">
            <span className="stat-value">{cellCount}</span>
            <span className="stat-label">{domain} cells</span>
          </div>
        </div>
      </header>

      <main className="main">
        <DomainTabs domain={domain} onDomain={setDomain} />

        {domain === "land" && (
          <>
            <LandFilterBar
              region={region}
              era={era}
              wealth={wealth}
              role={landRole}
              onRegion={setRegion}
              onEra={setEra}
              onWealth={setWealth}
              onRole={setLandRole}
            />
            {landRow ? (
              <LandTemplateCard row={landRow} />
            ) : (
              <p className="empty">No data for this combination.</p>
            )}
          </>
        )}

        {domain === "air" && (
          <>
            <AirFilterBar
              region={region}
              era={era}
              wealth={wealth}
              role={airRole}
              onRegion={setRegion}
              onEra={setEra}
              onWealth={setWealth}
              onRole={setAirRole}
            />
            {airRow ? (
              <AirWingCard row={airRow} />
            ) : (
              <p className="empty">No data for this combination.</p>
            )}
          </>
        )}

        {domain === "navy" && (
          <>
            <NavyFilterBar
              region={region}
              era={era}
              wealth={wealth}
              role={navyRole}
              onRegion={setRegion}
              onEra={setEra}
              onWealth={setWealth}
              onRole={setNavyRole}
            />
            {navyRow ? (
              <NavyTaskForceCard row={navyRow} />
            ) : (
              <p className="empty">No data for this combination.</p>
            )}
          </>
        )}
      </main>

      <footer className="site-footer">
        <p>
          Matrices in <code>data/derived/</code> · land {landMatrix.length} · air{" "}
          {airMatrix.length} · navy {navyMatrix.length}
        </p>
      </footer>
    </div>
  );
}
