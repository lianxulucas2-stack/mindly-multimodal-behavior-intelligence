"use client";

import { useMemo, useState } from "react";
import { useApi } from "@/lib/useApi";
import type { BehavioralEvent } from "@/types";
import { ReviewButtons } from "@/components/ReviewButtons";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { ConfidenceBadge, EmptyState, ErrorState, InfoNote, Loading, Stat } from "@/components/ui";

interface VideoRecord {
  session_id: string;
  date: string;
  duration_minutes: number;
  pose_engine: string;
  hands_engine: string;
  gaze_engine: string;
  activity_segments: { label: string; start_min: number; end_min: number }[];
  movement_intensity: number;
  face_detected_ratio: number;
  summary: Record<string, number>;
}

const ACTIVITY_COLORS: Record<string, string> = {
  seated: "#94a3b8",
  writing: "#6366f1",
  playing: "#0d9488",
  walking: "#d97706",
  transition: "#f59e0b",
  "off-task movement": "#db2777",
  "repetitive movement candidate": "#dc2626",
};

const MODALITY_LABEL: Record<string, string> = {
  pose_estimation: "Pose",
  hand_tracking: "Hands / fine motor",
  gaze_face: "Gaze / face",
  action_recognition: "Activity",
};

function ActivityTimeline({ segments, duration }: { segments: VideoRecord["activity_segments"]; duration: number }) {
  return (
    <div>
      <div className="flex h-8 w-full overflow-hidden rounded-lg border border-slate-200">
        {segments.map((seg, i) => {
          const width = ((seg.end_min - seg.start_min) / duration) * 100;
          return (
            <div
              key={i}
              title={`${seg.label} (${seg.start_min.toFixed(0)}–${seg.end_min.toFixed(0)} min)`}
              style={{ width: `${width}%`, backgroundColor: ACTIVITY_COLORS[seg.label] || "#cbd5e1" }}
              className="group relative"
            />
          );
        })}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1">
        {Array.from(new Set(segments.map((s) => s.label))).map((label) => (
          <span key={label} className="flex items-center gap-1.5 text-[11px] text-ink-faint">
            <span className="h-2.5 w-2.5 rounded-sm" style={{ backgroundColor: ACTIVITY_COLORS[label] || "#cbd5e1" }} />
            {label}
          </span>
        ))}
      </div>
    </div>
  );
}

function VideoView({ studentId }: { studentId: string }) {
  const records = useApi<VideoRecord[]>(`/api/raw/video-analyses?student_id=${studentId}`, [studentId]);
  const events = useApi<BehavioralEvent[]>(
    `/api/students/${studentId}/events?domain=motor&limit=5000`,
    [studentId],
  );
  const gazeEvents = useApi<BehavioralEvent[]>(
    `/api/students/${studentId}/events?modality=gaze_face&limit=5000`,
    [studentId],
  );
  const [selected, setSelected] = useState<string | null>(null);

  const sorted = useMemo(
    () => (records.data ? [...records.data].sort((a, b) => b.date.localeCompare(a.date)) : []),
    [records.data],
  );
  const activeId = selected ?? sorted[0]?.session_id ?? null;
  const active = sorted.find((r) => r.session_id === activeId) || null;

  const allEvents = useMemo(
    () => [...(events.data || []), ...(gazeEvents.data || [])],
    [events.data, gazeEvents.data],
  );
  const sessionEvents = allEvents
    .filter((e) => e.session_id === activeId && ["pose_estimation", "hand_tracking", "gaze_face"].includes(e.source_modality))
    .sort((a, b) => b.confidence - a.confidence);

  if (records.error) return <ErrorState message={records.error} />;
  if (records.loading || !records.data) return <Loading label="Loading video analyses…" />;
  if (!sorted.length) return <EmptyState title="No video analyses for this student" />;

  return (
    <div className="space-y-4">
      <InfoNote tone="warn">
        These are movement and engagement <b>proxies</b> from mock or MediaPipe pose/hand modules.
        Repetitive-movement items are flagged as <b>candidates</b> for review, never as conclusions.
        The gaze module reports coarse engagement proxies only and does not infer emotion from facial
        expression.
      </InfoNote>

      <div className="grid gap-4 lg:grid-cols-[220px_1fr]">
        <div className="card card-pad max-h-[70vh] overflow-y-auto scroll-thin">
          <div className="label mb-2">Sessions ({sorted.length})</div>
          <div className="space-y-1">
            {sorted.map((r) => (
              <button
                key={r.session_id}
                onClick={() => setSelected(r.session_id)}
                className={`w-full rounded-lg px-2.5 py-2 text-left text-sm transition ${
                  r.session_id === activeId ? "bg-brand-50 text-brand-700" : "hover:bg-surface-sunk text-ink-soft"
                }`}
              >
                <div className="font-medium">{r.date}</div>
                <div className="text-xs text-ink-faint">intensity {r.movement_intensity.toFixed(2)}</div>
              </button>
            ))}
          </div>
        </div>

        {active && (
          <div className="space-y-4">
            <div className="card card-pad">
              <div className="mb-3 flex items-center justify-between">
                <div className="label">Activity timeline · {active.date}</div>
                <span className="text-xs text-ink-faint">
                  engines: {active.pose_engine} / {active.hands_engine} / {active.gaze_engine}
                </span>
              </div>
              <ActivityTimeline segments={active.activity_segments} duration={active.duration_minutes} />
              <div className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-4">
                <Stat label="Movement intensity" value={active.movement_intensity.toFixed(2)} hint="0–1 proxy" />
                <Stat label="Posture changes" value={active.summary.posture_changes ?? 0} />
                <Stat label="Fine-motor ratio" value={(active.summary.fine_motor_activity_ratio ?? 0).toFixed(2)} />
                <Stat label="Face detected" value={`${Math.round(active.face_detected_ratio * 100)}%`} />
              </div>
            </div>

            <div className="card card-pad">
              <div className="label mb-3">Module observations ({sessionEvents.length})</div>
              {sessionEvents.length ? (
                <div className="space-y-2.5">
                  {sessionEvents.map((e) => (
                    <div key={e.event_id} className="rounded-lg border border-slate-100 p-3">
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <span className="pill bg-slate-100 text-slate-600">
                            {MODALITY_LABEL[e.source_modality] || e.source_modality}
                          </span>
                          <span className="text-sm font-medium text-ink">{e.event_type.replace(/_/g, " ")}</span>
                        </div>
                        <ConfidenceBadge confidence={e.confidence} />
                      </div>
                      <p className="mt-1 text-xs text-ink-faint">{e.evidence}</p>
                      <div className="mt-2 flex justify-end">
                        <ReviewButtons kind="event" id={e.event_id} status={e.review_status} />
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <EmptyState title="No flagged observations in this session" hint="Not every session surfaces motor or gaze candidates." />
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default function VideoAnalysisPage() {
  return (
    <div>
      <PageHeader
        title="Video Behavior Analysis"
        subtitle="Pose, hand/fine-motor, gaze and activity signals with a per-session timeline and reviewable candidates."
      />
      <StudentScope>{(sid) => <VideoView studentId={sid} />}</StudentScope>
    </div>
  );
}
