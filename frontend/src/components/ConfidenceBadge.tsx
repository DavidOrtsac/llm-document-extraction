interface ConfidenceBadgeProps {
  confidence: number;
}

export function ConfidenceBadge({ confidence }: ConfidenceBadgeProps) {
  const value = Number.isFinite(confidence) ? confidence : 0;

  let style = "bg-red-100 text-[var(--danger)] border-red-200";
  if (value >= 0.9) {
    style = "bg-emerald-100 text-[var(--success)] border-emerald-200";
  } else if (value >= 0.7) {
    style = "bg-amber-100 text-[var(--warning)] border-amber-200";
  }

  return (
    <span className={`rounded-full border px-2 py-0.5 text-xs font-semibold ${style}`}>
      {(value * 100).toFixed(0)}%
    </span>
  );
}
