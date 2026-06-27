import type { AirRole, Era, LandRole, NavyRole, Region, Wealth } from "../types";
import {
  AIR_ROLE_LABELS,
  AIR_ROLES,
  ERA_LABELS,
  ERAS,
  LAND_ROLE_LABELS,
  landRolesForCell,
  NAVY_ROLE_LABELS,
  NAVY_ROLES,
  REGION_LABELS,
  REGIONS,
  WEALTH_LABELS,
  WEALTHS,
} from "../labels";

type RoleSet<R extends string> = readonly R[];

interface FilterBarProps<R extends string> {
  region: Region;
  era: Era;
  wealth: Wealth;
  role: R;
  roles: RoleSet<R>;
  roleLabels: Record<R, string>;
  onRegion: (r: Region) => void;
  onEra: (e: Era) => void;
  onWealth: (w: Wealth) => void;
  onRole: (r: R) => void;
}

function SelectField<T extends string>({
  id,
  label,
  value,
  options,
  labels,
  onChange,
}: {
  id: string;
  label: string;
  value: T;
  options: readonly T[];
  labels: Record<T, string>;
  onChange: (v: T) => void;
}) {
  return (
    <label className="field" htmlFor={id}>
      <span className="field-label">{label}</span>
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value as T)}
      >
        {options.map((opt) => (
          <option key={opt} value={opt}>
            {labels[opt]}
          </option>
        ))}
      </select>
    </label>
  );
}

export function FilterBar<R extends string>({
  region,
  era,
  wealth,
  role,
  roles,
  roleLabels,
  onRegion,
  onEra,
  onWealth,
  onRole,
}: FilterBarProps<R>) {
  const effectiveRole: R = roles.includes(role) ? role : roles[0];

  return (
    <section className="filters" aria-label="Template filters">
      <SelectField
        id="region"
        label="Region"
        value={region}
        options={REGIONS}
        labels={REGION_LABELS}
        onChange={onRegion}
      />
      <SelectField
        id="era"
        label="Era"
        value={era}
        options={ERAS}
        labels={ERA_LABELS}
        onChange={onEra}
      />
      <SelectField
        id="wealth"
        label="Wealth"
        value={wealth}
        options={WEALTHS}
        labels={WEALTH_LABELS}
        onChange={onWealth}
      />
      <SelectField
        id="role"
        label="Role"
        value={effectiveRole}
        options={roles}
        labels={roleLabels}
        onChange={onRole}
      />
    </section>
  );
}

export function LandFilterBar(
  props: Omit<FilterBarProps<LandRole>, "roles" | "roleLabels"> & {
    role: LandRole;
    onRole: (r: LandRole) => void;
  },
) {
  const roles = landRolesForCell(props.era, props.wealth);
  return (
    <FilterBar {...props} roles={roles} roleLabels={LAND_ROLE_LABELS} />
  );
}

export function AirFilterBar(
  props: Omit<FilterBarProps<AirRole>, "roles" | "roleLabels"> & {
    role: AirRole;
    onRole: (r: AirRole) => void;
  },
) {
  return <FilterBar {...props} roles={AIR_ROLES} roleLabels={AIR_ROLE_LABELS} />;
}

export function NavyFilterBar(
  props: Omit<FilterBarProps<NavyRole>, "roles" | "roleLabels"> & {
    role: NavyRole;
    onRole: (r: NavyRole) => void;
  },
) {
  return (
    <FilterBar {...props} roles={NAVY_ROLES} roleLabels={NAVY_ROLE_LABELS} />
  );
}
