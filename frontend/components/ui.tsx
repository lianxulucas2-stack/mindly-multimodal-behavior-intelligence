"use client";

import { DOMAIN_COLORS, DOMAIN_LABELS } from "@/types";
import type { ReactNode } from "react";

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`card ${className}`}>{children}</div>;
}

export function CardPad({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`card card-pad ${className}`}>{children}</div>;
}

export function SectionTitle({
  title,
  subtitle,
  right,
}: {
  title: string;
  subtitle?: string;
  right?: ReactNode;
}) {
  return (
    <div className="mb-4 flex items-start justify-between gap-4">
      <div>
        <h2 className="text-lg font-semibold text-ink">{title}</h2>
        {subtitle && <p className="mt-0.5 text-sm text-ink-faint">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}

export function Stat({ label, value, hint }: { label: string; value: ReactNode; hint?: string }) {
  return (
    <div>
      <div className="label">{label}</div>
      <div className="stat mt-1">{value}</div>
      {hint && <div className="mt-0.5 text-xs text-ink-faint">{hint}</div>}
    </div>
  );
}

export function DomainBadge({ domain }: { domain: string }) {
  const color = DOMAIN_COLORS[domain] || "#64748b";
  return (
    <span
      className="pill"
      style={{ backgroundColor: `${color}18`, color }}
    >
      <span className="h-1.5 w-1.5 rounded-full" style={{ backgroundColor: color }} />
      {DOMAIN_LABELS[domain] || domain}
    </span>
  );
}

export function ConfidenceBadge({ confidence }: { confidence: number | string }) {
  let label: string;
  let cls: string;
  if (typeof confidence === "number") {
    label = `${Math.round(confidence * 100)}%`;
    cls =
      confidence >= 0.8
        ? "bg-emerald-50 text-emerald-700"
        : confidence >= 0.6
          ? "bg-amber-50 text-amber-700"
          : "bg-slate-100 text-slate-600";
  } else {
    label = confidence;
    cls =
      confidence === "high"
        ? "bg-emerald-50 text-emerald-700"
        : confidence === "moderate"
          ? "bg-amber-50 text-amber-700"
          : "bg-slate-100 text-slate-600";
  }
  return <span className={`pill ${cls}`}>{label}</span>;
}

const REVIEW_STYLES: Record<string, string> = {
  pending: "bg-amber-50 text-amber-700",
  approved: "bg-emerald-50 text-emerald-700",
  rejected: "bg-rose-50 text-rose-700",
  context_only: "bg-sky-50 text-sky-700",
};

export function ReviewBadge({ status }: { status: string }) {
  return (
    <span className={`pill ${REVIEW_STYLES[status] || "bg-slate-100 text-slate-600"}`}>
      {status.replace("_", " ")}
    </span>
  );
}

export function Loading({ label = "Loading…" }: { label?: string }) {
  return (
    <div className="flex items-center gap-3 py-10 text-sm text-ink-faint">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-brand-600" />
      {label}
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="card card-pad border-rose-200 bg-rose-50/50">
      <p className="text-sm font-medium text-rose-700">Could not load data</p>
      <p className="mt-1 text-sm text-rose-600">{message}</p>
      <p className="mt-3 text-xs text-rose-500">
        Is the backend running at <code>{process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000"}</code>?
        Start it with <code>uvicorn app.main:app --reload</code> in <code>backend/</code>.
      </p>
    </div>
  );
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="card card-pad text-center text-sm text-ink-faint">
      <p className="font-medium text-ink-soft">{title}</p>
      {hint && <p className="mt-1">{hint}</p>}
    </div>
  );
}

export function InfoNote({ children, tone = "info" }: { children: ReactNode; tone?: "info" | "warn" }) {
  const cls =
    tone === "warn"
      ? "border-amber-200 bg-amber-50 text-amber-800"
      : "border-slate-200 bg-surface-sunk text-ink-soft";
  return (
    <div className={`rounded-lg border px-3.5 py-2.5 text-xs leading-relaxed ${cls}`}>{children}</div>
  );
}

export function NotDiagnosticBanner() {
  return (
    <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-2.5 text-xs text-amber-800">
      <span className="font-semibold">Not a diagnostic tool.</span>{" "}
      Signals shown here are for human review only. They do not diagnose ASD, do not replace
      standardized assessment or clinical judgment, and require clinician interpretation.
    </div>
  );
}

export function Skeleton({ className = "" }: { className?: string }) {
  return <div className={`animate-pulse rounded bg-surface-sunk ${className}`} />;
}
