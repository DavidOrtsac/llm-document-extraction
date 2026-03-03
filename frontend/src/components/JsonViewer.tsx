"use client";

import { useMemo, useState } from "react";

interface JsonViewerProps {
  value: unknown;
}

export function JsonViewer({ value }: JsonViewerProps) {
  const [copied, setCopied] = useState(false);
  const pretty = useMemo(() => JSON.stringify(value, null, 2), [value]);

  const onCopy = async () => {
    await navigator.clipboard.writeText(pretty);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="card overflow-hidden">
      <div className="flex items-center justify-between border-b border-[var(--line)] px-4 py-2">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Raw JSON</p>
        <button
          type="button"
          onClick={onCopy}
          className="rounded-md border border-[var(--line)] bg-white px-2 py-1 text-xs hover:border-[var(--accent)]"
        >
          {copied ? "Copied" : "Copy"}
        </button>
      </div>
      <pre className="max-h-[520px] overflow-auto bg-[#0f172a] p-4 text-xs leading-relaxed text-[#e2e8f0]" style={{ fontFamily: "var(--font-mono)" }}>
        {pretty}
      </pre>
    </div>
  );
}
