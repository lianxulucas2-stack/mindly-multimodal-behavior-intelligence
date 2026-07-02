"use client";

import { useMemo } from "react";
import { useApi } from "@/lib/useApi";
import type { BehavioralEvent, HealthDay } from "@/types";
import { TrendArea } from "@/components/charts";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { Card, CardPad, EmptyState, ErrorState, InfoNote, Loading, ReviewBadge, Stat } from "@/components/ui";

const CTX_LABEL: Record<string, string> = {
  short_sleep: "Short sleep vs baseline",
  irregular_wake_time: "Irregular wake time",
  low_activity_day: "Low activity vs baseline",
  elevated_hr_period: "Elevated HR periods",
  routine_disruption: "Routine consistency drop",
  consistent_routine_day: "Consistent routine day",
};

function mean(xs: number[]) {
  return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : 0;
}

function WatchView({ studentId }: { studentId: string }) {
  const health = useApi<HealthDay[]>(`/api/raw/healthkit?student_id=${studentId}`, [studentId]);
  const ctxEvents = useApi<BehavioralEvent[]>(
    `/api/students/${studentId}/events?modality=apple_watch_healthkit&limit=5000`,
    [studentId],
  );

  const series = useMemo(() => {
    const rows = (health.data || [])
      .slice()
      .sort((a, b) => a.date.localeCompare(b.date))
      .map((d) => ({
        date: d.date.slice(5),
        sleep: d.sleep.duration_hours,
        steps: d.activity.steps,
        exercise: d.activity.exercise_minutes,
        resting_hr: d.heart.resting_hr,
        hrv: d.heart.hrv_sdnn ?? 0,
        routine: d.routine.routine_consistency_score,
        elevated: d.heart.elevated_hr_periods,
      }));
    return rows;
  }, [health.data]);

  const summary = useMemo(() => {
    if (!series.length) return null;
    return {
      sleep: mean(series.map((s) => s.sleep)),
      steps: mean(series.map((s) => s.steps)),
      exercise: mean(series.map((s) => s.exercise)),
      resting: mean(series.map((s) => s.resting_hr)),
      hrv: mean(series.map((s) => s.hrv)),
      routine: mean(series.map((s) => s.routine)),
    };
  }, [series]);

  if (health.error) return <ErrorState message={health.error} />;
  if (health.loading || !health.data) return <Loading label="Loading Apple Watch data…" />;
  if (!series.length) return <EmptyState title="No HealthKit data for this student" />;

  const ctxCounts: Record<string, number> = {};
  for (const e of ctxEvents.data || []) ctxCounts[e.event_type] = (ctxCounts[e.event_type] || 0) + 1;

  return (
    <div className="space-y-5">
      <InfoNote>
        Apple Watch / HealthKit is a <b>context layer</b>, not a behavioral tracker. It helps explain
        behavioral variation (e.g. more difficult transitions on low-sleep days). Derived flags below
        are marked <b>context only</b> and are never treated as diagnostic.
      </InfoNote>

      {summary && (
        <Card>
          <div className="grid grid-cols-2 gap-4 p-5 sm:grid-cols-3 lg:grid-cols-6">
            <Stat label="Avg sleep" value={`${summary.sleep.toFixed(1)}h`} />
            <Stat label="Avg steps" value={Math.round(summary.steps).toLocaleString()} />
            <Stat label="Avg exercise" value={`${Math.round(summary.exercise)}m`} />
            <Stat label="Resting HR" value={`${Math.round(summary.resting)}`} hint="bpm" />
            <Stat label="Avg HRV" value={`${Math.round(summary.hrv)}`} hint="SDNN ms" />
            <Stat label="Routine" value={summary.routine.toFixed(2)} hint="0–1 consistency" />
          </div>
        </Card>
      )}

      <div className="grid gap-4 lg:grid-cols-2">
        <CardPad>
          <div className="label mb-2">Sleep duration (hours)</div>
          <TrendArea data={series} dataKey="sleep" color="#6366f1" refLine={summary?.sleep} />
        </CardPad>
        <CardPad>
          <div className="label mb-2">Routine consistency (0–1)</div>
          <TrendArea data={series} dataKey="routine" color="#0891b2" refLine={summary?.routine} />
        </CardPad>
        <CardPad>
          <div className="label mb-2">Steps</div>
          <TrendArea data={series} dataKey="steps" color="#d97706" />
        </CardPad>
        <CardPad>
          <div className="label mb-2">Exercise minutes</div>
          <TrendArea data={series} dataKey="exercise" color="#0d9488" />
        </CardPad>
        <CardPad>
          <div className="label mb-2">Resting heart rate (bpm)</div>
          <TrendArea data={series} dataKey="resting_hr" color="#dc2626" />
        </CardPad>
        <CardPad>
          <div className="label mb-2">HRV — SDNN (ms)</div>
          <TrendArea data={series} dataKey="hrv" color="#7c3aed" />
        </CardPad>
      </div>

      <CardPad>
        <div className="label mb-3">Derived lifestyle-context flags (within-person baselines)</div>
        {Object.keys(ctxCounts).length ? (
          <div className="flex flex-wrap gap-2">
            {Object.entries(ctxCounts)
              .sort((a, b) => b[1] - a[1])
              .map(([et, n]) => (
                <div key={et} className="flex items-center gap-2 rounded-lg border border-slate-100 px-3 py-1.5 text-sm">
                  <span className="text-ink-soft">{CTX_LABEL[et] || et}</span>
                  <span className="pill bg-sky-50 text-sky-700">{n} days</span>
                </div>
              ))}
            <div className="ml-auto self-center">
              <ReviewBadge status="context_only" />
            </div>
          </div>
        ) : (
          <EmptyState title="No context flags derived yet" />
        )}
      </CardPad>
    </div>
  );
}

export default function AppleWatchContextPage() {
  return (
    <div>
      <PageHeader
        title="Apple Watch Context"
        subtitle="Daily sleep, activity, heart, HRV and routine-consistency signals that contextualize behavioral variation."
      />
      <StudentScope>{(sid) => <WatchView studentId={sid} />}</StudentScope>
    </div>
  );
}
