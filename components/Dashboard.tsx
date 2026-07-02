"use client";

import Link from "next/link";
import { useApi } from "@/lib/useApi";
import { DOMAIN_COLORS, DOMAIN_LABELS, type Insight } from "@/types";
import { Card, CardPad, ConfidenceBadge, DomainBadge, EmptyState, ErrorState, Loading } from "./ui";

interface DomainSummary {
  [domain: string]: {
    label: string;
    event_counts: Record<string, number>;
    total_events: number;
    features: Record<string, number | null>;
  };
}

const DOMAIN_ORDER = [
  "communication", "socialization", "daily_living", "motor", "emotional_regulation", "lifestyle_context",
];

export function Dashboard({ studentId }: { studentId: string }) {
  const detail = useApi<any>(`/api/students/${studentId}`, [studentId]);
  const domains = useApi<DomainSummary>(`/api/students/${studentId}/domain-summary`, [studentId]);
  const profile = useApi<any>(`/api/students/${studentId}/adaptive-profile`, [studentId]);
  const insights = useApi<Insight[]>(`/api/students/${studentId}/insights`, [studentId]);

  if (detail.error) return <ErrorState message={detail.error} />;
  if (detail.loading || !detail.data) return <Loading label="Loading student profile…" />;

  const p = detail.data.profile;
  const scores: Record<string, number> = profile.data?.assessment?.domain_scores || {};
  const pending =
    (insights.data || []).filter((i) => i.review_status === "pending").length;

  const ASSESS_KEY: Record<string, string> = {
    communication: "communication", daily_living: "daily_living",
    socialization: "socialization", motor: "motor_skills",
  };

  return (
    <div className="space-y-6">
      {/* Profile header */}
      <Card className="overflow-hidden">
        <div className="flex flex-col gap-4 p-6 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="grid h-12 w-12 place-items-center rounded-xl bg-brand-100 text-lg font-bold text-brand-700">
                {p.name.split(" ").map((n: string) => n[0]).join("")}
              </div>
              <div>
                <h1 className="text-xl font-semibold text-ink">{p.name}</h1>
                <p className="text-sm text-ink-faint">
                  Age {p.age} · {p.grade} grade · focus: {p.focus_areas.map((f: string) => DOMAIN_LABELS[f] || f).join(", ")}
                </p>
              </div>
            </div>
            <p className="mt-3 max-w-2xl text-sm text-ink-soft">{p.profile_summary}</p>
          </div>
          <div className="shrink-0 rounded-xl bg-surface-sunk px-5 py-4 text-center">
            <div className="label">Mock composite</div>
            <div className="mt-1 text-3xl font-semibold tabular-nums text-ink">
              {detail.data.profile.composite_score ?? profile.data?.assessment?.composite_score ?? "—"}
            </div>
            <div className="mt-0.5 text-[11px] text-ink-faint">adaptive behavior (mock)</div>
          </div>
        </div>
        <div className="flex flex-wrap gap-2 border-t border-slate-100 px-6 py-3">
          {Object.entries(p.consent)
            .filter(([, v]) => v === true)
            .map(([k]) => (
              <span key={k} className="pill bg-emerald-50 text-emerald-700">
                ✓ {k.replace("_", " ")} consent
              </span>
            ))}
        </div>
      </Card>

      {/* Domain cards */}
      {domains.loading ? (
        <Loading />
      ) : domains.data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {DOMAIN_ORDER.map((d) => {
            const dom = domains.data![d];
            if (!dom) return null;
            const color = DOMAIN_COLORS[d];
            const score = scores[ASSESS_KEY[d]];
            return (
              <div key={d} className="card card-pad">
                <div className="flex items-center justify-between">
                  <DomainBadge domain={d} />
                  {score !== undefined && (
                    <span className="text-sm font-semibold tabular-nums" style={{ color }}>
                      {score}
                    </span>
                  )}
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="text-2xl font-semibold tabular-nums text-ink">{dom.total_events}</span>
                  <span className="text-xs text-ink-faint">events observed</span>
                </div>
                <div className="mt-2 space-y-1">
                  {Object.entries(dom.event_counts)
                    .sort((a, b) => b[1] - a[1])
                    .slice(0, 3)
                    .map(([et, n]) => (
                      <div key={et} className="flex items-center justify-between text-xs text-ink-faint">
                        <span className="truncate">{et.replace(/_/g, " ")}</span>
                        <span className="tabular-nums">{n}</span>
                      </div>
                    ))}
                </div>
              </div>
            );
          })}
          <div className="card card-pad border-amber-200 bg-amber-50/40">
            <div className="pill bg-amber-100 text-amber-800">Pending review</div>
            <div className="mt-3 text-2xl font-semibold tabular-nums text-amber-700">{pending}</div>
            <p className="mt-1 text-xs text-amber-700/80">
              insight{pending === 1 ? "" : "s"} awaiting human review
            </p>
            <Link href="/cross-modal-insights" className="btn btn-ghost mt-3 !px-0 text-amber-700">
              Review insights →
            </Link>
          </div>
        </div>
      ) : null}

      {/* Goals + insights preview */}
      <div className="grid gap-4 lg:grid-cols-2">
        <CardPad>
          <h3 className="font-semibold text-ink">Goals &amp; intervention targets</h3>
          <div className="mt-3 space-y-3">
            {p.goals.map((g: any) => (
              <div key={g.goal_id} className="flex items-start gap-3">
                <DomainBadge domain={g.domain} />
                <div className="min-w-0">
                  <p className="text-sm text-ink-soft">{g.text}</p>
                  <span className="text-xs text-ink-faint capitalize">{g.status.replace("_", " ")}</span>
                </div>
              </div>
            ))}
          </div>
        </CardPad>
        <CardPad>
          <h3 className="font-semibold text-ink">Top cross-modal signals</h3>
          {insights.loading ? (
            <Loading />
          ) : (insights.data || []).length ? (
            <div className="mt-3 space-y-3">
              {(insights.data || [])
                .filter((i) => i.confidence !== "low")
                .slice(0, 3)
                .map((i) => (
                  <Link
                    key={i.insight_id}
                    href="/cross-modal-insights"
                    className="block rounded-lg border border-slate-100 p-3 transition hover:border-brand-200 hover:bg-brand-50/30"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-sm font-medium text-ink">{i.title}</span>
                      <ConfidenceBadge confidence={i.confidence} />
                    </div>
                    <p className="mt-1 line-clamp-2 text-xs text-ink-faint">{i.summary}</p>
                  </Link>
                ))}
            </div>
          ) : (
            <EmptyState title="No insights yet" hint="Insights are generated from the seeded data." />
          )}
        </CardPad>
      </div>
    </div>
  );
}
