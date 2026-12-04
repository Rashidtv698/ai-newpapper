import { useState, useRef, useEffect } from "react";
import type { LanguageEdition } from "../api/articles";

interface LanguageDropdownProps {
  languages?: LanguageEdition[];
  selectedLang?: string;
  onSelectLang: (code: string) => void;
}

export default function LanguageDropdown({
  languages = [],
  selectedLang = "en",
  onSelectLang,
}: LanguageDropdownProps) {
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const activeLanguage = languages.find((l) => l.code === selectedLang) ?? {
    code: selectedLang,
    name: selectedLang.toUpperCase(),
    native_name: selectedLang.toUpperCase(),
    count: 0,
  };

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
      }
    }

    if (isOpen) {
      document.addEventListener("mousedown", handleClickOutside);
      document.addEventListener("keydown", handleKeyDown);
    }
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen]);

  return (
    <div className="relative inline-block text-left" ref={containerRef}>
      <button
        type="button"
        onClick={() => setIsOpen((prev) => !prev)}
        className="inline-flex items-center gap-2 rounded-full border-2 border-ink/40 bg-white/90 hover:bg-white hover:border-ink px-3 py-1 text-xs font-bold text-ink shadow-xs transition cursor-pointer select-none"
        aria-haspopup="listbox"
        aria-expanded={isOpen}
        title="Select language edition"
      >
        <span className="text-sm leading-none">🌐</span>
        <span className="font-bold tracking-wide">{activeLanguage.native_name}</span>
        {activeLanguage.count > 0 && (
          <span className="text-[10px] text-ink/60 font-semibold">({activeLanguage.count})</span>
        )}
        <span
          className={`text-[9px] text-ink/60 transition-transform duration-200 ${
            isOpen ? "rotate-180" : ""
          }`}
        >
          ▼
        </span>
      </button>

      {isOpen && (
        <div
          role="listbox"
          className="absolute right-0 mt-1.5 w-64 rounded-xl border-2 border-ink bg-paper text-ink shadow-2xl z-50 overflow-hidden divide-y divide-ink/15"
        >
          <div className="bg-ink/5 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-ink/60">
            Language Editions
          </div>
          <div className="py-1 max-h-72 overflow-y-auto">
            {languages.map((lang) => {
              const isSelected = lang.code === selectedLang;
              return (
                <button
                  key={lang.code}
                  type="button"
                  onClick={() => {
                    onSelectLang(lang.code);
                    setIsOpen(false);
                  }}
                  className={`w-full flex items-center justify-between px-3.5 py-2.5 text-left text-xs transition cursor-pointer ${
                    isSelected
                      ? "bg-ink text-paper font-bold"
                      : "hover:bg-white text-ink/90 font-medium"
                  }`}
                  role="option"
                  aria-selected={isSelected}
                >
                  <div className="flex flex-col">
                    <span className="text-sm font-bold leading-tight">{lang.native_name}</span>
                    <span
                      className={`text-[10px] tracking-wider uppercase ${
                        isSelected ? "text-paper/75" : "text-ink/50"
                      }`}
                    >
                      {lang.name} Edition
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span
                      className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${
                        isSelected
                          ? "bg-paper/20 text-paper"
                          : "bg-ink/10 text-ink/70"
                      }`}
                    >
                      {lang.count}
                    </span>
                    {isSelected && <span className="text-xs font-black">✓</span>}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
