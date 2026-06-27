import type { Domain } from "../types";

interface DomainTabsProps {
  domain: Domain;
  onDomain: (d: Domain) => void;
}

const TABS: { id: Domain; label: string }[] = [
  { id: "land", label: "Land divisions" },
  { id: "air", label: "Air wings" },
  { id: "navy", label: "Naval task forces" },
];

export function DomainTabs({ domain, onDomain }: DomainTabsProps) {
  return (
    <nav className="domain-tabs" aria-label="Meta domain">
      {TABS.map((tab) => (
        <button
          key={tab.id}
          type="button"
          className={`domain-tab ${domain === tab.id ? "active" : ""}`}
          aria-current={domain === tab.id ? "page" : undefined}
          onClick={() => onDomain(tab.id)}
        >
          {tab.label}
        </button>
      ))}
    </nav>
  );
}
