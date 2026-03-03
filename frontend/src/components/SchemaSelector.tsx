import { SchemaType } from "@/lib/types";

interface SchemaSelectorProps {
  value: SchemaType;
  onChange: (value: SchemaType) => void;
}

const options: { value: SchemaType; label: string; description: string }[] = [
  { value: "ledger", label: "Financial Ledger", description: "Entries, debit/credit, running tallies, and categories." },
  { value: "auto", label: "Auto Detect", description: "Classify first, then extract." },
  { value: "invoice", label: "Invoice", description: "Vendor, totals, and line items." },
  { value: "receipt", label: "Receipt", description: "Merchant, items, payment details." },
  { value: "form", label: "Form", description: "Form metadata + key-value fields." },
  { value: "general", label: "General", description: "Title/date/body and key-value pairs." }
];

export function SchemaSelector({ value, onChange }: SchemaSelectorProps) {
  const current = options.find((option) => option.value === value);

  return (
    <div className="card p-4">
      <label htmlFor="schema" className="block text-sm font-medium text-[var(--ink)]">
        Extraction schema
      </label>
      <select
        id="schema"
        className="mt-2 w-full rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-sm"
        value={value}
        onChange={(event) => onChange(event.target.value as SchemaType)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      <p className="mt-2 text-xs text-[var(--muted)]">{current?.description}</p>
    </div>
  );
}
