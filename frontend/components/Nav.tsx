"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { StudentPicker } from "./StudentPicker";

const SECTIONS: { heading: string; links: { href: string; label: string; icon: string }[] }[] = [
  {
    heading: "Overview",
    links: [
      { href: "/", label: "Home", icon: "◎" },
      { href: "/students", label: "Student Dashboard", icon: "▦" },
    ],
  },
  {
    heading: "Capture & Import",
    links: [{ href: "/upload", label: "Upload Center", icon: "⇪" }],
  },
  {
    heading: "Per-Student Analysis",
    links: [
      { href: "/transcript-analysis", label: "Transcript Analysis", icon: "❝" },
      { href: "/video-analysis", label: "Video Behavior", icon: "◇" },
      { href: "/apple-watch-context", label: "Apple Watch Context", icon: "♥" },
      { href: "/analytics", label: "Analytics", icon: "∿" },
      { href: "/adaptive-assessment", label: "Adaptive Assessment", icon: "▨" },
      { href: "/multimodal-timeline", label: "Multimodal Timeline", icon: "≣" },
      { href: "/cross-modal-insights", label: "Cross-Modal Insights", icon: "✦" },
      { href: "/assessment-comparison", label: "Assessment Comparison", icon: "⇄" },
    ],
  },
  {
    heading: "Research & Transparency",
    links: [
      { href: "/cohort-research", label: "Cohort Research", icon: "◉" },
      { href: "/json-viewer", label: "JSON Viewer", icon: "{}" },
      { href: "/ethics", label: "Ethics & Validation", icon: "⚖" },
    ],
  },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden w-64 shrink-0 border-r border-slate-200 bg-white lg:flex lg:flex-col">
      <div className="flex items-center gap-2.5 border-b border-slate-200 px-5 py-4">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-brand-600 text-sm font-bold text-white">
          M
        </div>
        <div>
          <div className="text-sm font-semibold leading-tight text-ink">Mindly</div>
          <div className="text-[11px] leading-tight text-ink-faint">Behavioral Intelligence</div>
        </div>
      </div>
      <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4 scroll-thin">
        {SECTIONS.map((section) => (
          <div key={section.heading}>
            <div className="px-3 pb-1.5 text-[10px] font-semibold uppercase tracking-widest text-slate-400">
              {section.heading}
            </div>
            <div className="space-y-0.5">
              {section.links.map((l) => {
                const active = pathname === l.href;
                return (
                  <Link
                    key={l.href}
                    href={l.href}
                    className={`nav-link ${active ? "nav-link-active" : ""}`}
                  >
                    <span className="w-4 text-center text-ink-faint">{l.icon}</span>
                    {l.label}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>
      <div className="border-t border-slate-200 px-4 py-3 text-[11px] text-ink-faint">
        Prototype · mock mode · synthetic data
      </div>
    </aside>
  );
}

export function Topbar() {
  return (
    <header className="sticky top-0 z-20 flex items-center justify-between gap-4 border-b border-slate-200 bg-white/90 px-6 py-3 backdrop-blur">
      <div className="flex items-center gap-3">
        <span className="lg:hidden text-sm font-semibold text-ink">Mindly</span>
        <span className="hidden text-sm text-ink-faint md:inline">
          Multimodal behavioral pattern analysis · decision support
        </span>
      </div>
      <StudentPicker />
    </header>
  );
}
