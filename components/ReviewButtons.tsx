"use client";

import { useState } from "react";
import { api } from "@/lib/api";

/** Human-in-the-loop review control for an event or insight. */
export function ReviewButtons({
  kind,
  id,
  status,
  onChanged,
}: {
  kind: "event" | "insight";
  id: string;
  status: string;
  onChanged?: (newStatus: string) => void;
}) {
  const [current, setCurrent] = useState(status);
  const [busy, setBusy] = useState(false);

  async function decide(next: string) {
    if (busy || current === next) return;
    setBusy(true);
    try {
      await api.post(`/api/review/${kind}/${id}`, { review_status: next, reviewer_note: "" });
      setCurrent(next);
      onChanged?.(next);
    } catch (e) {
      // keep prior state on failure
      console.error(e);
    } finally {
      setBusy(false);
    }
  }

  if (current === "context_only") {
    return <span className="text-xs text-sky-600">context only</span>;
  }

  return (
    <div className="inline-flex overflow-hidden rounded-lg border border-slate-200">
      <button
        className={`px-2.5 py-1 text-xs font-medium transition ${
          current === "approved" ? "bg-emerald-600 text-white" : "bg-white text-ink-soft hover:bg-emerald-50"
        }`}
        disabled={busy}
        onClick={() => decide("approved")}
      >
        Approve
      </button>
      <button
        className={`border-l border-slate-200 px-2.5 py-1 text-xs font-medium transition ${
          current === "pending" ? "bg-amber-500 text-white" : "bg-white text-ink-soft hover:bg-amber-50"
        }`}
        disabled={busy}
        onClick={() => decide("pending")}
      >
        Pending
      </button>
      <button
        className={`border-l border-slate-200 px-2.5 py-1 text-xs font-medium transition ${
          current === "rejected" ? "bg-rose-600 text-white" : "bg-white text-ink-soft hover:bg-rose-50"
        }`}
        disabled={busy}
        onClick={() => decide("rejected")}
      >
        Reject
      </button>
    </div>
  );
}
