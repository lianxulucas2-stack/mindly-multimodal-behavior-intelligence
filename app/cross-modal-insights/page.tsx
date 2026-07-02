"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { MODALITY_LABELS, type Insight } from "@/types";
import { ReviewButtons } from "@/components/ReviewButtons";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { ConfidenceBadge, DomainBadge, EmptyState, ErrorState, InfoNote, Loading, NotDiagnosticBanner } from "@/components/ui";

function InsightCard({ insight, onReviewed }: { insight: Insight; onReviewed: () => void }) {
  const stats = Object.entries(insight.statistics || {}).filter(
    ([, v]) => typeof v === "number" || typeof v === "string",
  );
  return (
    <div className="card">
      <div className="card-pad">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="text-base font-semibold text-ink">{insight.title}</h3>
              <ConfidenceBadge confidence={insight.confidence} />
              <span className="pill bg-slate-100 text-slate-600">{insight.analysis_type.replace(/_/g, " ")}</span>
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {insight.domains.map((d) => (
                <DomainBadge key={d} domain={d} />
              ))}
            </div>
          </div>
          <ReviewButtons kind="insight" id={insight.insight_id} status={insight.review_status} onChanged={onReviewed} />
        </div>

        <p className="mt-3 text-sm leading-relaxed text-ink-soft">{insight.summary}</p>

        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <div>
            <div className="label mb-1.5">Evidence</div>
            <ul className="space-y-1.5">
              {insight.evidence.slice(0, 6).map((e, i) => (
                <li key={i} className="flex gap-2 text-xs text-ink-faint">
                  <span className="font-mono text-[10px] text-slate-400">{e.date}</span>
                  <span className="text-ink-soft">{e.signal}</span>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <div className="label mb-1.5">Statistics behind the text</div>
            <div className="rounded-lg bg-surface-sunk p-2.5">
              <table className="w-full text-xs">
                <tbody>
                  {stats.map(([k, v]) => (
                    <tr key={k}>
                      <td className="py-0.5 pr-3 text-ink-faint">{k.replace(/_/g, " ")}</td>
                      <td className="py-0.5 text-right font-mono tabular-nums text-ink">{String(v)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-1.5">
          {insight.data_sources.map((s) => (
            <span key={s} className="pill bg-brand-50 text-brand-700">
              {MODALITY_LABELS[s] || s.replace(/_/g, " ")}
            </span>
          ))}
        </div>
      </div>

      <div className="border-t border-slate-100 bg-surface-muted px-5 py-3">
        <div className="text-xs">
          <span className="font-medium text-ink-soft">Recommended review action: </span>
          <span className="text-ink-faint">{insight.recommended_review_action}</span>
        </div>
        <details className="mt-2">
          <summary className="cursor-pointer text-xs font-medium text-ink-faint">Limitations</summary>
          <ul className="mt-1.5 space-y-0.5 pl-4 text-xs text-ink-faint">
            {insight.limitations.map((l) => (
              <li key={l} className="list-disc">{l}</li>
            ))}
          </ul>
        </details>
      </div>
    </div>
  );
}

function InsightList({ studentId }: { studentId: string }) {
  const { data, loading, error, reload } = useApi<Insight[]>(
    `/api/students/${studentId}/insights`,
    [studentId],
  );
  const [regenerating, setRegen] = useState(false);

  async function regenerate() {
    setRegen(true);
    try {
      await api.post("/api/analysis/regenerate");
      reload();
    } finally {
      setRegen(false);
    }
  }

  if (error) return <ErrorState message={error} />;
  if (loading || !data) return <Loading label="Computing cross-modal insights…" />;

  const ordered = [...data].sort((a, b) => {
    const rank = { moderate: 0, high: 0, low: 1 } as Record<string, number>;
    return (rank[a.confidence] ?? 1) - (rank[b.confidence] ?? 1);
  });

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-ink-faint">
          {data.length} generated insight{data.length === 1 ? "" : "s"} · grounded in explicit statistics
        </p>
        <button className="btn" onClick={regenerate} disabled={regenerating}>
          {regenerating ? "Recomputing…" : "↻ Recompute insights"}
        </button>
      </div>
      <InfoNote>
        Every insight is generated by an explicit, inspectable statistical engine (baseline deviations,
        within-person correlations, lagged associations) — not by an LLM. Confidence labels are
        deliberately conservative; all findings require clinician interpretation.
      </InfoNote>
      {ordered.length ? (
        ordered.map((i) => <InsightCard key={i.insight_id} insight={i} onReviewed={reload} />)
      ) : (
        <EmptyState title="No insights for this student yet" />
      )}
    </div>
  );
}

export default function CrossModalInsightsPage() {
  return (
    <div>
      <PageHeader
        title="Cross-Modal Insights"
        subtitle="Generated analysis cards relating signals across modalities and to adaptive-functioning domains."
      />
      <div className="mb-5">
        <NotDiagnosticBanner />
      </div>
      <StudentScope>{(sid) => <InsightList studentId={sid} />}</StudentScope>
    </div>
  );
}
