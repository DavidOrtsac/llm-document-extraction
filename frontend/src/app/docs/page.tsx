import { apiBase } from "@/lib/api";

const pythonExample = `import requests\n\nurl = "${apiBase()}/api/v1/extract"\nwith open("invoice.png", "rb") as f:\n    resp = requests.post(\n        url,\n        files={"file": f},\n        data={"schema": "invoice", "language": "en"},\n        timeout=60,\n    )\nprint(resp.json())`;

const jsExample = `const form = new FormData();\nform.append("file", fileInput.files[0]);\nform.append("schema", "auto");\n\nconst res = await fetch("${apiBase()}/api/v1/extract", {\n  method: "POST",\n  body: form\n});\nconsole.log(await res.json());`;

const curlExample = `curl -X POST "${apiBase()}/api/v1/extract" \\\n  -F "file=@receipt.jpg" \\\n  -F "schema=receipt"`;

export default function DocsPage() {
  return (
    <main className="space-y-4">
      <section className="card p-6">
        <h1 className="text-2xl font-semibold">API Reference</h1>
        <p className="mt-2 text-sm text-[var(--muted)]">No auth for prototype mode. All endpoints return JSON. Model: gpt-5.2.</p>
      </section>

      <section className="card p-6">
        <h2 className="text-lg font-semibold">Endpoints</h2>
        <ul className="mt-3 space-y-2 text-sm">
          <li>
            <code>POST /api/v1/extract</code> upload image/PDF and extract structured data.
          </li>
          <li>
            <code>GET /api/v1/jobs/{`{job_id}`}</code> poll async job status.
          </li>
          <li>
            <code>GET /api/v1/schemas</code> list supported extraction schemas.
          </li>
          <li>
            <code>GET /api/v1/history</code> list previous extractions.
          </li>
          <li>
            <code>GET /api/v1/receipts</code> list auto-saved receipt vault entries.
          </li>
          <li>
            <code>GET /api/v1/receipts/{`{receipt_id}`}</code> get one saved receipt with full payload.
          </li>
          <li>
            <code>GET /api/v1/health</code> health check.
          </li>
        </ul>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <CodeCard title="Python" code={pythonExample} />
        <CodeCard title="JavaScript" code={jsExample} />
        <CodeCard title="curl" code={curlExample} />
      </section>

      <section className="card p-6">
        <button type="button" className="rounded-lg bg-[var(--ink)] px-4 py-2 text-sm font-semibold text-white">
          Get API Key
        </button>
      </section>
    </main>
  );
}

function CodeCard({ title, code }: { title: string; code: string }) {
  return (
    <div className="card overflow-hidden">
      <div className="border-b border-[var(--line)] px-4 py-2 text-sm font-semibold">{title}</div>
      <pre className="overflow-auto bg-slate-900 p-4 text-xs text-slate-100">{code}</pre>
    </div>
  );
}
