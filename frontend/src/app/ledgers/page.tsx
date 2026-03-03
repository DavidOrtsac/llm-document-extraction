"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { getLedgerRunningList, getLedgerVault } from "@/lib/api";
import { LedgerRunningList, LedgerVaultItem } from "@/lib/types";

export default function LedgersPage() {
  const [batches, setBatches] = useState<LedgerVaultItem[]>([]);
  const [running, setRunning] = useState<LedgerRunningList | null>(null);
  const [categoryFilter, setCategoryFilter] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const [ledgerBatches, runningList] = await Promise.all([
          getLedgerVault(),
          getLedgerRunningList({ category: categoryFilter || undefined, limit: 500 })
        ]);
        setBatches(ledgerBatches);
        setRunning(runningList);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load ledgers");
      } finally {
        setLoading(false);
      }
    };

    void load();
  }, [categoryFilter]);

  const categories = useMemo(() => running?.categories ?? [], [running]);

  if (loading) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">Loading ledger vault...</div>;
  }

  if (error) {
    return <div className="card border-red-200 bg-red-50 p-6 text-sm text-[var(--danger)]">{error}</div>;
  }

  return (
    <main className="space-y-4">
      <section className="card p-6">
        <h1 className="text-xl font-semibold">Ledger Vault</h1>
        <p className="mt-1 text-sm text-[var(--muted)]">
          Running ledger list with automatic tallies and category buckets.
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-4">
          <Metric label="Running Entries" value={String(running?.totals.entry_count ?? 0)} />
          <Metric label="Debit Total" value={formatMoney(running?.totals.debit_total ?? 0)} />
          <Metric label="Credit Total" value={formatMoney(running?.totals.credit_total ?? 0)} />
          <Metric label="Net Total" value={formatMoney(running?.totals.net_total ?? 0)} />
        </div>
      </section>

      <section className="card p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <p className="text-sm font-medium">Category Tallies</p>
          <select
            className="rounded border border-[var(--line)] bg-white px-2 py-1 text-xs"
            value={categoryFilter}
            onChange={(event) => setCategoryFilter(event.target.value)}
          >
            <option value="">All categories</option>
            {categories.map((row) => (
              <option key={row.category} value={row.category}>
                {row.category}
              </option>
            ))}
          </select>
        </div>

        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {categories.map((row) => (
            <div key={row.category} className="rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-xs">
              <p className="font-semibold">{row.category}</p>
              <p className="mt-1 text-[var(--muted)]">Entries: {row.entry_count}</p>
              <p>Debit: {formatMoney(row.debit_total)}</p>
              <p>Credit: {formatMoney(row.credit_total)}</p>
              <p>Net: {formatMoney(row.net_total)}</p>
            </div>
          ))}
          {!categories.length ? <p className="text-xs text-[var(--muted)]">No categories yet.</p> : null}
        </div>
      </section>

      <section className="card overflow-auto">
        <div className="border-b border-[var(--line)] px-4 py-3">
          <h2 className="text-sm font-semibold">Running List Entries</h2>
        </div>
        <table className="w-full min-w-[980px] text-left text-xs">
          <thead className="bg-white/70 uppercase tracking-wide text-[var(--muted)]">
            <tr>
              <th className="px-3 py-2">Date</th>
              <th className="px-3 py-2">Description</th>
              <th className="px-3 py-2">Account</th>
              <th className="px-3 py-2">Category</th>
              <th className="px-3 py-2">Debit</th>
              <th className="px-3 py-2">Credit</th>
              <th className="px-3 py-2">Amount</th>
              <th className="px-3 py-2">Balance</th>
              <th className="px-3 py-2">Conf.</th>
            </tr>
          </thead>
          <tbody>
            {(running?.items ?? []).map((item) => (
              <tr key={item.item_id} className="border-t border-[var(--line)]">
                <td className="px-3 py-2">{item.entry_date ?? "-"}</td>
                <td className="px-3 py-2">{item.description}</td>
                <td className="px-3 py-2">{item.account_name}</td>
                <td className="px-3 py-2">{item.category}</td>
                <td className="px-3 py-2">{formatMoney(item.debit)}</td>
                <td className="px-3 py-2">{formatMoney(item.credit)}</td>
                <td className="px-3 py-2">{formatMoney(item.amount)}</td>
                <td className="px-3 py-2">{item.running_balance != null ? formatMoney(item.running_balance) : "-"}</td>
                <td className="px-3 py-2">
                  <ConfidenceBadge confidence={item.confidence} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card overflow-auto">
        <div className="border-b border-[var(--line)] px-4 py-3">
          <h2 className="text-sm font-semibold">Saved Ledger Batches</h2>
        </div>
        <table className="w-full min-w-[980px] text-left text-sm">
          <thead className="bg-white/70 text-xs uppercase tracking-wide text-[var(--muted)]">
            <tr>
              <th className="px-4 py-3">Saved</th>
              <th className="px-4 py-3">Ledger</th>
              <th className="px-4 py-3">Organization</th>
              <th className="px-4 py-3">Period</th>
              <th className="px-4 py-3">Debits</th>
              <th className="px-4 py-3">Credits</th>
              <th className="px-4 py-3">Entries</th>
              <th className="px-4 py-3">Confidence</th>
              <th className="px-4 py-3">Open</th>
            </tr>
          </thead>
          <tbody>
            {batches.map((item) => (
              <tr key={item.ledger_id} className="border-t border-[var(--line)]">
                <td className="px-4 py-3">{new Date(item.saved_at).toLocaleString()}</td>
                <td className="px-4 py-3 font-medium">{item.ledger_name ?? "Ledger"}</td>
                <td className="px-4 py-3">{item.organization_name ?? "-"}</td>
                <td className="px-4 py-3">{[item.period_start, item.period_end].filter(Boolean).join(" to ") || item.statement_date || "-"}</td>
                <td className="px-4 py-3">{item.total_debits != null ? formatMoney(item.total_debits) : "-"}</td>
                <td className="px-4 py-3">{item.total_credits != null ? formatMoney(item.total_credits) : "-"}</td>
                <td className="px-4 py-3">{item.entry_count}</td>
                <td className="px-4 py-3">
                  <ConfidenceBadge confidence={item.confidence} />
                </td>
                <td className="px-4 py-3">
                  <Link href={`/results/${item.job_id}`} className="rounded border border-[var(--line)] px-3 py-1 text-xs">
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-[var(--line)] bg-white px-3 py-2">
      <p className="text-xs uppercase tracking-wide text-[var(--muted)]">{label}</p>
      <p className="mt-1 text-sm font-semibold">{value}</p>
    </div>
  );
}

function formatMoney(value: number): string {
  return value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}
