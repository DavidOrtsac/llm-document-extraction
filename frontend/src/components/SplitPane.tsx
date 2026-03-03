"use client";

import { ReactNode, useEffect, useRef, useState } from "react";

interface SplitPaneProps {
  left: ReactNode;
  right: ReactNode;
}

export function SplitPane({ left, right }: SplitPaneProps) {
  const [ratio, setRatio] = useState(0.5);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const draggingRef = useRef(false);

  useEffect(() => {
    const onMove = (event: PointerEvent) => {
      if (!draggingRef.current || !containerRef.current) {
        return;
      }
      const bounds = containerRef.current.getBoundingClientRect();
      const next = (event.clientX - bounds.left) / bounds.width;
      setRatio(Math.min(0.8, Math.max(0.2, next)));
    };

    const onUp = () => {
      draggingRef.current = false;
    };

    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);

    return () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
  }, []);

  return (
    <div ref={containerRef} className="grid gap-3 lg:grid-cols-[1fr_auto_1fr]" style={{ gridTemplateColumns: `minmax(0, ${ratio}fr) auto minmax(0, ${1 - ratio}fr)` }}>
      <div className="min-h-[520px]">{left}</div>
      <button
        type="button"
        aria-label="Resize panes"
        onPointerDown={() => {
          draggingRef.current = true;
        }}
        className="hidden w-3 cursor-col-resize rounded-full bg-[var(--line)] lg:block"
      />
      <div className="min-h-[520px]">{right}</div>
    </div>
  );
}
