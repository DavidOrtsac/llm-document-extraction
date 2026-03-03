interface ProcessingSpinnerProps {
  processed: number;
  total: number;
}

export function ProcessingSpinner({ processed, total }: ProcessingSpinnerProps) {
  const progress = total <= 0 ? 0 : Math.round((processed / total) * 100);

  return (
    <div className="card p-8 text-center">
      <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-4 border-[var(--line)] border-t-[var(--accent)]" />
      <p className="text-lg font-semibold">Extracting document...</p>
      <p className="mt-2 text-sm text-[var(--muted)]">
        {processed}/{total} pages processed ({progress}%)
      </p>
    </div>
  );
}
