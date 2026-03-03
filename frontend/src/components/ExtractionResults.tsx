"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import { ExtractionResult } from "@/lib/types";

import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { JsonViewer } from "@/components/JsonViewer";

interface ExtractionResultsProps {
  result: ExtractionResult;
}

export function ExtractionResults({ result }: ExtractionResultsProps) {
  const [tab, setTab] = useState<"structured" | "json">("structured");

  const fields = useMemo(() => {
    return Object.entries(result.data ?? {});
  }, [result.data]);

  const onDownload = () => {
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${result.job_id}.json`;
    anchor.click();
    URL.revokeObjectURL(url);
  };

  const onCopy = async () => {
    await navigator.clipboard.writeText(JSON.stringify(result, null, 2));
  };

  return (
    <div className="flex h-full flex-col gap-3">
      <div className="card p-4">
        <div className="grid gap-3 md:grid-cols-2">
          <Summary label="Document Type" value={result.document_type} />
          <Summary label="Model" value={result.model_used} />
          <Summary label="Processing Time" value={`${result.processing_time_ms} ms`} />
          <Summary
            label="Overall Confidence"
            value={
              <span className="inline-flex items-center gap-2">
                <ConfidenceBadge confidence={result.overall_confidence} />
                <span>{(result.overall_confidence * 100).toFixed(1)}%</span>
              </span>
            }
          />
        </div>
      </div>

      <div className="card flex items-center justify-between px-4 py-2">
        <div className="inline-flex rounded-lg border border-[var(--line)] bg-white p-1">
          <button
            type="button"
            onClick={() => setTab("structured")}
            className={`rounded-md px-3 py-1 text-xs ${tab === "structured" ? "bg-[var(--ink)] text-white" : "text-[var(--muted)]"}`}
          >
            Structured Data
          </button>
          <button
            type="button"
            onClick={() => setTab("json")}
            className={`rounded-md px-3 py-1 text-xs ${tab === "json" ? "bg-[var(--ink)] text-white" : "text-[var(--muted)]"}`}
          >
            Raw JSON
          </button>
        </div>
        <div className="flex gap-2">
          {result.document_type === "receipt" ? (
            <Link href="/receipts" className="rounded-md border border-[var(--line)] px-3 py-1 text-xs">
              Receipt Vault
            </Link>
          ) : null}
          <button type="button" onClick={onCopy} className="rounded-md border border-[var(--line)] px-3 py-1 text-xs">
            Copy
          </button>
          <button type="button" onClick={onDownload} className="rounded-md border border-[var(--line)] px-3 py-1 text-xs">
            Download JSON
          </button>
        </div>
      </div>

      {tab === "json" ? (
        <JsonViewer value={result} />
      ) : result.document_type === "receipt" ? (
        <ReceiptFocusedView result={result} />
      ) : (
        <div className="card space-y-3 p-4">
          <div className="rounded-md border border-[var(--line)] bg-white px-3 py-2 text-sm">
            <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Validation</p>
            <div className="mt-2 grid gap-2 sm:grid-cols-2">
              {Object.entries(result.validation).map(([key, passed]) => (
                <p key={key} className="flex items-center justify-between rounded border border-[var(--line)] px-2 py-1 text-xs">
                  <span>{humanize(key)}</span>
                  <span className={passed ? "text-[var(--success)]" : "text-[var(--danger)]"}>{passed ? "Pass" : "Fail"}</span>
                </p>
              ))}
            </div>
          </div>

          {result.flags.length ? (
            <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-[var(--danger)]">
              {result.flags.map((flag) => (
                <p key={flag}>{flag}</p>
              ))}
            </div>
          ) : null}

          {fields.map(([key, value]) => (
            <FieldBlock key={key} label={humanize(key)} value={value} />
          ))}
        </div>
      )}
    </div>
  );
}

function ReceiptFocusedView({ result }: { result: ExtractionResult }) {
  const receipt = result.data;
  const merchant = extractedText(receipt["merchant_name"]);
  const date = extractedText(receipt["date"]);
  const total = extractedNumber(receipt["total"]);
  const currency = extractedText(receipt["currency"]);
  const paymentMethod = extractedText(receipt["payment_method"]);
  const receiptNumber = extractedText(receipt["receipt_number"]);
  const items = (Array.isArray(receipt["items"]) ? receipt["items"] : []) as Array<Record<string, unknown>>;

  const totalField = receipt["total"];
  const totalConfidence = isExtractedField(totalField) ? totalField.confidence : result.overall_confidence;

  return (
    <div className="card space-y-3 p-4">
      <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <p className="text-sm font-semibold">Receipt Summary</p>
          {result.saved_receipt_id ? (
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-1 text-xs text-emerald-700">
              Auto-saved to Receipt Vault
            </span>
          ) : (
            <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-1 text-xs text-amber-700">
              Not saved yet
            </span>
          )}
        </div>
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <Summary label="Merchant" value={merchant ?? "Unknown"} />
          <Summary label="Receipt Date" value={date ?? "Not found"} />
          <Summary
            label="Total"
            value={
              <span className="inline-flex items-center gap-2">
                <span>{total != null ? `${currency ?? ""} ${total.toFixed(2)}`.trim() : "Not found"}</span>
                <ConfidenceBadge confidence={totalConfidence} />
              </span>
            }
          />
          <Summary label="Payment Method" value={paymentMethod ?? "Not found"} />
          <Summary label="Receipt Number" value={receiptNumber ?? "Not found"} />
          <Summary label="Items" value={String(items.length)} />
        </div>
      </div>

      <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Line Items</p>
        {items.length ? (
          <div className="mt-2 overflow-auto">
            <table className="w-full min-w-[420px] text-left text-xs">
              <thead>
                <tr className="border-b border-[var(--line)]">
                  <th className="px-2 py-1 font-semibold text-[var(--muted)]">Item</th>
                  <th className="px-2 py-1 font-semibold text-[var(--muted)]">Qty</th>
                  <th className="px-2 py-1 font-semibold text-[var(--muted)]">Unit</th>
                  <th className="px-2 py-1 font-semibold text-[var(--muted)]">Line Total</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item, idx) => (
                  <tr key={idx} className="border-b border-[var(--line)]/60">
                    <td className="px-2 py-1">{String(item.name ?? "-")}</td>
                    <td className="px-2 py-1">{renderNumber(item.quantity)}</td>
                    <td className="px-2 py-1">{renderMoney(item.unit_price)}</td>
                    <td className="px-2 py-1">{renderMoney(item.price)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="mt-2 text-xs text-[var(--muted)]">No line items extracted.</p>
        )}
      </div>

      <div className="rounded-md border border-[var(--line)] bg-white px-3 py-2 text-sm">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">Validation</p>
        <div className="mt-2 grid gap-2 sm:grid-cols-2">
          {Object.entries(result.validation).map(([key, passed]) => (
            <p key={key} className="flex items-center justify-between rounded border border-[var(--line)] px-2 py-1 text-xs">
              <span>{humanize(key)}</span>
              <span className={passed ? "text-[var(--success)]" : "text-[var(--danger)]"}>{passed ? "Pass" : "Fail"}</span>
            </p>
          ))}
        </div>
      </div>

      {result.flags.length ? (
        <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-[var(--danger)]">
          {result.flags.map((flag) => (
            <p key={flag}>{flag}</p>
          ))}
        </div>
      ) : null}
    </div>
  );
}

function Summary({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
      <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
      <p className="mt-1 text-sm font-medium">{value}</p>
    </div>
  );
}

function FieldBlock({ label, value }: { label: string; value: unknown }) {
  if (isExtractedField(value)) {
    return (
      <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
        <div className="mt-1 flex items-center justify-between gap-3">
          <p className="truncate text-sm font-medium">{String(value.value ?? "null")}</p>
          <ConfidenceBadge confidence={value.confidence} />
        </div>
      </div>
    );
  }

  if (Array.isArray(value)) {
    return (
      <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
        <div className="mt-2 overflow-auto">
          <table className="w-full min-w-[360px] text-left text-xs">
            <thead>
              <tr className="border-b border-[var(--line)]">
                {Object.keys((value[0] as Record<string, unknown>) ?? { value: "value" }).map((col) => (
                  <th key={col} className="px-2 py-1 font-semibold text-[var(--muted)]">
                    {humanize(col)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {value.map((row, idx) => (
                <tr key={idx} className="border-b border-[var(--line)]/60">
                  {Object.values((row as Record<string, unknown>) ?? {}).map((cell, cellIdx) => (
                    <td key={cellIdx} className="px-2 py-1">
                      {typeof cell === "number" ? cell.toFixed(2) : String(cell)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  if (typeof value === "object" && value) {
    return (
      <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-xs">
        <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
        <pre className="mt-1 overflow-auto rounded bg-slate-900 p-2 text-[11px] text-slate-100">{JSON.stringify(value, null, 2)}</pre>
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
      <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
      <p className="mt-1 text-sm">{String(value)}</p>
    </div>
  );
}

function isExtractedField(value: unknown): value is { value: string | number | null; confidence: number } {
  if (!value || typeof value !== "object") {
    return false;
  }
  return "value" in value && "confidence" in value;
}

function humanize(text: string): string {
  return text
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function extractedText(field: unknown): string | null {
  if (!isExtractedField(field)) {
    return null;
  }
  return field.value == null ? null : String(field.value);
}

function extractedNumber(field: unknown): number | null {
  if (!isExtractedField(field)) {
    return null;
  }
  if (typeof field.value === "number") {
    return field.value;
  }
  if (typeof field.value === "string") {
    const parsed = Number(field.value.replaceAll(",", "").trim());
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

function renderNumber(value: unknown): string {
  if (typeof value === "number") {
    return value.toString();
  }
  if (typeof value === "string" && value.trim()) {
    return value;
  }
  return "-";
}

function renderMoney(value: unknown): string {
  if (typeof value === "number") {
    return value.toFixed(2);
  }
  if (typeof value === "string") {
    const parsed = Number(value.replaceAll(",", "").trim());
    return Number.isFinite(parsed) ? parsed.toFixed(2) : value;
  }
  return "-";
}
