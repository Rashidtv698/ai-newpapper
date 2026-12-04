import type { ReactNode } from "react";
import { useAuth } from "../auth/useAuth";
import type { LanguageEdition } from "../api/articles";
import LanguageDropdown from "./LanguageDropdown";

export default function Layout({
  children,
  languages,
  selectedLang,
  onSelectLang,
  onRefresh,
  isRefreshing = false,
  refreshMessage = null,
  searchSlot = null,
}: {
  children: ReactNode;
  languages?: LanguageEdition[];
  selectedLang?: string;
  onSelectLang?: (lang: string) => void;
  onRefresh?: () => void;
  isRefreshing?: boolean;
  refreshMessage?: string | null;
  searchSlot?: ReactNode;
}) {
  const { user, logout } = useAuth();
  const today = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });

  return (
    <div className="min-h-screen bg-paper text-ink selection:bg-ink selection:text-paper w-full max-w-full overflow-x-hidden">
      {/* Broadsheet Newspaper Header */}
      <header className="border-b-4 border-ink w-full max-w-full overflow-hidden">
        <div className="mx-auto max-w-[1360px] px-3.5 sm:px-8">
          {/* Top Ears & Header Bar */}
          <div className="flex items-center justify-between border-b border-ink/40 py-2 text-[10px] sm:text-[11px] uppercase tracking-wider text-ink/75">
            {/* Left Ear */}
            <div className="flex flex-col text-left leading-tight">
              <span className="font-bold text-ink">Global Daily Dispatch</span>
              <span className="text-[9px] sm:text-[10px] text-ink/60">Vol. CXLVIII · Late City Final</span>
            </div>

            {/* Center Tagline (hidden on very small phones, shown on sm+) */}
            <div className="hidden sm:block text-center flex-1 px-4">
              <span className="text-[10px] sm:text-[11px] font-semibold tracking-[0.2em] text-ink/80">
                “All the News Synthesized by Machines · Curated for the Reader”
              </span>
            </div>

            {/* Right Ear (User & Logout) */}
            <div className="flex items-center justify-end gap-2 text-right">
              <span className="hidden md:inline truncate max-w-[130px] font-medium text-ink/70" title={user?.email}>
                {user?.email}
              </span>
              <button
                onClick={logout}
                className="border border-ink px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider text-ink hover:bg-ink hover:text-paper transition cursor-pointer"
              >
                Log out
              </button>
            </div>
          </div>

          {/* Grand Masthead Title */}
          <div className="py-5 sm:py-8 text-center border-b border-ink/20">
            <h1 className="font-display text-4xl sm:text-6xl md:text-7xl lg:text-8xl font-black tracking-tight uppercase leading-none select-none">
              The AI Newspaper
            </h1>
            <div className="mt-2.5 flex items-center justify-center gap-2 sm:gap-3">
              <span className="h-[1px] w-8 sm:w-28 bg-ink/40" />
              <p className="text-[9px] sm:text-xs uppercase tracking-[0.25em] sm:tracking-[0.35em] text-ink/70 font-semibold truncate">
                An Autonomous Journal of Global Record
              </p>
              <span className="h-[1px] w-8 sm:w-28 bg-ink/40" />
            </div>
          </div>

          {/* Classic Dateline & Multilingual Edition Bar */}
          <div className="border-y-2 border-ink py-2.5 text-[11px] uppercase tracking-widest text-ink/80">
            {/* Desktop View (lg+): Single row justify-between */}
            <div className="hidden lg:flex items-center justify-between gap-4">
              {/* Left: Date & Refresh Latest Button */}
              <div className="flex items-center gap-2.5 font-bold shrink-0">
                <span className="text-base leading-none">❖</span>
                <span>{today}</span>
                {onRefresh && (
                  <>
                    <span className="text-ink/30">|</span>
                    <button
                      type="button"
                      onClick={onRefresh}
                      disabled={isRefreshing}
                      className="inline-flex items-center gap-1.5 border border-ink/40 bg-white/70 hover:bg-ink hover:text-paper px-2.5 py-1 text-[10px] font-black uppercase tracking-wider transition rounded shadow-xs cursor-pointer disabled:opacity-60"
                      title="Fetch latest news from live wires"
                    >
                      <span className={`text-xs ${isRefreshing ? "inline-block animate-spin" : ""}`}>↻</span>
                      <span>{isRefreshing ? "Fetching Wire…" : "Refresh News"}</span>
                    </button>
                    {refreshMessage && (
                      <span className="text-[10px] font-bold text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded">
                        {refreshMessage}
                      </span>
                    )}
                  </>
                )}
              </div>

              {/* Center: Language Edition Dropdown Selector */}
              {languages && languages.length > 0 && onSelectLang && (
                <div className="flex items-center gap-2 shrink-0">
                  <span className="font-bold text-ink/60 hidden sm:inline">Edition:</span>
                  <LanguageDropdown
                    languages={languages}
                    selectedLang={selectedLang}
                    onSelectLang={onSelectLang}
                  />
                </div>
              )}

              {/* Right: Search moved above into dateline bar */}
              {searchSlot && (
                <div className="flex items-center shrink-0">
                  {searchSlot}
                </div>
              )}
            </div>

            {/* Mobile/Tablet View (< lg): Balanced responsive stacked rows */}
            <div className="flex lg:hidden flex-col gap-2.5 w-full">
              {/* Row 1: Date on Left, Edition Dropdown on Right */}
              <div className="flex items-center justify-between gap-2 w-full">
                <div className="flex items-center gap-1.5 font-bold text-[10px] sm:text-xs truncate">
                  <span className="text-sm leading-none">❖</span>
                  <span className="truncate">{today}</span>
                </div>
                {languages && languages.length > 0 && onSelectLang && (
                  <div className="shrink-0">
                    <LanguageDropdown
                      languages={languages}
                      selectedLang={selectedLang}
                      onSelectLang={onSelectLang}
                    />
                  </div>
                )}
              </div>

              {/* Row 2: Refresh News Button + Message */}
              {onRefresh && (
                <div className="flex items-center justify-between gap-2 w-full pt-1 border-t border-ink/10">
                  <button
                    type="button"
                    onClick={onRefresh}
                    disabled={isRefreshing}
                    className="inline-flex items-center gap-1.5 border border-ink/40 bg-white/80 hover:bg-ink hover:text-paper px-3 py-1.5 text-[10px] sm:text-xs font-black uppercase tracking-wider transition rounded shadow-xs cursor-pointer disabled:opacity-60"
                    title="Fetch latest news from live wires"
                  >
                    <span className={`text-xs ${isRefreshing ? "inline-block animate-spin" : ""}`}>↻</span>
                    <span>{isRefreshing ? "Fetching Wire…" : "Refresh News"}</span>
                  </button>
                  {refreshMessage && (
                    <span className="text-[10px] font-bold text-blue-700 bg-blue-50 border border-blue-200 px-2 py-0.5 rounded truncate max-w-[180px]">
                      {refreshMessage}
                    </span>
                  )}
                </div>
              )}

              {/* Row 3: Full-width Search Bar */}
              {searchSlot && (
                <div className="w-full pt-1">
                  {searchSlot}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Broadsheet Main Content Spread */}
      <main className="mx-auto max-w-[1360px] px-3.5 sm:px-8 py-5 sm:py-6 w-full max-w-full overflow-hidden">
        {children}
      </main>

      {/* Authentic Broadsheet Footer */}
      <footer className="mt-16 border-t-4 border-ink bg-paper pt-8 pb-12">
        <div className="mx-auto max-w-[1360px] px-4 sm:px-8">
          <div className="border-b border-ink/30 pb-6 text-center">
            <h2 className="font-display text-2xl font-black uppercase tracking-wider">
              The AI Newspaper
            </h2>
            <p className="mt-1 text-xs text-ink/60 uppercase tracking-[0.2em]">
              Published daily from worldwide automated wire syndications
            </p>
          </div>
          <div className="mt-6 flex flex-col sm:flex-row items-center justify-between text-[11px] uppercase tracking-wider text-ink/50 gap-3">
            <span>© {new Date().getFullYear()} The AI Newspaper · All articles belong to original publishers</span>
            <span>Real-time RSS & Full-Text AI Digest</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
