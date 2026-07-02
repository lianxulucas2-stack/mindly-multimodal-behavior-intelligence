import type { Metadata } from "next";
import "./globals.css";
import { StudentProvider } from "@/lib/store";
import { Sidebar, Topbar } from "@/components/Nav";

export const metadata: Metadata = {
  title: "Mindly · Multimodal Behavioral Intelligence",
  description:
    "Wearable-enhanced behavioral pattern analysis and adaptive-functioning context tracking prototype. Not a diagnostic tool.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <StudentProvider>
          <div className="flex min-h-screen">
            <Sidebar />
            <div className="flex min-w-0 flex-1 flex-col">
              <Topbar />
              <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-6">{children}</main>
              <footer className="border-t border-slate-200 px-6 py-4 text-center text-xs text-ink-faint">
                Mindly Multimodal Behavioral Intelligence Platform — research prototype. Synthetic demo
                data only. Not a diagnostic tool; human-in-the-loop, clinician-facing decision support.
              </footer>
            </div>
          </div>
        </StudentProvider>
      </body>
    </html>
  );
}
