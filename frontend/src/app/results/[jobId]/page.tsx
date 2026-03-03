"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";

import { DocumentViewer } from "@/components/DocumentViewer";
import { ExtractionResults } from "@/components/ExtractionResults";
import { ProcessingSpinner } from "@/components/ProcessingSpinner";
import { SplitPane } from "@/components/SplitPane";
import { absoluteFileUrl, getJob } from "@/lib/api";
import { JobResponse } from "@/lib/types";

export default function ResultsPage() {
  const params = useParams<{ jobId: string }>();
  const jobId = params?.jobId;

  const [job, setJob] = useState<JobResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!jobId) {
      return;
    }

    let mounted = true;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const fetchJob = async () => {
      try {
        const current = await getJob(jobId);
        if (!mounted) {
          return;
        }
        setJob(current);
        setError(current.error ?? null);

        if (current.status === "processing") {
          timer = setTimeout(fetchJob, 2000);
        }
      } catch (err) {
        if (!mounted) {
          return;
        }
        setError(err instanceof Error ? err.message : "Unable to load job");
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    };

    void fetchJob();

    return () => {
      mounted = false;
      if (timer) {
        clearTimeout(timer);
      }
    };
  }, [jobId]);

  const fileUrl = useMemo(() => absoluteFileUrl(job?.file_url), [job?.file_url]);

  if (loading) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">Loading results...</div>;
  }

  if (error && (!job || job.status === "failed")) {
    return (
      <div className="space-y-4">
        <div className="card border-red-200 bg-red-50 p-6 text-sm text-[var(--danger)]">{error}</div>
        <Link href="/" className="inline-flex rounded-lg border border-[var(--line)] bg-white px-4 py-2 text-sm">
          Try Another Document
        </Link>
      </div>
    );
  }

  if (!job) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">Job not found.</div>;
  }

  if (job.status === "processing") {
    return (
      <ProcessingSpinner processed={job.progress.pages_processed} total={job.progress.total_pages} />
    );
  }

  if (!job.result) {
    return <div className="card p-8 text-center text-sm text-[var(--muted)]">No extraction output available.</div>;
  }

  return (
    <main className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Extraction Result</h1>
        <Link href="/" className="rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-sm">
          Try Another Document
        </Link>
      </div>

      <SplitPane
        left={<DocumentViewer fileUrl={fileUrl} mimeType={job.mime_type ?? null} totalPages={job.progress.total_pages} />}
        right={<ExtractionResults result={job.result} />}
      />
    </main>
  );
}
