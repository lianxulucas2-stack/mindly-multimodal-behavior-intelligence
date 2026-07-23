"use client";

import { useApi } from "@/lib/useApi";
import type { Correlation, LaggedResult } from "@/types";
import { CorrelationHeatmap, ScatterPlot } from "@/components/charts";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { Card, CardPad, EmptyState, ErrorState, InfoNote, Loading, NotDiagnosticBanner, Stat } from "@/components/ui";

interface AnalyticsData {
  correlations: Correlation[];
  lagged: LaggedResult[];
  matrix: { metrics: string[]; labels: string[]; matrix: (number | null)[][]; n_days: number; method?: string } | null;
  scatter: { date: string; x: number; y: number }[];
  kpis: { days_analyzed: number; pairs_tested: number; notable_associations: number; lagged_tests: number };
  method_note?: string;
}

const SOURCE_OF: Record<string, string> = {
  sleep_hours_prev: "⌚", sleep_consistency: "⌚", routine_consistency: "⌚", steps: "⌚",
  exercise_minutes: "⌚", elevated_hr_periods: "⌚", hrv_sdnn: "⌚",
  evt_initiated_conversation: "❝", evt_peer_interaction: "❝",
  evt_transition_difficulty: "▤", evt_dysregulation_report: "▤",
  evt_morning_routine_difficulty: "▤", evt_expressed_frustration: "❝",
  evt_routine_completion: "▤",
};

function StrengthBar({ r }: { r: number }) {
  const width = Math.min(100, Math.abs(r) * 100);
  const color = r >= 0 ? "#dc2626" : "#2563eb";
  return (
    <div className="h-2 w-full rounded-full bg-surface-sunk">
      <div className="h-2 rounded-full" style={{ width: `${width}%`, backgroundColor: color }} />
    </div>
  );
}

function AnalyticsView({ studentId }: { studentId: string }) {
  const { data, loading, error } = useApi<AnalyticsData>(
    `/api/students/${studentId}/cross-modal-analysis`,
    [studentId],
  );

  if (error) return <ErrorState message={error} />;
  if (loading || !data) return <Loading label="Computing cross-source statistics…" />;
  if (!data.matrix || !data.matrix.labels.length) {
    return <EmptyState title="Not enough daily data for correlation analysis" />;
  }

  const ranked = [...data.correlations].sort(
    (a, b) => Math.abs(b.pearson_r) - Math.abs(a.pearson_r),
  );

  return (
    <div className="space-y-5">
      <NotDiagnosticBanner />

      {/* KPIs */}
      <Card>
        <div className="grid grid-cols-2 gap-4 p-5 sm:grid-cols-4">
          <Stat label="Days analyzed" value={data.kpis.days_analyzed} />
          <Stat label="Signal pairs tested" value={data.kpis.pairs_tested} hint="Pearson, all sources" />
          <Stat label="Notable associations" value={data.kpis.notable_associations} hint="|r| ≥ 0.25" />
          <Stat label="Lagged tests" value={data.kpis.lagged_tests} hint="does A precede B?" />
        </div>
      </Card>

      {/* Correlation matrix */}
      <CardPad>
        <div className="mb-1 flex items-center justify-between">
          <div className="label">Within-person Pearson correlation matrix</div>
          <span className="text-xs text-ink-faint">n = {data.matrix.n_days} days</span>
        </div>
        <p className="mb-4 text-xs text-ink-faint">{data.matrix.method}</p>
        <CorrelationHeatmap labels={data.matrix.labels} matrix={data.matrix.matrix} />
        <div className="mt-3 flex items-center gap-4 text-[11px] text-ink-faint">
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded" style={{ background: "rgba(37,99,235,0.8)" }} /> negative
          </span>
          <span className="flex items-center gap-1">
            <span className="h-3 w-3 rounded" style={{ background: "rgba(220,38,38,0.8)" }} /> positive
          </span>
          <span>⌚ Apple Watch · ❝ Speech/session · ▤ Caregiver notes</span>
        </div>
      </CardPad>

      {/* Top connections */}
      <CardPad>
        <div className="label mb-3">Strongest cross-source connections</div>
        <div className="space-y-3">
          {ranked.slice(0, 6).map((c, idx) => (
            <div key={`${c.x}-${c.y}`} className="flex items-center gap-3">
              <span className="w-5 text-right text-sm font-semibold text-ink-faint">{idx + 1}</span>
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate text-sm text-ink-soft">
                    {SOURCE_OF[c.x] || "·"} × {SOURCE_OF[c.y] || "·"} {c.description}
                  </span>
                  <span className="shrink-0 font-mono text-sm tabular-nums text-ink">
                    r = {c.pearson_r >= 0 ? "+" : ""}{c.pearson_r.toFixed(2)}
                  </span>
                </div>
                <div className="mt-1 flex items-center gap-2">
                  <div className="flex-1"><StrengthBar r={c.pearson_r} /></div>
                  <span className="shrink-0 text-[11px] text-ink-faint">
                    n = {c.n_days} · {c.strength} · ρ = {c.spearman_rho.toFixed(2)}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
        <div className="mt-4">
          <InfoNote>
            <b>Why one statistic isn't enough:</b> linear correlation can miss threshold effects.
            For this cohort, sleep × transition difficulty can show r ≈ 0 while the lagged analysis
            below still finds difficulty far more likely on days <em>after</em> below-baseline sleep.
            Both tests run automatically on every pair we track.
          </InfoNote>
        </div>
      </CardPad>

      {/* Scatter + lagged detail */}
      <div className="grid gap-4 lg:grid-cols-2">
        <CardPad>
          <div className="label mb-1">Previous-night sleep × next-day difficulty events</div>
          <ScatterPlot
            data={data.scatter.map((p) => ({ x: p.x, y: p.y, name: p.date }))}
            xLabel="sleep the night before (h)"
            yLabel="difficulty events"
            height={280}
          />
        </CardPad>
        <div className="space-y-4">
          {data.lagged.length ? (
            data.lagged.map((l) => (
              <CardPad key={l.description}>
                <div className="label mb-2">{l.description}</div>
                <div className="overflow-hidden rounded-lg bg-surface-sunk p-3">
                  <table className="w-full text-xs">
                    <tbody>
                      {[
                        ["Rate after trigger", `${(l.rate_after_cause * 100).toFixed(0)}%`],
                        ["Rate otherwise", `${(l.rate_otherwise * 100).toFixed(0)}%`],
                        ["Rate ratio", l.rate_ratio === null ? "—" : `${l.rate_ratio}×`],
                        ["Co-occurrences", l.co_occurrence_dates.length],
                        ["Days after trigger / other", `${l.n_days_after_cause} / ${l.n_days_otherwise}`],
                        ["Lag", `${l.lag_days} day${l.lag_days === 1 ? "" : "s"}`],
                      ].map(([k, v]) => (
                        <tr key={String(k)}>
                          <td className="py-0.5 pr-3 text-ink-faint">{k}</td>
                          <td className="py-0.5 text-right font-mono tabular-nums text-ink">{v}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="mt-2 text-[11px] text-ink-faint">{l.caution}</p>
              </CardPad>
            ))
          ) : (
            <EmptyState title="No lagged associations computed" />
          )}
        </div>
      </div>

      <p className="text-xs text-ink-faint">{data.method_note}</p>
    </div>
  );
}

export default function AnalyticsPage() {
  return (
    <div>
      <PageHeader
        title="Analytics — Cross-Source Connections"
        subtitle="Pearson correlations, the full metric matrix, and lagged associations connecting Apple Watch, session, and caregiver data."
      />
      <StudentScope>{(sid) => <AnalyticsView studentId={sid} />}</StudentScope>
    </div>
  );
}
