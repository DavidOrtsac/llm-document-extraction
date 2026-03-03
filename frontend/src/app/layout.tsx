import type { Metadata } from "next";
import Link from "next/link";
import { Space_Grotesk, IBM_Plex_Mono } from "next/font/google";

import "./globals.css";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-main"
});

const plexMono = IBM_Plex_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  weight: ["400", "500"]
});

export const metadata: Metadata = {
  title: "LLM OCR",
  description: "One-call OCR extraction with GPT-5.2 structured outputs"
};

const navItems = [
  { href: "/", label: "Upload" },
  { href: "/ledgers", label: "Ledgers" },
  { href: "/receipts", label: "Receipts" },
  { href: "/history", label: "History" },
  { href: "/docs", label: "API Docs" }
];

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${spaceGrotesk.variable} ${plexMono.variable}`}>
      <body>
        <div className="mx-auto min-h-screen w-full max-w-[1320px] px-4 pb-8 pt-6 sm:px-6 lg:px-10">
          <header className="card mb-6 flex flex-wrap items-center justify-between gap-4 px-5 py-4">
            <Link href="/" className="flex items-center gap-3">
              <span className="rounded-md bg-[var(--ink)] px-2 py-1 font-mono text-xs tracking-wider text-white">
                GPT-5.2
              </span>
              <div>
                <p className="text-lg font-semibold tracking-tight">LLM OCR</p>
                <p className="text-xs text-[var(--muted)]">Financial ledgers first. Other docs in the background.</p>
              </div>
            </Link>
            <nav className="flex items-center gap-2 text-sm">
              {navItems.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className="rounded-full border border-[var(--line)] bg-white/75 px-3 py-1.5 text-[var(--ink)] transition hover:-translate-y-0.5 hover:border-[var(--accent)] hover:text-[var(--accent-strong)]"
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}
