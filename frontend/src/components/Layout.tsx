import type { ReactNode } from "react";
import { useAuth } from "../auth/useAuth";

export default function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const today = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });

  return (
    <div className="min-h-screen bg-paper text-ink">
      <header className="border-b-4 border-ink">
        <div className="mx-auto max-w-5xl px-4">
          <div className="flex items-baseline justify-between border-b border-ink/30 py-2 text-[11px] uppercase tracking-widest text-ink/70">
            <span className="truncate">{user?.email}</span>
            <span className="hidden sm:inline">Personal Edition</span>
          </div>
          <div className="py-5 text-center sm:py-7">
            <h1 className="font-display text-4xl font-black tracking-tight sm:text-6xl">
              The AI Newspaper
            </h1>
            <p className="mt-2 text-[10px] uppercase tracking-[0.3em] text-ink/60 sm:text-[11px]">
              Summarized by machines · Curated by you
            </p>
          </div>
          <div className="flex items-center justify-between border-t border-ink/30 py-2 text-[11px] uppercase tracking-widest text-ink/70">
            <span>{today}</span>
            <button
              onClick={logout}
              className="border border-ink px-2 py-0.5 font-medium text-ink hover:bg-ink hover:text-paper"
            >
              Log out
            </button>
          </div>
        </div>
      </header>
      <main>{children}</main>
      <footer className="mt-12 border-t border-ink/30">
        <div className="mx-auto max-w-5xl px-4 py-4 text-center text-[10px] uppercase tracking-[0.3em] text-ink/50">
          The AI Newspaper · All articles belong to their publishers
        </div>
      </footer>
    </div>
  );
}
