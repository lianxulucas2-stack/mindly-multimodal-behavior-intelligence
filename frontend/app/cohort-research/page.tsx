"use client";

import { useApi } from "@/lib/useApi";
import { BarGroup, CorrelationHeatmap, ScatterPlot } from "@/components/charts";
import { CardPad, EmptyState, ErrorState, InfoNote, Loading } from "@/components/ui";

function firstName(n: string) {
  return n.split(" ")[0];
}

export default function CohortResearchPage() {
  const overview = useApi<any>("/api/cohort/overview");
  const matrix = useApi<any>("/api/cohort/correlation-matrix");
  const patterns = useApi<any>("/api/cohort/domain-patterns");

  const err = overview.error || matrix.error || patterns.error;
  if (err) return <ErrorState message={err} />;
  if (overview.loading || matrix.loading || patterns.loading || !overview.data || !patterns.data) {
    return (
      <div>
        <h1 className="text-2xl font-semibold text-ink">Cohort Research Dashboard</h1>
        <Loading label="Computing cohort statistics…" />
      </div>
    );
  }

  const students = overview.data.students;
  const behaviorData = patterns.data.behavior_frequency.map((b: any) => ({ ...b, name: firstName(b.name) }));
  const commScatter = patterns.data.scatter_initiations_vs_communication.map((d: any) => ({ ...d, name: firstName(d.name) }));
  const socScatter = patterns.data.scatter_social_vs_socialization.map((d: any) => ({ ...d, name: firstName(d.name) }));
  const dlScatter = patterns.data.scatter_routine_vs_daily_living.map((d: any) => ({ ...d, name: firstName(d.name) }));

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Cohort Research Dashboard</h1>
        <p className="mt-1 text-sm text-ink-faint">
          Research-style views across the demo cohort. Every result is an <b>association</b> / pattern
          for validation — not a diagnostic finding.
        </p>
      </div>

      <InfoNote tone="warn">{overview.data.note}</InfoNote>

      {/* Roster */}
      <CardPad>
        <div className="label mb-3">Cohort roster ({students.length} synthetic students)</div>
        <div className="overflow-x-auto scroll-thin">
          <table className="w-full text-sm">
            <thead className="text-xs text-ink-faint">
              <tr className="border-b border-slate-100">
                <th className="px-2 py-2 text-left font-medium">Student</th>
                <th className="px-2 py-2 text-right font-medium">Composite</th>
                <th className="px-2 py-2 text-right font-medium">Comm</th>
                <th className="px-2 py-2 text-right font-medium">Daily living</th>
                <th className="px-2 py-2 text-right font-medium">Social</th>
                <th className="px-2 py-2 text-right font-medium">Motor</th>
                <th className="px-2 py-2 text-right font-medium">Sessions</th>
                <th className="px-2 py-2 text-right font-medium">Pending</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-50">
              {students.map((s: any) => (
                <tr key={s.student_id}>
                  <td className="px-2 py-2 font-medium text-ink">{s.name}</td>
                  <td className="px-2 py-2 text-right tabular-nums">{s.composite_score}</td>
                  <td className="px-2 py-2 text-right tabular-nums text-ink-faint">{s.domain_scores?.communication}</td>
                  <td className="px-2 py-2 text-right tabular-nums text-ink-faint">{s.domain_scores?.daily_living}</td>
                  <td className="px-2 py-2 text-right tabular-nums text-ink-faint">{s.domain_scores?.socialization}</td>
                  <td className="px-2 py-2 text-right tabular-nums text-ink-faint">{s.domain_scores?.motor_skills}</td>
                  <td className="px-2 py-2 text-right tabular-nums text-ink-faint">{s.sessions}</td>
                  <td className="px-2 py-2 text-right tabular-nums">
                    <span className="pill bg-amber-50 text-amber-700">{s.pending_review}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardPad>

      {/* Correlation matrix */}
      {matrix.data && matrix.data.labels?.length > 0 && (
        <CardPad>
          <div className="mb-1 flex items-center justify-between">
            <div className="label">Within-person correlation matrix</div>
            <span className="text-xs text-ink-faint">n = {matrix.data.n_days} student-days</span>
          </div>
          <p className="mb-4 text-xs text-ink-faint">{matrix.data.method}</p>
          <CorrelationHeatmap labels={matrix.data.labels} matrix={matrix.data.matrix} />
          <div className="mt-3 flex items-center gap-4 text-[11px] text-ink-faint">
            <span className="flex items-center gap-1">
              <span className="h-3 w-3 rounded" style={{ background: "rgba(37,99,235,0.8)" }} /> negative
            </span>
            <span className="flex items-center gap-1">
              <span className="h-3 w-3 rounded" style={{ background: "rgba(220,38,38,0.8)" }} /> positive
            </span>
          </div>
        </CardPad>
      )}

      {/* Scatterplots */}
      <div className="grid gap-4 lg:grid-cols-3">
        <CardPad>
          <div className="label mb-1">Speech initiations vs communication score</div>
          <ScatterPlot data={commScatter} xLabel="initiations / session" yLabel="mock comm score" height={260} />
        </CardPad>
        <CardPad>
          <div className="label mb-1">Social signals vs socialization score</div>
          <ScatterPlot data={socScatter} xLabel="peer + greeting / session" yLabel="mock social score" height={260} />
        </CardPad>
        <CardPad>
          <div className="label mb-1">Routine consistency vs daily-living score</div>
          <ScatterPlot data={dlScatter} xLabel="routine consistency" yLabel="mock daily-living score" height={260} />
        </CardPad>
      </div>

      {/* Behavior frequency comparison */}
      <CardPad>
        <div className="label mb-3">Behavior-event frequency across students (per session)</div>
        <BarGroup
          data={behaviorData}
          bars={[
            { key: "initiations", color: "#4f46e5", name: "Initiations" },
            { key: "peer_interactions", color: "#0d9488", name: "Peer interactions" },
            { key: "repetitive_motor", color: "#db2777", name: "Repetitive motor" },
            { key: "frustration", color: "#dc2626", name: "Frustration" },
          ]}
          height={280}
        />
      </CardPad>

      {behaviorData && (
        <p className="text-xs text-ink-faint">{patterns.data.note}</p>
      )}
    </div>
  );
}
