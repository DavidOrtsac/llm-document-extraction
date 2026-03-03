import {
  ExtractSubmissionResponse,
  HistoryItem,
  JobResponse,
  LedgerRunningList,
  LedgerVaultDetail,
  LedgerVaultItem,
  ReceiptVaultDetail,
  ReceiptVaultItem,
  SchemaDefinition,
  SchemaType
} from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export function apiBase() {
  return API_BASE;
}

export function absoluteFileUrl(path: string | null | undefined): string | null {
  if (!path) {
    return null;
  }

  if (path.startsWith("http://") || path.startsWith("https://")) {
    return path;
  }

  return `${API_BASE}${path}`;
}

export async function extractDocument(params: {
  file: File;
  schema: SchemaType;
  language?: string;
}): Promise<ExtractSubmissionResponse> {
  const formData = new FormData();
  formData.append("file", params.file);
  formData.append("schema", params.schema);
  formData.append("language", params.language ?? "en");

  const response = await fetch(`${API_BASE}/api/v1/extract`, {
    method: "POST",
    body: formData
  });

  const data = await parseResponse<{ job_id: string; status: string }>(response);
  return {
    job_id: data.job_id,
    status: (data.status as ExtractSubmissionResponse["status"]) ?? "processing"
  };
}

export async function getJob(jobId: string): Promise<JobResponse> {
  const response = await fetch(`${API_BASE}/api/v1/jobs/${jobId}`, {
    method: "GET",
    cache: "no-store"
  });

  return parseResponse<JobResponse>(response);
}

export async function getHistory(): Promise<HistoryItem[]> {
  const response = await fetch(`${API_BASE}/api/v1/history`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<HistoryItem[]>(response);
}

export async function getSchemas(): Promise<SchemaDefinition[]> {
  const response = await fetch(`${API_BASE}/api/v1/schemas`, {
    method: "GET",
    cache: "force-cache"
  });
  return parseResponse<SchemaDefinition[]>(response);
}

export async function getReceiptVault(): Promise<ReceiptVaultItem[]> {
  const response = await fetch(`${API_BASE}/api/v1/receipts`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<ReceiptVaultItem[]>(response);
}

export async function getReceiptVaultDetail(receiptId: string): Promise<ReceiptVaultDetail> {
  const response = await fetch(`${API_BASE}/api/v1/receipts/${receiptId}`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<ReceiptVaultDetail>(response);
}

export async function getLedgerVault(): Promise<LedgerVaultItem[]> {
  const response = await fetch(`${API_BASE}/api/v1/ledgers`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<LedgerVaultItem[]>(response);
}

export async function getLedgerVaultDetail(ledgerId: string): Promise<LedgerVaultDetail> {
  const response = await fetch(`${API_BASE}/api/v1/ledgers/${ledgerId}`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<LedgerVaultDetail>(response);
}

export async function getLedgerRunningList(params?: { category?: string; limit?: number }): Promise<LedgerRunningList> {
  const search = new URLSearchParams();
  if (params?.category) {
    search.set("category", params.category);
  }
  if (params?.limit) {
    search.set("limit", String(params.limit));
  }

  const query = search.toString();
  const response = await fetch(`${API_BASE}/api/v1/ledgers/running-list${query ? `?${query}` : ""}`, {
    method: "GET",
    cache: "no-store"
  });
  return parseResponse<LedgerRunningList>(response);
}

async function parseResponse<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => ({} as Record<string, unknown>));

  if (!response.ok) {
    const detail = typeof data?.detail === "string" ? data.detail : "Request failed";
    throw new Error(detail);
  }

  return data as T;
}
