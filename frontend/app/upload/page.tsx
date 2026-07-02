"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useStudents } from "@/lib/store";
import { CardPad, InfoNote } from "@/components/ui";

type Result = { ok: boolean; text: string } | null;

const OBSERVATION_CATEGORIES = [
  "transition_difficulty", "dysregulation_report", "calming_strategy", "routine_note",
  "morning_routine_difficulty", "sleep_note", "medication_change", "absence", "hydration",
  "screen_time", "mood_context", "play_note", "communication_note", "motor_note", "positive_note",
];

function ResultLine({ result }: { result: Result }) {
  if (!result) return null;
  return (
    <div className={`mt-3 rounded-lg px-3 py-2 text-xs ${result.ok ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
      {result.text}
    </div>
  );
}

export default function UploadPage() {
  const { students, currentId } = useStudents();
  const [sid, setSid] = useState<string>("");
  const student = sid || currentId || students[0]?.student_id || "demo_student_001";
  const today = "2026-07-01";

  const [audioRes, setAudioRes] = useState<Result>(null);
  const [videoRes, setVideoRes] = useState<Result>(null);
  const [txRes, setTxRes] = useState<Result>(null);
  const [hkRes, setHkRes] = useState<Result>(null);
  const [obsRes, setObsRes] = useState<Result>(null);
  const [asmtRes, setAsmtRes] = useState<Result>(null);

  const [obsCategory, setObsCategory] = useState("transition_difficulty");
  const [obsText, setObsText] = useState("");
  const [obsRole, setObsRole] = useState("parent");

  const [hkJson, setHkJson] = useState(
    JSON.stringify(
      {
        student_id: student,
        date: today,
        sleep: { duration_hours: 6.4, bedtime: "23:20", wake_time: "06:45", sleep_consistency_score: 0.62 },
        activity: { steps: 5240, exercise_minutes: 18, active_energy_kcal: 270 },
        heart: { resting_hr: 68, avg_hr: 91, hrv_sdnn: 42, elevated_hr_periods: 3 },
        routine: { routine_consistency_score: 0.58 },
        metadata: { source: "HealthKit", consent_verified: true },
      },
      null,
      2,
    ),
  );

  const [asmtJson, setAsmtJson] = useState(
    JSON.stringify(
      {
        student_id: student,
        assessment_type: "adaptive_behavior_interview_mock",
        assessment_date: today,
        respondent_role: "parent",
        domain_scores: { communication: 86, daily_living: 78, socialization: 82, motor_skills: 94 },
        subdomain_scores: { receptive: 12, expressive: 10, written: 11, fine_motor: 11 },
        notes: "Mock assessment data for prototype only. Not a real Vineland score.",
      },
      null,
      2,
    ),
  );

  async function uploadFile(kind: "audio" | "video", input: HTMLInputElement | null, set: (r: Result) => void) {
    if (!input?.files?.length) {
      set({ ok: false, text: "Choose a file first (any small file works in mock mode)." });
      return;
    }
    const form = new FormData();
    form.append("student_id", student);
    form.append("date", today);
    form.append("start_time", "10:00");
    form.append("file", input.files[0]);
    try {
      const res = await api.postForm<any>(`/api/upload/${kind}`, form);
      set({ ok: true, text: `Processed ${kind}: ${res.events ?? res.events_extracted ?? 0} events created (session ${res.session_id}).` });
    } catch (e: any) {
      set({ ok: false, text: e.message });
    }
  }

  async function submitTranscript() {
    try {
      const res = await api.post<any>("/api/upload/transcript", {
        student_id: student, date: today, start_time: "10:00", setting: "clinic",
        utterances: [], run_extraction: true,
      });
      setTxRes({ ok: true, text: `Mock STT ran: ${res.utterances} utterances, ${res.events_extracted} events extracted.` });
    } catch (e: any) {
      setTxRes({ ok: false, text: e.message });
    }
  }

  async function submitJson(raw: string, path: string, set: (r: Result) => void, okMsg: (r: any) => string) {
    let body: unknown;
    try {
      body = JSON.parse(raw);
    } catch {
      set({ ok: false, text: "Invalid JSON." });
      return;
    }
    try {
      const res = await api.post<any>(path, body);
      set({ ok: true, text: okMsg(res) });
    } catch (e: any) {
      set({ ok: false, text: e.message });
    }
  }

  async function submitObservation() {
    if (!obsText.trim()) {
      setObsRes({ ok: false, text: "Enter note text." });
      return;
    }
    try {
      const res = await api.post<any>("/api/upload/manual-observation", {
        student_id: student, date: today, observer_role: obsRole, category: obsCategory, text: obsText,
      });
      setObsRes({ ok: true, text: `Saved observation ${res.observation_id}${res.fused_event ? " (fused into an event)" : ""}.` });
      setObsText("");
    } catch (e: any) {
      setObsRes({ ok: false, text: e.message });
    }
  }

  let audioInput: HTMLInputElement | null = null;
  let videoInput: HTMLInputElement | null = null;

  return (
    <div>
      <h1 className="text-2xl font-semibold text-ink">Upload Center</h1>
      <p className="mt-1 text-sm text-ink-faint">
        Upload or mock-import each modality. In mock mode the modules are deterministic, so any small
        placeholder file runs the full pipeline.
      </p>

      <div className="my-5">
        <InfoNote>
          Uploads target student:{" "}
          <select
            className="ml-1 rounded border border-slate-200 bg-white px-2 py-0.5 text-xs"
            value={student}
            onChange={(e) => setSid(e.target.value)}
          >
            {students.map((s) => (
              <option key={s.student_id} value={s.student_id}>{s.name}</option>
            ))}
          </select>{" "}
          · date {today}. Consent is assumed verified for the demo; production requires explicit,
          per-modality consent (see Ethics).
        </InfoNote>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <CardPad>
          <h3 className="font-semibold text-ink">Audio</h3>
          <p className="mt-1 text-xs text-ink-faint">Extract acoustic features (turn-taking, latency, vocalization).</p>
          <input ref={(el) => { audioInput = el; }} type="file" className="mt-3 block w-full text-xs" />
          <button className="btn btn-primary mt-3" onClick={() => uploadFile("audio", audioInput, setAudioRes)}>
            Upload audio
          </button>
          <ResultLine result={audioRes} />
        </CardPad>

        <CardPad>
          <h3 className="font-semibold text-ink">Video</h3>
          <p className="mt-1 text-xs text-ink-faint">Run pose / hand / gaze / activity modules.</p>
          <input ref={(el) => { videoInput = el; }} type="file" className="mt-3 block w-full text-xs" />
          <button className="btn btn-primary mt-3" onClick={() => uploadFile("video", videoInput, setVideoRes)}>
            Upload video
          </button>
          <ResultLine result={videoRes} />
        </CardPad>

        <CardPad>
          <h3 className="font-semibold text-ink">Transcript (mock STT + extraction)</h3>
          <p className="mt-1 text-xs text-ink-faint">
            Generate a canned transcript and run the LLM-extraction module end-to-end.
          </p>
          <button className="btn btn-primary mt-3" onClick={submitTranscript}>Run mock transcript session</button>
          <ResultLine result={txRes} />
        </CardPad>

        <CardPad>
          <h3 className="font-semibold text-ink">Manual observation</h3>
          <div className="mt-3 space-y-2">
            <div className="flex gap-2">
              <select className="flex-1 rounded-lg border border-slate-200 px-2 py-1.5 text-sm" value={obsCategory} onChange={(e) => setObsCategory(e.target.value)}>
                {OBSERVATION_CATEGORIES.map((c) => <option key={c} value={c}>{c.replace(/_/g, " ")}</option>)}
              </select>
              <select className="rounded-lg border border-slate-200 px-2 py-1.5 text-sm" value={obsRole} onChange={(e) => setObsRole(e.target.value)}>
                {["parent", "provider", "teacher", "school_staff"].map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <textarea className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm" rows={2} placeholder="Observation text…" value={obsText} onChange={(e) => setObsText(e.target.value)} />
            <button className="btn btn-primary" onClick={submitObservation}>Save observation</button>
          </div>
          <ResultLine result={obsRes} />
        </CardPad>

        <CardPad>
          <h3 className="font-semibold text-ink">HealthKit daily JSON</h3>
          <textarea className="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 font-mono text-xs scroll-thin" rows={10} value={hkJson} onChange={(e) => setHkJson(e.target.value)} />
          <button className="btn btn-primary mt-2" onClick={() => submitJson(hkJson, "/api/upload/healthkit", setHkRes, (r) => `Ingested ${r.days_ingested} day(s); ${r.context_events} context events recomputed.`)}>
            Import HealthKit
          </button>
          <ResultLine result={hkRes} />
        </CardPad>

        <CardPad>
          <h3 className="font-semibold text-ink">Mock adaptive assessment JSON</h3>
          <textarea className="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 font-mono text-xs scroll-thin" rows={10} value={asmtJson} onChange={(e) => setAsmtJson(e.target.value)} />
          <button className="btn btn-primary mt-2" onClick={() => submitJson(asmtJson, "/api/upload/adaptive-assessment", setAsmtRes, (r) => `Imported assessment ${r.assessment_id}.`)}>
            Import assessment
          </button>
          <ResultLine result={asmtRes} />
        </CardPad>
      </div>
    </div>
  );
}
