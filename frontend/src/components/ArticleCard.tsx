import { useState } from "react";
import type { Article } from "../api/articles";

function formatDate(value: string | null): string {
  if (value === null) {
    return "";
  }
  return new Date(value).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export default function ArticleCard({
  article,
  featured = false,
}: {
  article: Article;
  featured?: boolean;
}) {
  const [imageBroken, setImageBroken] = useState(false);
  const showImage = article.image_url !== null && !imageBroken;

  return (
    <article
      className={
        featured
          ? "border-b border-ink/40 pb-6"
          : "border-b border-ink/20 py-5 first:pt-0"
      }
    >
      <div className="flex gap-4">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 text-[10px] uppercase tracking-[0.2em]">
            {article.category !== null && (
              <span className="bg-ink px-1.5 py-0.5 font-bold text-paper">
                {article.category.name}
              </span>
            )}
            <span className="text-ink/60">{formatDate(article.published_at)}</span>
          </div>
          <h2
            className={
              featured
                ? "mt-2 font-display text-3xl font-bold leading-tight sm:text-4xl"
                : "mt-1.5 font-display text-xl font-bold leading-snug"
            }
          >
            <a
              href={article.url}
              target="_blank"
              rel="noreferrer"
              className="hover:underline"
            >
              {article.title}
            </a>
          </h2>
          {article.summary !== null && (
            <p
              className={
                featured
                  ? "mt-3 text-base leading-relaxed text-ink/80"
                  : "mt-1.5 text-sm leading-relaxed text-ink/75"
              }
            >
              {article.summary}
            </p>
          )}
          {article.keywords !== null && article.keywords.length > 0 && (
            <p className="mt-2 text-[10px] uppercase tracking-widest text-ink/50">
              Filed under: {article.keywords.join(" · ")}
            </p>
          )}
          <div className="mt-2 flex items-center gap-3 text-[10px] uppercase tracking-widest text-ink/60">
            <span className="font-bold">{article.source.name}</span>
            <a
              href={article.url}
              target="_blank"
              rel="noreferrer"
              className="underline underline-offset-2 hover:text-ink"
            >
              Read the original ↗
            </a>
          </div>
        </div>
        {showImage && (
          <img
            src={article.image_url ?? undefined}
            alt=""
            loading="lazy"
            onError={() => setImageBroken(true)}
            className={
              featured
                ? "h-44 w-56 flex-none border border-ink/20 object-cover sm:h-56 sm:w-72"
                : "h-24 w-28 flex-none border border-ink/20 object-cover"
            }
          />
        )}
      </div>
    </article>
  );
}
