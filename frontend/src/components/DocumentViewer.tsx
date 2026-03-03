"use client";

import { useState } from "react";

interface DocumentViewerProps {
  fileUrl: string | null;
  mimeType: string | null;
  totalPages: number;
}

export function DocumentViewer({ fileUrl, mimeType, totalPages }: DocumentViewerProps) {
  const [page, setPage] = useState(1);

  if (!fileUrl) {
    return <div className="card flex h-full items-center justify-center p-8 text-sm text-[var(--muted)]">Document preview unavailable.</div>;
  }

  const isPdf = mimeType === "application/pdf" || fileUrl.endsWith(".pdf");

  return (
    <div className="card flex h-full flex-col overflow-hidden">
      <div className="flex items-center justify-between border-b border-[var(--line)] px-4 py-2">
        <p className="text-sm font-medium">Original Document</p>
        {isPdf ? (
          <div className="flex items-center gap-2 text-xs">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((prev) => Math.max(1, prev - 1))}
              className="rounded border border-[var(--line)] px-2 py-1 disabled:opacity-40"
            >
              Prev
            </button>
            <span>
              Page {page} / {totalPages}
            </span>
            <button
              type="button"
              disabled={page >= totalPages}
              onClick={() => setPage((prev) => Math.min(totalPages, prev + 1))}
              className="rounded border border-[var(--line)] px-2 py-1 disabled:opacity-40"
            >
              Next
            </button>
          </div>
        ) : null}
      </div>
      <div className="h-full min-h-[520px] bg-white">
        {isPdf ? (
          <iframe title="Uploaded PDF" src={`${fileUrl}#page=${page}`} className="h-full min-h-[520px] w-full" />
        ) : (
          <img src={fileUrl} alt="Uploaded document" className="h-full min-h-[520px] w-full object-contain" />
        )}
      </div>
    </div>
  );
}
