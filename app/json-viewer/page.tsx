"use client";

import { useState } from "react";
import { API_BASE } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { useStudents } from "@/lib/store";
import { CardPad, ErrorState, InfoNote, Loading } from "@/components/ui";

const RESOURCES = [
  { key: "transcripts", label: "Transcripts" },
  { key: "video-analyses", label: "Video analyses" },
  { key: "audio-features", label: "Audio features" },
  { key: "healthkit", label: "HealthKit dailies" },
  { key: "manual-observations", label: "Manual observations" },
  { key: "adaptive-assessments", label: "Adaptive assessments" },
];

export default function JsonViewerPage() {
  const { students, currentId } = useStudents();
  const [resource, setResource] = useState("adaptive-assessments");
  const [sid, setSid] = useState<string>("");
  const student = sid || currentId || "";

  const path = `/api/raw/${resource}${student ? `?student_id=${student}` : ""}`;
  const { data, loading, error } = useApi<any[]>(path, [resource, student]);

  return (
    <div>
      <h1 className="text-2xl font-semibold text-ink">JSON Viewer</h1>
      <p className="mt-1 text-sm text-ink-faint">
        Raw data for transparency. Everything the analysis engine sees is inspectable here and via the
        REST API.
      </p>

      <div className="my-4">
        <InfoNote>
          Live from <code>{API_BASE}</code>. Also available: interactive API docs at{" "}
          <a className="text-brand-600 underline" href={`${API_BASE}/docs`} target="_blank" rel="noreferrer">
            {API_BASE}/docs
          </a>
          , taxonomy at <code>/api/meta/taxonomy</code>.
        </InfoNote>
      </div>

      <div className="mb-4 flex flex-wrap items-center gap-2">
        <select className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm" value={resource} onChange={(e) => setResource(e.target.value)}>
          {RESOURCES.map((r) => <option key={r.key} value={r.key}>{r.label}</option>)}
        </select>
        <select className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm" value={student} onChange={(e) => setSid(e.target.value)}>
          <option value="">all students</option>
          {students.map((s) => <option key={s.student_id} value={s.student_id}>{s.name}</option>)}
        </select>
        <span className="text-xs text-ink-faint">GET {path}</span>
      </div>

      {error ? (
        <ErrorState message={error} />
      ) : loading || !data ? (
        <Loading />
      ) : (
        <CardPad>
          <div className="mb-2 text-xs text-ink-faint">{data.length} record(s)</div>
          <pre className="max-h-[65vh] overflow-auto rounded-lg bg-slate-900 p-4 text-xs leading-relaxed text-slate-100 scroll-thin">
            {JSON.stringify(data.slice(0, 50), null, 2)}
            {data.length > 50 ? `\n… ${data.length - 50} more records omitted for display` : ""}
          </pre>
        </CardPad>
      )}
    </div>
  );
}
