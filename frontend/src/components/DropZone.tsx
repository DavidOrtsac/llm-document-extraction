"use client";

import { ChangeEvent, DragEvent, useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

interface DropZoneProps {
  file: File | null;
  onFileChange: (file: File | null) => void;
  onError: (message: string | null) => void;
}

const ALLOWED_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "tif", "tiff", "pdf"];

export function DropZone({ file, onFileChange, onError }: DropZoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const processFile = (incoming: File | undefined) => {
    if (!incoming) {
      return;
    }

    const extension = incoming.name.split(".").pop()?.toLowerCase() ?? "";
    if (!ALLOWED_EXTENSIONS.includes(extension)) {
      onError("Unsupported format. Use JPEG, PNG, WebP, TIFF, or PDF.");
      return;
    }

    if (incoming.size > 20 * 1024 * 1024) {
      onError("File exceeds 20MB limit.");
      return;
    }

    onError(null);
    onFileChange(incoming);
  };

  const onInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    processFile(event.target.files?.[0]);
  };

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    processFile(event.dataTransfer.files?.[0]);
  };

  return (
    <div
      role="button"
      tabIndex={0}
      onClick={() => inputRef.current?.click()}
      onDragEnter={(event) => {
        event.preventDefault();
        setIsDragging(true);
      }}
      onDragOver={(event) => event.preventDefault()}
      onDragLeave={(event) => {
        event.preventDefault();
        setIsDragging(false);
      }}
      onDrop={onDrop}
      className={`card cursor-pointer border-2 border-dashed p-8 text-center transition ${
        isDragging ? "border-[var(--accent)] bg-white" : "border-[var(--line)] bg-white/50"
      }`}
    >
      <input
        ref={inputRef}
        className="hidden"
        type="file"
        accept=".jpg,.jpeg,.png,.webp,.tif,.tiff,.pdf"
        onChange={onInputChange}
      />
      <UploadCloud className="mx-auto mb-3 h-10 w-10 text-[var(--accent-strong)]" />
      <p className="text-base font-medium">Drag and drop a document</p>
      <p className="mt-1 text-sm text-[var(--muted)]">or click to upload (max 20MB)</p>
      {file ? (
        <p className="mt-4 rounded-lg border border-[var(--line)] bg-white px-3 py-2 text-sm text-[var(--ink)]">
          Selected: <strong>{file.name}</strong>
        </p>
      ) : null}
    </div>
  );
}
