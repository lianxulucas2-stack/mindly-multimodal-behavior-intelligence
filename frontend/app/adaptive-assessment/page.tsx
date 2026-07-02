"use client";

import { useApi } from "@/lib/useApi";
import { DomainRadar } from "@/components/charts";
import { PageHeader, StudentScope } from "@/components/StudentScope";
import { Card, CardPad, EmptyState, ErrorState, InfoNote, Loading, Stat } from "@/components/ui";

const SUBDOMAIN_LABELS: Record<string, string> = {
  receptive: "Receptive", expressive: "Expressive", written: "Written",
  personal: "Personal", domestic: "Domestic", community: "Community",
  interpersonal_relationships: "Interpersonal", play_and_leisure: "Play & leisure", coping_skills: "Coping",
  gross_motor: "Gross motor", fine_motor: "Fine motor",
};

const SUBDOMAIN_GROUPS: Record<string, string[]> = {
  Communication: ["receptive", "expressive", "written"],
  "Daily Living": ["personal", "domestic", "community"],
  Socialization: ["interpersonal_relationships", "play_and_leisure", "coping_skills"],
  "Motor Skills": ["gross_motor", "fine_motor"],
};

const MAL_STYLE: Record<string, string> = {
  not_noted: "bg-emerald-50 text-emerald-700",
  monitor: "bg-amber-50 text-amber-700",
  elevated: "bg-rose-50 text-rose-700",
};

function ScaleBar({ value, max = 15 }: { value: number; max?: number }) {
  return (
    <div className="h-2 w-full rounded-full bg-surface-sunk">
      <div
        className="h-2 rounded-full bg-brand-500"
        style={{ width: `${Math.min(100, (value / max) * 100)}%` }}
      />
    </div>
  );
}

function AssessmentView({ studentId }: { studentId: string }) {
  const { data, loading, error } = useApi<any>(`/api/students/${studentId}/adaptive-profile`, [studentId]);

  if (error) return <ErrorState message={error} />;
  if (loading || !data) return <Loading label="Loading adaptive profile…" />;
  if (!data.assessment) return <EmptyState title="No adaptive assessment imported for this student" />;

  const a = data.assessment;
  const radar = Object.entries(a.domain_scores).map(([d, s]) => ({
    domain: d.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase()).replace("Motor Skills", "Motor"),
    score: s as number,
  }));

  return (
    <div className="space-y-5">
      <InfoNote tone="warn">
        This is <b>imported</b> mock assessment data used as a validation / comparison anchor. This
        application does <b>not</b> administer or score Vineland-3 or any standardized instrument. The
        domain structure is non-proprietary and inspired by common adaptive-functioning domains.
      </InfoNote>

      <div className="grid gap-4 lg:grid-cols-[1fr_1.1fr]">
        <Card>
          <div className="border-b border-slate-100 px-5 py-4">
            <div className="flex items-center justify-between">
              <div className="label">Adaptive behavior composite (mock)</div>
              <span className="text-xs text-ink-faint">
                {a.respondent_role} · {a.assessment_date}
              </span>
            </div>
            <div className="mt-1 text-4xl font-semibold tabular-nums text-ink">{a.composite_score}</div>
          </div>
          <div className="grid grid-cols-2 gap-4 p-5">
            {Object.entries(a.domain_scores).map(([d, s]) => (
              <Stat key={d} label={d.replace(/_/g, " ")} value={s as number} />
            ))}
          </div>
        </Card>

        <CardPad>
          <div className="label mb-1">Domain profile</div>
          <DomainRadar data={radar} />
        </CardPad>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        {Object.entries(SUBDOMAIN_GROUPS).map(([group, keys]) => (
          <CardPad key={group}>
            <div className="label mb-3">{group} — subdomains</div>
            <div className="space-y-3">
              {keys.map((k) => {
                const v = a.subdomain_scores[k];
                if (v === undefined) return null;
                return (
                  <div key={k}>
                    <div className="mb-1 flex items-center justify-between text-sm">
                      <span className="text-ink-soft">{SUBDOMAIN_LABELS[k]}</span>
                      <span className="font-medium tabular-nums text-ink">{v}</span>
                    </div>
                    <ScaleBar value={v} />
                  </div>
                );
              })}
            </div>
          </CardPad>
        ))}
      </div>

      {a.maladaptive_notes && Object.keys(a.maladaptive_notes).length > 0 && (
        <CardPad>
          <div className="label mb-3">Optional challenge-behavior notes (mock)</div>
          <div className="flex flex-wrap gap-2">
            {Object.entries(a.maladaptive_notes).map(([k, v]) => (
              <span key={k} className={`pill ${MAL_STYLE[v as string] || "bg-slate-100 text-slate-600"}`}>
                {k.replace(/_/g, " ")}: {(v as string).replace("_", " ")}
              </span>
            ))}
          </div>
        </CardPad>
      )}

      <p className="text-xs text-ink-faint">{data.disclaimer}</p>
    </div>
  );
}

export default function AdaptiveAssessmentPage() {
  return (
    <div>
      <PageHeader
        title="Adaptive Assessment Profile"
        subtitle="Imported mock adaptive-behavior domain and subdomain profile used as a comparison anchor."
      />
      <StudentScope>{(sid) => <AssessmentView studentId={sid} />}</StudentScope>
    </div>
  );
}
