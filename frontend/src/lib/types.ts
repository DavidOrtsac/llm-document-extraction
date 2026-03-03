export type SchemaType = "auto" | "ledger" | "invoice" | "receipt" | "form" | "general";

export interface ExtractSubmissionResponse {
  job_id: string;
  status: "processing" | "completed" | "failed";
}

export interface ExtractedField {
  value: string | number | null;
  confidence: number;
}

export interface ExtractionPageResult {
  page_number: number;
  data: Record<string, unknown>;
  validation: Record<string, boolean>;
  flags: string[];
}

export interface ExtractionResult {
  job_id: string;
  status: "completed" | "failed" | "processing";
  processing_time_ms: number;
  model_used: string;
  document_type: string;
  data: Record<string, unknown>;
  validation: Record<string, boolean>;
  flags: string[];
  overall_confidence: number;
  saved_receipt_id?: string | null;
  pages?: ExtractionPageResult[];
}

export interface JobResponse {
  job_id: string;
  status: "processing" | "completed" | "failed";
  progress: {
    pages_processed: number;
    total_pages: number;
  };
  result: ExtractionResult | null;
  error: string | null;
  file_name?: string | null;
  file_url?: string | null;
  mime_type?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface HistoryItem {
  job_id: string;
  timestamp: string;
  document_type: string;
  filename: string;
  confidence: number;
  status: string;
}

export interface SchemaDefinition {
  name: string;
  description: string;
  fields: string[];
}

export interface ReceiptVaultItem {
  receipt_id: string;
  job_id: string;
  saved_at: string;
  merchant_name: string | null;
  receipt_date: string | null;
  total_amount: number | null;
  currency: string | null;
  payment_method: string | null;
  item_count: number;
  confidence: number;
  file_name: string | null;
  file_url: string | null;
}

export interface ReceiptVaultDetail extends ReceiptVaultItem {
  data: Record<string, unknown>;
}

export interface LedgerVaultItem {
  ledger_id: string;
  job_id: string;
  saved_at: string;
  ledger_name: string | null;
  organization_name: string | null;
  statement_date: string | null;
  period_start: string | null;
  period_end: string | null;
  currency: string | null;
  total_debits: number | null;
  total_credits: number | null;
  closing_balance: number | null;
  entry_count: number;
  confidence: number;
  file_name: string | null;
  file_url: string | null;
}

export interface LedgerVaultDetail extends LedgerVaultItem {
  data: Record<string, unknown>;
}

export interface LedgerRunningItem {
  item_id: string;
  ledger_id: string;
  job_id: string;
  entry_date: string | null;
  description: string;
  reference: string | null;
  account_name: string;
  category: string;
  debit: number;
  credit: number;
  amount: number;
  running_balance: number | null;
  confidence: number;
  created_at: string;
}

export interface LedgerCategorySummary {
  category: string;
  debit_total: number;
  credit_total: number;
  net_total: number;
  entry_count: number;
}

export interface LedgerRunningTotals {
  debit_total: number;
  credit_total: number;
  net_total: number;
  entry_count: number;
}

export interface LedgerRunningList {
  items: LedgerRunningItem[];
  categories: LedgerCategorySummary[];
  totals: LedgerRunningTotals;
}
