import { useState } from "react";
import type { Article } from "../api/articles";
import { formatTimeAgo } from "./ReaderModal";

export default function ArticleCard({
  article,
  featured = false,
  secondaryLead = false,
  onOpenReader,
}: {
  article: Article;
  featured?: boolean;
  secondaryLead?: boolean;
  onOpenReader?: (article: Article) => void;
}) {
  const [imageBroken, setImageBroken] = useState(false);
  const showImage = article.image_url !== null && !imageBroken;

  const handleCardClick = () => {
    if (onOpenReader) {
      onOpenReader(article);
    }
  };

  // GRAND BROADSHEET LEAD STORY
  if (featured) {
    return (
      <article className="border-b-2 border-ink pb-8 mb-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Main Headline & Article Text (7 cols on laptop, order-2 on mobile) */}
          <div className={`${showImage ? "lg:col-span-7" : "lg:col-span-12"} order-2 lg:order-1 flex flex-col justify-between`}>
            <div>
              {/* Category Kicker */}
              <div className="flex items-center gap-2.5 text-[11px] uppercase tracking-[0.25em] font-bold">
                {article.category !== null && (
                  <span className="bg-ink px-2 py-0.5 text-paper">
                    {article.category.name}
                  </span>
                )}
                <span className="text-ink/60">{formatTimeAgo(article.published_at)}</span>
                <span className="text-ink/40">·</span>
                <span className="text-ink/80 font-bold">{article.source.name}</span>
              </div>

              {/* Grand Headline */}
              <h2 className="mt-3 font-display text-3xl sm:text-4xl lg:text-5xl font-black leading-[1.08] tracking-tight">
                <button
                  type="button"
                  onClick={handleCardClick}
                  className="text-left hover:underline hover:text-ink/85 transition cursor-pointer"
                >
                  {article.title}
                </button>
              </h2>

              {/* Subtitle / Teaser */}
              {article.description && article.summary && article.description !== article.summary && (
                <p className="mt-3 text-base sm:text-lg font-display italic leading-snug text-ink/80">
                  {article.description}
                </p>
              )}

              {/* Lead Summary with Dropcap */}
              {article.summary !== null && (
                <div className="mt-4 font-body text-base sm:text-lg leading-relaxed text-ink/90 newspaper-dropcap">
                  {article.summary}
                </div>
              )}
            </div>

            {/* Bottom Meta & Action buttons */}
            <div className="mt-6 pt-4 border-t border-ink/20">
              {article.keywords !== null && article.keywords.length > 0 && (
                <p className="text-[10px] uppercase tracking-widest text-ink/60 mb-2 font-semibold">
                  Filed under: {article.keywords.join(" · ")}
                </p>
              )}
              <div className="flex items-center justify-between text-[11px] uppercase tracking-widest">
                <span className="font-bold text-ink">Source: {article.source.name}</span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handleCardClick}
                    className="font-bold underline underline-offset-2 hover:bg-ink hover:text-paper px-2 py-1 transition cursor-pointer"
                  >
                    Read detailed story ↗
                  </button>
                  <a
                    href={article.url}
                    target="_blank"
                    rel="noreferrer"
                    title="Open publisher website"
                    className="text-ink/60 hover:text-ink px-1"
                  >
                    ⎋
                  </a>
                </div>
              </div>
            </div>
          </div>

          {/* Large Hero Photo (5 cols on laptop, order-1 on mobile - image first!) */}
          {showImage && (
            <div className="lg:col-span-5 order-1 lg:order-2 flex flex-col cursor-pointer" onClick={handleCardClick}>
              <div className="overflow-hidden border-2 border-ink shadow-sm bg-stone-200">
                <img
                  src={article.image_url!}
                  alt=""
                  loading="eager"
                  onError={() => setImageBroken(true)}
                  className="w-full aspect-[16/10] sm:aspect-[4/3] object-cover transition duration-300 hover:scale-105"
                />
              </div>
              <p className="mt-2 text-[10px] uppercase tracking-wider text-ink/60 text-right">
                Wire dispatch via {article.source.name}
              </p>
            </div>
          )}
        </div>
      </article>
    );
  }

  // SECONDARY LEAD (Top fold side-column)
  if (secondaryLead) {
    return (
      <article className="border-b border-ink/30 pb-5 mb-5 last:border-b-0 last:pb-0 last:mb-0">
        {showImage && (
          <div
            className="mb-3 overflow-hidden border border-ink/40 bg-stone-200 cursor-pointer"
            onClick={handleCardClick}
          >
            <img
              src={article.image_url!}
              alt=""
              loading="lazy"
              onError={() => setImageBroken(true)}
              className="w-full aspect-[16/10] object-cover hover:scale-105 transition duration-300"
            />
          </div>
        )}
        <div className="flex items-center gap-2 text-[10px] uppercase tracking-widest font-bold mb-1.5">
          {article.category !== null && (
            <span className="text-ink/80">{article.category.name}</span>
          )}
          <span className="text-ink/40">·</span>
          <span className="text-ink/60">{formatTimeAgo(article.published_at)}</span>
        </div>
        <h3 className="font-display text-xl sm:text-2xl font-black leading-tight">
          <button
            type="button"
            onClick={handleCardClick}
            className="text-left hover:underline cursor-pointer"
          >
            {article.title}
          </button>
        </h3>
        {article.summary !== null && (
          <p className="mt-2 text-xs sm:text-sm leading-relaxed text-ink/80 line-clamp-3">
            {article.summary}
          </p>
        )}
        <div className="mt-3 flex items-center justify-between text-[10px] uppercase tracking-wider text-ink/60 font-semibold">
          <span>{article.source.name}</span>
          <button
            type="button"
            onClick={handleCardClick}
            className="underline underline-offset-2 hover:text-ink cursor-pointer font-bold"
          >
            Read story ↗
          </button>
        </div>
      </article>
    );
  }

  // STANDARD BROADSHEET COLUMN CARD
  return (
    <article className="flex flex-col h-full border-b border-ink/20 pb-6">
      {/* Large prominent image at the top of the column */}
      {showImage && (
        <div
          className="mb-3.5 overflow-hidden border border-ink/35 bg-stone-200 cursor-pointer"
          onClick={handleCardClick}
        >
          <img
            src={article.image_url!}
            alt=""
            loading="lazy"
            onError={() => setImageBroken(true)}
            className="w-full aspect-[16/10] sm:aspect-[3/2] object-cover hover:scale-105 transition duration-300"
          />
        </div>
      )}

      {/* Category Kicker & Date */}
      <div className="flex items-center gap-2 text-[10px] uppercase tracking-[0.2em] font-bold mb-1.5">
        {article.category !== null && (
          <span className="bg-ink/10 px-1.5 py-0.5 text-ink">
            {article.category.name}
          </span>
        )}
        <span className="text-ink/60">{formatTimeAgo(article.published_at)}</span>
      </div>

      {/* Broadsheet Headline */}
      <h3 className="font-display text-lg sm:text-xl font-bold leading-snug">
        <button
          type="button"
          onClick={handleCardClick}
          className="text-left hover:underline cursor-pointer"
        >
          {article.title}
        </button>
      </h3>

      {/* Article Summary */}
      {article.summary !== null && (
        <p className="mt-2 text-xs sm:text-sm leading-relaxed text-ink/80 line-clamp-4 font-body">
          {article.summary}
        </p>
      )}

      {/* Keywords */}
      {article.keywords !== null && article.keywords.length > 0 && (
        <p className="mt-2 text-[9px] uppercase tracking-wider text-ink/50">
          {article.keywords.slice(0, 3).join(" · ")}
        </p>
      )}

      {/* Source Footer */}
      <div className="mt-auto pt-3 border-t border-ink/20 flex items-center justify-between text-[10px] uppercase tracking-wider text-ink/65 font-bold">
        <span>{article.source.name}</span>
        <button
          type="button"
          onClick={handleCardClick}
          className="underline underline-offset-2 hover:text-ink font-semibold cursor-pointer"
        >
          Read story ↗
        </button>
      </div>
    </article>
  );
}
