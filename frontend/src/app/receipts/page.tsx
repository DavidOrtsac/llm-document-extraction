"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { getReceiptVault } from "@/lib/api";
import { ReceiptVaultItem } from "@/lib/types";

export default function ReceiptsPage() {
  const [items, setItems] = useState<ReceiptVaultItem[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const rows = await getReceiptVault();
        setItems(rows);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load receipt vault");
      } finally {
        setLoading(false);
      }
    };

    void load();
  }, []);

  const filtered = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) {
      return items;
    }

    return items.filter((item) => {
      return (
        (item.merchant_name ?? "").toLowerCase().includes(normalized) ||
        (item.file_name ?? "").toLowerCase().includes(normalized) ||
        (item.receipt_date ?? "").toLowerCase().includes(normalized)
      );
    });
  }, [items, query]);

  if (loading) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">Loading receipt vault...</div>;
  }

  if (error) {
    return <div className="card border-red-200 bg-red-50 p-6 text-sm text-[var(--danger)]">{error}</div>;
  }

  return (
    <main className="space-y-4">
      <section className="card p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl font-semibold">Receipt Vault</h1>
            <p className="mt-1 text-sm text-[var(--muted)]">
              Every receipt extraction is auto-saved here with merchant, date, total, and confidence.
            </p>
          </div>
          <p className="rounded-full border border-[var(--line)] bg-white px-3 py-1 text-xs text-[var(--muted)]">{items.length} saved receipts</p>
        </div>

        <div className="mt-4">
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search merchant, file, or date"
            className="w-full rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-sm"
          />
        </div>
      </section>

      <section className="card overflow-auto">
        <table className="w-full min-w-[860px] text-left text-sm">
          <thead className="bg-white/75 text-xs uppercase tracking-wide text-[var(--muted)]">
            <tr>
              <th className="px-4 py-3">Saved</th>
              <th className="px-4 py-3">Merchant</th>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3">Total</th>
              <th className="px-4 py-3">Payment</th>
              <th className="px-4 py-3">Items</th>
              <th className="px-4 py-3">Confidence</th>
              <th className="px-4 py-3">Open</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((item) => (
              <tr key={item.receipt_id} className="border-t border-[var(--line)]">
                <td className="px-4 py-3">{new Date(item.saved_at).toLocaleString()}</td>
                <td className="px-4 py-3 font-medium">{item.merchant_name ?? "Unknown merchant"}</td>
                <td className="px-4 py-3">{item.receipt_date ?? "-"}</td>
                <td className="px-4 py-3">
                  {item.total_amount != null ? `${item.currency ?? ""} ${item.total_amount.toFixed(2)}`.trim() : "-"}
                </td>
                <td className="px-4 py-3">{item.payment_method ?? "-"}</td>
                <td className="px-4 py-3">{item.item_count}</td>
                <td className="px-4 py-3">
                  <ConfidenceBadge confidence={item.confidence} />
                </td>
                <td className="px-4 py-3">
                  <Link href={`/results/${item.job_id}`} className="rounded border border-[var(--line)] px-3 py-1 text-xs">
                    View Receipt
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {!filtered.length ? (
          <div className="p-8 text-center text-sm text-[var(--muted)]">No receipts match your search.</div>
        ) : null}
      </section>
    </main>
  );
}
