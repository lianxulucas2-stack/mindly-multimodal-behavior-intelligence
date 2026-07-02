"use client";

import { CardPad, NotDiagnosticBanner } from "@/components/ui";

const PRINCIPLES = [
  { title: "No diagnosis", body: "The system never diagnoses ASD or any condition. It surfaces behavioral-pattern signals for human review and adaptive-functioning context tracking only." },
  { title: "Human-in-the-loop", body: "Every automated event and insight enters as 'pending' and requires clinician/provider review. Review decisions are preserved across re-analysis." },
  { title: "Consent-first design", body: "Minors' video, audio, and health data are highly sensitive. Each modality requires explicit, per-modality consent controlled by the parent/provider; nothing is collected by default." },
  { title: "Data minimization", body: "Collect only what is needed. The prototype runs fully in local mock mode with no external calls; a production build would prefer on-device / local processing where possible." },
  { title: "Explainability", body: "Insights are produced by an explicit, inspectable statistics engine (baselines, correlations, lagged associations) — not a black box. LLMs are used only to extract evidence-grounded events and to draft cautious summaries, never as the statistical engine." },
  { title: "Encryption-ready architecture", body: "The data model is structured for encryption at rest and in transit; the demo uses a local SQLite store for reproducibility." },
];

const RISKS = [
  { title: "Facial-affect inference", body: "Emotion inference from facial expression is unreliable in general and specifically problematic for autistic children. The gaze/face module reports only coarse engagement proxies and never claims an emotion." },
  { title: "Bias & fairness", body: "Pose, hand, and gaze models can perform unevenly across skin tone, age, motor profile, and communication ability. Fairness must be evaluated before any real use." },
  { title: "Correlation ≠ causation", body: "Cross-modal and lagged associations are demo-data signals for review. They do not establish cause, and confidence labels are deliberately conservative." },
  { title: "Over-reliance", body: "Automated tracking should reduce documentation burden while keeping clinicians in control — not replace their judgment or standardized measures." },
];

const VALIDATION = [
  "Use traditional assessment (Vineland-style domains) as a baseline comparison measure.",
  "Collect multimodal data with explicit, per-modality consent.",
  "Compare automated signals with parent/provider ratings.",
  "Compare domain-level automated features with adaptive-assessment domains.",
  "Measure whether automated data reduces manual documentation time.",
  "Measure false positives and false negatives against clinician review.",
  "Check fairness across age, gender, skin tone, communication ability, and motor profiles.",
  "Keep all insights human-reviewed; avoid clinical claims until validated with partner institutions.",
  "Evaluate whether patterns are useful for care planning — not diagnosis.",
];

export default function EthicsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-ink">Ethics &amp; Validation</h1>
        <p className="mt-1 text-sm text-ink-faint">
          How this prototype tries to be clinically responsible — and what would have to be true before
          any real-world use.
        </p>
      </div>

      <NotDiagnosticBanner />

      <section>
        <h2 className="mb-3 text-lg font-semibold text-ink">Privacy &amp; ethics principles</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {PRINCIPLES.map((p) => (
            <CardPad key={p.title}>
              <h3 className="font-semibold text-ink">{p.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-faint">{p.body}</p>
            </CardPad>
          ))}
        </div>
      </section>

      <section>
        <h2 className="mb-3 text-lg font-semibold text-ink">Known risks &amp; limitations</h2>
        <div className="grid gap-4 md:grid-cols-2">
          {RISKS.map((r) => (
            <div key={r.title} className="card card-pad border-l-4 border-amber-300">
              <h3 className="font-semibold text-ink">{r.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-faint">{r.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="mb-3 text-lg font-semibold text-ink">Validation plan</h2>
        <CardPad>
          <ol className="space-y-2.5">
            {VALIDATION.map((v, i) => (
              <li key={i} className="flex gap-3 text-sm text-ink-soft">
                <span className="grid h-5 w-5 shrink-0 place-items-center rounded-full bg-brand-100 text-xs font-semibold text-brand-700">
                  {i + 1}
                </span>
                {v}
              </li>
            ))}
          </ol>
        </CardPad>
        <p className="mt-3 text-xs text-ink-faint">
          Full write-ups: <code>docs/ethics_privacy.md</code> and <code>docs/validation_plan.md</code>.
          Traditional assessment remains the standard comparison measure throughout.
        </p>
      </section>
    </div>
  );
}
