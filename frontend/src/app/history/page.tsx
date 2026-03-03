"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { ConfidenceBadge } from "@/components/ConfidenceBadge";
import { getHistory } from "@/lib/api";
import { HistoryItem } from "@/lib/types";

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const history = await getHistory();
        setItems(history);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load history");
      } finally {
        setLoading(false);
      }
    };

    void load();
  }, []);

  if (loading) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">Loading history...</div>;
  }

  if (error) {
    return <div className="card border-red-200 bg-red-50 p-6 text-sm text-[var(--danger)]">{error}</div>;
  }

  return (
    <main className="card overflow-hidden">
      <div className="border-b border-[var(--line)] px-6 py-4">
        <h1 className="text-xl font-semibold">Extraction History</h1>
      </div>

      <div className="overflow-auto">
        <table className="w-full min-w-[760px] text-left text-sm">
          <thead className="bg-white/80 text-xs uppercase tracking-wide text-[var(--muted)]">
            <tr>
              <th className="px-4 py-3">Timestamp</th>
              <th className="px-4 py-3">Document Type</th>
              <th className="px-4 py-3">Filename</th>
              <th className="px-4 py-3">Confidence</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Open</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.job_id} className="border-t border-[var(--line)]">
                <td className="px-4 py-3">{new Date(item.timestamp).toLocaleString()}</td>
                <td className="px-4 py-3">{item.document_type}</td>
                <td className="px-4 py-3">{item.filename}</td>
                <td className="px-4 py-3">
                  <ConfidenceBadge confidence={item.confidence} />
                </td>
                <td className="px-4 py-3">{item.status}</td>
                <td className="px-4 py-3">
                  <Link href={`/results/${item.job_id}`} className="rounded border border-[var(--line)] px-3 py-1 text-xs">
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
