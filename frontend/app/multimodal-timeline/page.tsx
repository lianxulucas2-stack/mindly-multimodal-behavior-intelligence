"use client";

import { useMemo, useState } from "react";
import { useApi } from "@/lib/useApi";
import { DOMAIN_COLORS, MODALITY_LABELS, type TimelineItem } from "@/types";
import { ReviewButtons } from "@/components/ReviewButtons";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { ConfidenceBadge, EmptyState, ErrorState, InfoNote, Loading, ReviewBadge } from "@/components/ui";

const MODALITY_DOT: Record<string, string> = {
  speech_to_text_llm: "#4f46e5",
  audio_features: "#7c3aed",
  pose_estimation: "#db2777",
  hand_tracking: "#e11d48",
  gaze_face: "#0d9488",
  action_recognition: "#0891b2",
  apple_watch_healthkit: "#0284c7",
  manual_observation: "#d97706",
  adaptive_assessment: "#16a34a",
};

function TimelineView({ studentId }: { studentId: string }) {
  const { data, loading, error, reload } = useApi<TimelineItem[]>(
    `/api/students/${studentId}/timeline?limit=1200`,
    [studentId],
  );
  const [modalityFilter, setModalityFilter] = useState<string>("all");

  const modalities = useMemo(() => {
    const set = new Set((data || []).map((i) => i.modality));
    return Array.from(set);
  }, [data]);

  const grouped = useMemo(() => {
    const filtered = (data || []).filter(
      (i) => modalityFilter === "all" || i.modality === modalityFilter,
    );
    const byDate: Record<string, TimelineItem[]> = {};
    for (const item of filtered) (byDate[item.date] ||= []).push(item);
    return Object.entries(byDate).sort((a, b) => b[0].localeCompare(a[0]));
  }, [data, modalityFilter]);

  if (error) return <ErrorState message={error} />;
  if (loading || !data) return <Loading label="Assembling multimodal timeline…" />;
  if (!data.length) return <EmptyState title="No timeline events for this student" />;

  return (
    <div className="space-y-4">
      <InfoNote>
        Every modality becomes a timestamped event on one timeline — speech/LLM, audio, video modules,
        Apple&nbsp;Watch context, manual notes, and assessment milestones. This is the fused,
        human-reviewable record the analysis engine operates on.
      </InfoNote>

      <div className="flex flex-wrap items-center gap-2">
        <button
          onClick={() => setModalityFilter("all")}
          className={`pill border ${modalityFilter === "all" ? "border-brand-300 bg-brand-50 text-brand-700" : "border-slate-200 bg-white text-ink-faint"}`}
        >
          All ({data.length})
        </button>
        {modalities.map((m) => (
          <button
            key={m}
            onClick={() => setModalityFilter(m)}
            className={`pill border ${modalityFilter === m ? "border-brand-300 bg-brand-50 text-brand-700" : "border-slate-200 bg-white text-ink-faint"}`}
          >
            <span className="h-2 w-2 rounded-full" style={{ backgroundColor: MODALITY_DOT[m] || "#94a3b8" }} />
            {MODALITY_LABELS[m] || m}
          </button>
        ))}
      </div>

      <div className="space-y-6">
        {grouped.map(([date, items]) => (
          <div key={date}>
            <div className="sticky top-16 z-10 mb-2 inline-block rounded-full bg-white px-3 py-1 text-xs font-semibold text-ink-soft shadow-sm">
              {date} · {items.length} events
            </div>
            <div className="relative space-y-2 border-l border-slate-200 pl-5">
              {items
                .sort((a, b) => b.timestamp.localeCompare(a.timestamp))
                .map((item) => (
                  <div key={item.id} className="relative">
                    <span
                      className="absolute -left-[22px] top-2 h-2.5 w-2.5 rounded-full ring-2 ring-white"
                      style={{ backgroundColor: MODALITY_DOT[item.modality] || "#94a3b8" }}
                    />
                    <div className="card card-pad !p-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <span className="pill bg-slate-100 text-slate-600">
                            {MODALITY_LABELS[item.modality] || item.modality}
                          </span>
                          <span className="text-sm font-medium text-ink">{item.label.replace(/_/g, " ")}</span>
                          {item.domain !== "assessment" && (
                            <span
                              className="h-2 w-2 rounded-full"
                              style={{ backgroundColor: DOMAIN_COLORS[item.domain] || "#94a3b8" }}
                              title={item.domain}
                            />
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          {item.kind === "event" ? (
                            item.review_status === "context_only" ? (
                              <ReviewBadge status="context_only" />
                            ) : (
                              <ReviewButtons kind="event" id={item.id} status={item.review_status} onChanged={reload} />
                            )
                          ) : (
                            <ReviewBadge status={item.review_status} />
                          )}
                        </div>
                      </div>
                      {item.evidence && (
                        <p className="mt-1 text-xs text-ink-faint">
                          {item.value && item.value !== "true" && (
                            <span className="mr-1 font-medium text-ink-soft">{item.value} —</span>
                          )}
                          {item.evidence}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function MultimodalTimelinePage() {
  return (
    <div>
      <PageHeader
        title="Multimodal Timeline"
        subtitle="All fused events — speech, audio, video, wearable context, manual notes, and assessment milestones — on one timeline."
      />
      <StudentScope>{(sid) => <TimelineView studentId={sid} />}</StudentScope>
    </div>
  );
}
