"use client";

import { useMemo, useState } from "react";
import { useApi } from "@/lib/useApi";
import type { BehavioralEvent } from "@/types";
import { ReviewButtons } from "@/components/ReviewButtons";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { ConfidenceBadge, EmptyState, ErrorState, InfoNote, Loading } from "@/components/ui";

interface Utterance { t: number; speaker: string; text: string }
interface TranscriptSession {
  session_id: string;
  date: string;
  start_time: string;
  setting: string;
  duration_minutes: number;
  stt_engine: string;
  utterances: Utterance[];
}

const SPEAKER_STYLE: Record<string, string> = {
  student: "bg-brand-50 border-brand-200 text-ink",
  provider: "bg-white border-slate-200 text-ink-soft",
  peer: "bg-teal-50 border-teal-200 text-ink-soft",
  teacher: "bg-white border-slate-200 text-ink-soft",
};

function fmt(t: number) {
  const m = Math.floor(t / 60);
  const s = Math.floor(t % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

function TranscriptView({ studentId }: { studentId: string }) {
  const sessions = useApi<TranscriptSession[]>(`/api/raw/transcripts?student_id=${studentId}`, [studentId]);
  const events = useApi<BehavioralEvent[]>(
    `/api/students/${studentId}/events?modality=speech_to_text_llm&limit=5000`,
    [studentId],
  );
  const [selected, setSelected] = useState<string | null>(null);

  const sorted = useMemo(
    () => (sessions.data ? [...sessions.data].sort((a, b) => b.date.localeCompare(a.date)) : []),
    [sessions.data],
  );
  const activeId = selected ?? sorted[0]?.session_id ?? null;
  const active = sorted.find((s) => s.session_id === activeId) || null;

  const sessionEvents = useMemo(
    () => (events.data || []).filter((e) => e.session_id === activeId).sort((a, b) => a.timestamp.localeCompare(b.timestamp)),
    [events.data, activeId],
  );

  if (sessions.error) return <ErrorState message={sessions.error} />;
  if (sessions.loading || !sessions.data) return <Loading label="Loading transcripts…" />;
  if (!sorted.length) return <EmptyState title="No transcript sessions for this student" />;

  return (
    <div className="grid gap-4 lg:grid-cols-[240px_1fr]">
      {/* session list */}
      <div className="card card-pad max-h-[70vh] overflow-y-auto scroll-thin">
        <div className="label mb-2">Sessions ({sorted.length})</div>
        <div className="space-y-1">
          {sorted.map((s) => (
            <button
              key={s.session_id}
              onClick={() => setSelected(s.session_id)}
              className={`w-full rounded-lg px-2.5 py-2 text-left text-sm transition ${
                s.session_id === activeId ? "bg-brand-50 text-brand-700" : "hover:bg-surface-sunk text-ink-soft"
              }`}
            >
              <div className="font-medium">{s.date}</div>
              <div className="text-xs text-ink-faint">
                {s.setting} · {s.start_time} · {s.utterances.length} turns
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* transcript + extracted events */}
      <div className="space-y-4">
        {active && (
          <>
            <InfoNote>
              Transcript from the <b>{active.stt_engine}</b> speech-to-text engine. Extracted events below
              were produced by the interchangeable LLM-extraction module and carry a verbatim evidence quote,
              a confidence score, and a human-review control. Speaker labels are provisional and should be
              reviewed.
            </InfoNote>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="card card-pad max-h-[62vh] overflow-y-auto scroll-thin">
                <div className="label mb-3">Timestamped transcript</div>
                <div className="space-y-2">
                  {active.utterances.map((u, i) => (
                    <div key={i} className="flex gap-2">
                      <span className="mt-1 w-9 shrink-0 font-mono text-[10px] text-slate-400">{fmt(u.t)}</span>
                      <div className={`flex-1 rounded-lg border px-3 py-1.5 text-sm ${SPEAKER_STYLE[u.speaker] || SPEAKER_STYLE.provider}`}>
                        <span className="mr-1 text-[10px] font-semibold uppercase tracking-wide text-ink-faint">
                          {u.speaker}
                        </span>
                        {u.text}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="card card-pad max-h-[62vh] overflow-y-auto scroll-thin">
                <div className="label mb-3">Extracted behavioral events ({sessionEvents.length})</div>
                {events.loading ? (
                  <Loading />
                ) : sessionEvents.length ? (
                  <div className="space-y-2.5">
                    {sessionEvents.map((e) => (
                      <div key={e.event_id} className="rounded-lg border border-slate-100 p-3">
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-sm font-medium text-ink">{e.event_type.replace(/_/g, " ")}</span>
                          <ConfidenceBadge confidence={e.confidence} />
                        </div>
                        <p className="mt-1 border-l-2 border-brand-200 pl-2 text-xs italic text-ink-faint">
                          “{e.evidence}”
                        </p>
                        <div className="mt-2 flex items-center justify-between">
                          <span className="text-[10px] text-slate-400">{e.extra?.extraction_engine || "mock"}</span>
                          <ReviewButtons kind="event" id={e.event_id} status={e.review_status} />
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <EmptyState title="No events extracted from this session" />
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default function TranscriptAnalysisPage() {
  return (
    <div>
      <PageHeader
        title="Transcript Analysis"
        subtitle="Timestamped transcripts with LLM-extracted communication and social events, each traceable to a quote."
      />
      <StudentScope>{(sid) => <TranscriptView studentId={sid} />}</StudentScope>
    </div>
  );
}
