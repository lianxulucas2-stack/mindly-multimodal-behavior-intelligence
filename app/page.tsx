"use client";

import Link from "next/link";
import { NotDiagnosticBanner } from "@/components/ui";

const LAYERS = [
  { icon: "◇", title: "Video behavior", body: "Pose, hand/fine-motor, gaze and activity modules extract movement, repetitive-movement candidates, and engagement proxies." },
  { icon: "❝", title: "Audio + speech-to-text", body: "Acoustic features (turn-taking, latency, vocalization) plus Whisper-style transcripts feed structured analysis." },
  { icon: "✦", title: "LLM extraction", body: "Structured behavioral events from transcripts — every event carries a timestamp, evidence quote, confidence, and review status." },
  { icon: "♥", title: "Apple Watch / HealthKit", body: "Sleep, activity, heart rate, HRV and routine consistency add daily lifestyle context to explain behavioral variation." },
  { icon: "▤", title: "Parent / provider notes", body: "Manual observations (transitions, dysregulation, routines, mood) are treated as ground-truth context and reviewed events." },
  { icon: "▨", title: "Traditional assessment", body: "A non-proprietary, Vineland-style adaptive-behavior structure is imported as a validation and comparison anchor." },
];

const DOES = [
  "Generates realistic multimodal demo data for 5 students over 60 days",
  "Extracts structured behavioral events from transcripts with evidence",
  "Imports wearable and mock adaptive-assessment data",
  "Fuses every signal into one timestamped event model and timeline",
  "Runs explicit within-person, cross-modal and lagged pattern analysis",
  "Shows cross-modal insight cards and a cohort research dashboard",
];

const DOESNT = [
  "Does not diagnose ASD or any condition",
  "Does not replace clinicians, school evaluation, or clinical judgment",
  "Does not administer or score Vineland-3",
  "Does not make treatment decisions",
  "Does not infer emotion with certainty from facial expression",
  "Does not treat correlation as causation",
];

export default function HomePage() {
  return (
    <div className="space-y-8">
      <section className="card overflow-hidden">
        <div className="bg-gradient-to-br from-brand-600 to-indigo-700 px-8 py-10 text-white">
          <div className="text-xs font-semibold uppercase tracking-widest text-brand-100">
            Proof-of-concept · autism care · special education · therapy
          </div>
          <h1 className="mt-3 max-w-3xl text-3xl font-bold leading-tight">
            Mindly Multimodal Behavioral Intelligence Platform
          </h1>
          <p className="mt-3 max-w-2xl text-brand-50">
            A wearable-enhanced behavioral tracking and adaptive-functioning analysis prototype. It
            combines video, audio, speech-to-text, LLM extraction, Apple&nbsp;Watch context, manual
            observations, and traditional assessment — and focuses on the{" "}
            <span className="font-semibold text-white">analysis layer</span>: how behavioral signals
            relate to adaptive-functioning domains, and how they align with standardized measures.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/students" className="btn btn-primary bg-white !text-brand-700 hover:!bg-brand-50">
              Open student dashboard
            </Link>
            <Link href="/cross-modal-insights" className="btn border-white/40 bg-white/10 text-white hover:bg-white/20">
              View cross-modal insights
            </Link>
            <Link href="/cohort-research" className="btn border-white/40 bg-white/10 text-white hover:bg-white/20">
              Cohort research
            </Link>
          </div>
        </div>
      </section>

      <NotDiagnosticBanner />

      <section>
        <h2 className="mb-1 text-lg font-semibold text-ink">One pipeline, six signal sources</h2>
        <p className="mb-4 text-sm text-ink-faint">
          Each source becomes a timestamped, reviewable event. The point is not just to collect data —
          it is to analyze behavioral patterns and their relationship to ASD-relevant adaptive functioning.
        </p>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {LAYERS.map((l) => (
            <div key={l.title} className="card card-pad">
              <div className="mb-2 grid h-9 w-9 place-items-center rounded-lg bg-brand-50 text-lg text-brand-600">
                {l.icon}
              </div>
              <div className="font-semibold text-ink">{l.title}</div>
              <p className="mt-1 text-sm leading-relaxed text-ink-faint">{l.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <div className="card card-pad lg:col-span-1">
          <h3 className="font-semibold text-ink">Why Apple Watch?</h3>
          <p className="mt-2 text-sm leading-relaxed text-ink-faint">
            The watch does not replace behavioral tracking. It adds daily context — sleep, activity,
            heart rate, and routine consistency — that helps <em>explain</em> behavioral variation. A
            child may show more transition difficulty on days with short sleep or an irregular wake time.
          </p>
        </div>
        <div className="card card-pad lg:col-span-1">
          <h3 className="font-semibold text-ink">Why speech-to-text still matters</h3>
          <p className="mt-2 text-sm leading-relaxed text-ink-faint">
            Transcripts capture session content and support structured analysis of communication,
            social interaction, goals, and provider notes — with every extracted signal traceable to a
            verbatim quote.
          </p>
        </div>
        <div className="card card-pad lg:col-span-1">
          <h3 className="font-semibold text-ink">Why traditional assessment matters</h3>
          <p className="mt-2 text-sm leading-relaxed text-ink-faint">
            Standardized adaptive-behavior assessments are slower but provide a comparison point. The
            system uses a non-proprietary, Vineland-style domain structure as a validation anchor — not
            a replacement.
          </p>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <div className="card card-pad">
          <h3 className="font-semibold text-emerald-700">What this prototype does</h3>
          <ul className="mt-3 space-y-2 text-sm text-ink-soft">
            {DOES.map((d) => (
              <li key={d} className="flex gap-2">
                <span className="text-emerald-500">✓</span> {d}
              </li>
            ))}
          </ul>
        </div>
        <div className="card card-pad">
          <h3 className="font-semibold text-rose-700">What it does not do</h3>
          <ul className="mt-3 space-y-2 text-sm text-ink-soft">
            {DOESNT.map((d) => (
              <li key={d} className="flex gap-2">
                <span className="text-rose-400">✕</span> {d}
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
