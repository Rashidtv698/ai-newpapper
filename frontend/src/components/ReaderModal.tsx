import { useEffect, useState } from "react";
import { articlesApi, type Article, type ArticleContent } from "../api/articles";

export function formatTimeAgo(dateStr: string | null): string {
  if (!dateStr) return "";
  // Ensure string is treated as UTC if lacking timezone offset
  const hasTz = dateStr.endsWith("Z") || dateStr.includes("+") || (dateStr.lastIndexOf("-") > 10);
  const normalized = hasTz ? dateStr : `${dateStr}Z`;
  const diffMs = Date.now() - new Date(normalized).getTime();
  const mins = Math.max(0, Math.floor(diffMs / 60000));
  if (mins < 1) return "Just now";
  if (mins < 60) return `${mins} min ago`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours} ${hours === 1 ? "hour" : "hours"} ago`;
  const days = Math.floor(hours / 24);
  return `${days} ${days === 1 ? "day" : "days"} ago`;
}

interface ReaderModalProps {
  article: Article | null;
  isOpen: boolean;
  onClose: () => void;
}

export default function ReaderModal({ article, isOpen, onClose }: ReaderModalProps) {
  const [content, setContent] = useState<ArticleContent | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!isOpen || !article) {
      setContent(null);
      return;
    }

    setLoading(true);
    articlesApi
      .getContent(article.id)
      .then((data) => setContent(data))
      .catch(() => {
        setContent({
          id: article.id,
          title: article.title,
          summary: article.summary,
          description: article.description,
          url: article.url,
          image_url: article.image_url,
          source: article.source.name,
          category: article.category?.name ?? null,
          published_at: article.published_at,
          paragraphs: article.summary ? [article.summary] : article.description ? [article.description] : [],
        });
      })
      .finally(() => setLoading(false));
  }, [isOpen, article]);

  useEffect(() => {
    if (!isOpen) return;

    document.body.style.overflow = "hidden";
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);

    return () => {
      document.body.style.overflow = "";
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen, onClose]);

  if (!isOpen || !article) return null;

  const timeAgo = formatTimeAgo(article.published_at);
  const displayImage = content?.image_url || article.image_url;

  return (
    <div
      role="dialog"
      aria-modal="true"
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center p-2.5 sm:p-5 backdrop-blur-sm max-w-full overflow-x-hidden"
      style={{ backgroundColor: "rgba(10, 14, 22, 0.65)" }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="flex max-h-[92vh] w-full max-w-[calc(100vw-1.25rem)] sm:max-w-[680px] flex-col overflow-hidden rounded-2xl bg-white text-ink border border-ink/20 shadow-2xl transition-all"
      >
        {/* Top Header Bar matching Daybreak layout */}
        <div className="flex items-center justify-between border-b border-ink/15 px-4 sm:px-6 py-3 bg-white sticky top-0 z-10 shrink-0">
          <div className="flex items-center gap-2 text-xs sm:text-sm font-semibold truncate mr-2">
            <span className="font-bold text-blue-700 truncate">{article.source.name}</span>
            {timeAgo && <span className="text-ink/50 shrink-0">· {timeAgo}</span>}
          </div>
          <button
            onClick={onClose}
            aria-label="Close reader"
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-ink/25 text-ink/70 hover:text-ink hover:bg-stone-100 transition text-base cursor-pointer"
          >
            ✕
          </button>
        </div>

        {/* Content Area with Detailed News */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-8 py-5 space-y-4">
          {/* Main Headline */}
          <h2 className="font-display text-xl sm:text-2xl lg:text-3xl font-black leading-tight tracking-tight text-ink">
            {article.title}
          </h2>

          {/* Featured Image if available */}
          {displayImage && (
            <div className="overflow-hidden rounded-xl border border-ink/20 bg-stone-100 max-h-[260px] sm:max-h-[380px]">
              <img
                src={displayImage}
                alt=""
                className="w-full h-full object-cover max-h-[260px] sm:max-h-[380px]"
                onError={(e) => {
                  (e.target as HTMLElement).parentElement?.remove();
                }}
              />
            </div>
          )}

          {/* Detailed Paragraphs */}
          <div className="space-y-3.5 text-[15px] sm:text-[17px] leading-[1.68] text-ink font-body">
            {loading ? (
              <div className="flex items-center gap-3 py-8 text-sm text-ink/60">
                <span className="inline-block h-3 w-3 animate-ping rounded-full bg-blue-600" />
                <span>Fetching detailed coverage directly from {article.source.name}…</span>
              </div>
            ) : content?.paragraphs && content.paragraphs.length > 0 ? (
              content.paragraphs.map((para, idx) => (
                <p key={idx} className="leading-relaxed">
                  {para}
                </p>
              ))
            ) : (
              <p className="leading-relaxed">
                {article.summary || article.description || "Detailed coverage available on the publisher's website."}
              </p>
            )}
          </div>
        </div>

        {/* Footer Buttons responsive for mobile */}
        <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5 border-t border-ink/15 px-4 sm:px-6 py-3 bg-white shrink-0">
          <a
            href={article.url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 hover:bg-blue-700 px-4 py-2.5 text-xs sm:text-sm font-semibold text-white shadow-xs transition w-full sm:w-auto text-center"
          >
            <span>Read Full Article on {article.source.name}</span>
            <span>↗</span>
          </a>
          <button
            onClick={onClose}
            className="rounded-lg border border-ink/30 px-4 py-2 text-xs sm:text-sm font-semibold text-ink/75 hover:text-ink hover:border-ink transition w-full sm:w-auto text-center cursor-pointer"
          >
            Done reading
          </button>
        </div>
      </div>
    </div>
  );
}
