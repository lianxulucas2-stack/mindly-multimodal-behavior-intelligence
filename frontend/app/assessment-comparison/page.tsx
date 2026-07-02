"use client";

import { useApi } from "@/lib/useApi";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { Card, EmptyState, ErrorState, InfoNote, Loading } from "@/components/ui";

const BAND_STYLE: Record<string, { label: string; cls: string }> = {
  relative_weakness: { label: "Relative weakness", cls: "bg-rose-50 text-rose-700" },
  relative_strength: { label: "Relative strength", cls: "bg-emerald-50 text-emerald-700" },
  typical_for_profile: { label: "Typical for profile", cls: "bg-slate-100 text-slate-600" },
};

const ALIGN_STYLE: Record<string, { label: string; cls: string }> = {
  aligned_concern: { label: "Aligned — concern", cls: "bg-rose-50 text-rose-700 border-rose-200" },
  aligned_strength: { label: "Aligned — strength", cls: "bg-emerald-50 text-emerald-700 border-emerald-200" },
  consistent_typical: { label: "Consistent — typical", cls: "bg-slate-50 text-slate-600 border-slate-200" },
  mixed: { label: "Mixed signals", cls: "bg-amber-50 text-amber-700 border-amber-200" },
};

const STATUS_STYLE: Record<string, string> = {
  concern: "text-rose-600",
  strength: "text-emerald-600",
  typical: "text-ink-faint",
  insufficient_data: "text-slate-400",
};

function ComparisonView({ studentId }: { studentId: string }) {
  const { data, loading, error } = useApi<any>(`/api/students/${studentId}/assessment-comparison`, [studentId]);

  if (error) return <ErrorState message={error} />;
  if (loading || !data) return <Loading label="Comparing signals to assessment…" />;
  if (!data.assessment) return <EmptyState title={data.note || "No assessment to compare against"} />;

  return (
    <div className="space-y-5">
      <InfoNote>
        This view relates <b>automated behavioral signals</b> to the imported mock adaptive-assessment
        scores. Alignment means the automated data points the same direction as the assessment — a
        convergence check for clinician review, never a score or a diagnosis. Discrepancies are as
        informative as agreements.
      </InfoNote>

      <div className="space-y-4">
        {data.domains.map((d: any) => {
          const band = BAND_STYLE[d.profile_band] || BAND_STYLE.typical_for_profile;
          const align = ALIGN_STYLE[d.alignment] || ALIGN_STYLE.mixed;
          return (
            <Card key={d.domain} className={`border-l-4 ${align.cls}`}>
              <div className="p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <h3 className="text-base font-semibold capitalize text-ink">{d.domain.replace(/_/g, " ")}</h3>
                    <span className={`pill ${band.cls}`}>{band.label}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="text-right">
                      <div className="label">Mock score</div>
                      <div className="text-2xl font-semibold tabular-nums text-ink">{d.mock_score}</div>
                    </div>
                    <span className={`pill border ${align.cls}`}>{align.label}</span>
                  </div>
                </div>

                <div className="mt-4 overflow-hidden rounded-lg border border-slate-100">
                  <table className="w-full text-sm">
                    <thead className="bg-surface-sunk text-xs text-ink-faint">
                      <tr>
                        <th className="px-3 py-2 text-left font-medium">Automated signal</th>
                        <th className="px-3 py-2 text-right font-medium">Value</th>
                        <th className="px-3 py-2 text-right font-medium">Cohort median</th>
                        <th className="px-3 py-2 text-right font-medium">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {d.signals.map((s: any) => (
                        <tr key={s.name}>
                          <td className="px-3 py-2 text-ink-soft">{s.label}</td>
                          <td className="px-3 py-2 text-right font-mono tabular-nums text-ink">
                            {s.value ?? "—"}
                          </td>
                          <td className="px-3 py-2 text-right font-mono tabular-nums text-ink-faint">
                            {s.cohort_median ?? "—"}
                          </td>
                          <td className={`px-3 py-2 text-right font-medium ${STATUS_STYLE[s.status] || "text-ink-faint"}`}>
                            {s.status.replace("_", " ")}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <p className="mt-4 rounded-lg bg-surface-muted p-3 text-sm leading-relaxed text-ink-soft">
                  {d.narrative}
                </p>
              </div>
            </Card>
          );
        })}
      </div>

      <p className="text-xs text-ink-faint">{data.note}</p>
    </div>
  );
}

export default function AssessmentComparisonPage() {
  return (
    <div>
      <PageHeader
        title="Assessment Comparison"
        subtitle="How automated behavioral signals align (or don't) with the imported mock adaptive-behavior domains."
      />
      <StudentScope>{(sid) => <ComparisonView studentId={sid} />}</StudentScope>
    </div>
  );
}
