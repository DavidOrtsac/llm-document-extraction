"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { BookOpenText, Calculator, Sparkles } from "lucide-react";

import { DropZone } from "@/components/DropZone";
import { SchemaSelector } from "@/components/SchemaSelector";
import { extractDocument } from "@/lib/api";
import { SchemaType } from "@/lib/types";

export default function HomePage() {
  const router = useRouter();

  const [file, setFile] = useState<File | null>(null);
  const [ledgerMode, setLedgerMode] = useState(true);
  const [schema, setSchema] = useState<SchemaType>("auto");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const selectedSchema: SchemaType = ledgerMode ? "ledger" : schema;

  const onExtract = async () => {
    if (!file || submitting) {
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      const response = await extractDocument({
        file,
        schema: selectedSchema,
        language: "en"
      });
      router.push(`/results/${response.job_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Extraction failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="space-y-6">
      <section className="card overflow-hidden px-6 py-8 sm:px-8">
        <div className="grid gap-8 lg:grid-cols-[1.2fr_1fr] lg:items-start">
          <div>
            <span className="inline-flex rounded-full border border-[var(--line)] bg-white px-3 py-1 text-xs uppercase tracking-widest text-[var(--muted)]">
              Ledger-First Prototype
            </span>
            <h1 className="mt-4 text-3xl font-semibold leading-tight sm:text-4xl">
              Financial ledger OCR with automatic running tallies.
            </h1>
            <p className="mt-3 max-w-2xl text-sm text-[var(--muted)] sm:text-base">
              Upload ledger images or PDFs, extract values, auto-tally entries into a running list, and save by category.
              Advanced document schemas still exist but stay in the background.
            </p>

            <div className="mt-6 space-y-4">
              <DropZone file={file} onFileChange={setFile} onError={setError} />
              {error ? <p className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-[var(--danger)]">{error}</p> : null}
              <button
                type="button"
                onClick={onExtract}
                disabled={!file || submitting}
                className="w-full rounded-xl bg-[var(--ink)] px-4 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {submitting ? "Extracting..." : ledgerMode ? "Extract Ledger" : "Extract Document"}
              </button>
            </div>
          </div>

          <div className="space-y-4">
            <div className="card p-4">
              <p className="text-sm font-medium">Processing experience</p>
              <div className="mt-3 inline-flex rounded-xl border border-[var(--line)] bg-white p-1">
                <button
                  type="button"
                  onClick={() => setLedgerMode(true)}
                  className={`rounded-lg px-3 py-1.5 text-xs transition sm:text-sm ${
                    ledgerMode ? "bg-[var(--ink)] text-white" : "text-[var(--muted)] hover:text-[var(--ink)]"
                  }`}
                >
                  Ledger Mode
                </button>
                <button
                  type="button"
                  onClick={() => setLedgerMode(false)}
                  className={`rounded-lg px-3 py-1.5 text-xs transition sm:text-sm ${
                    !ledgerMode ? "bg-[var(--ink)] text-white" : "text-[var(--muted)] hover:text-[var(--ink)]"
                  }`}
                >
                  Advanced Mode
                </button>
              </div>
            </div>

            {ledgerMode ? (
              <div className="card p-4">
                <p className="text-sm font-medium">Ledger Mode (Simplified)</p>
                <p className="mt-2 text-sm text-[var(--muted)]">
                  Schema is locked to <strong>ledger</strong>. Extractions are auto-saved to Ledger Vault and tallied in the running list.
                </p>
              </div>
            ) : (
              <SchemaSelector value={schema} onChange={setSchema} />
            )}

            <div className="card p-4">
              <p className="text-sm font-medium">Model</p>
              <p className="mt-2 rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-sm">gpt-5.2</p>
            </div>
          </div>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <HowCard icon={<BookOpenText className="h-5 w-5" />} title="1. Upload Ledger" description="Upload ledger image/PDF (bank books, journals, trial balances)." />
        <HowCard icon={<Sparkles className="h-5 w-5" />} title="2. Extract Values" description="Entries, debits, credits, balances, and categories are recognized." />
        <HowCard icon={<Calculator className="h-5 w-5" />} title="3. Auto Tally" description="Running list updates automatically and stores categorized totals." />
      </section>
    </main>
  );
}

function HowCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="card p-4">
      <div className="mb-3 inline-flex rounded-md bg-[var(--ink)] p-2 text-white">{icon}</div>
      <p className="text-sm font-semibold">{title}</p>
      <p className="mt-1 text-sm text-[var(--muted)]">{description}</p>
    </div>
  );
}
