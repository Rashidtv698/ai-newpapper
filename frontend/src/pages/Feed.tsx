import { useEffect, useState } from "react";
import { keepPreviousData, useInfiniteQuery, useQuery } from "@tanstack/react-query";
import { articlesApi, type Article } from "../api/articles";
import ArticleCard from "../components/ArticleCard";
import ReaderModal, { formatTimeAgo } from "../components/ReaderModal";

const PAGE_SIZE = 24;
const SEARCH_DEBOUNCE_MS = 350;

/** "all" = the whole wire, "my-edition" = followed categories, number = one section. */
type Tab = "all" | "my-edition" | number;

export default function Feed({
  lang = "en",
  searchQuery = "",
  onClearSearch,
}: {
  lang?: string;
  searchQuery?: string;
  onClearSearch?: () => void;
}) {
  const [q, setQ] = useState(searchQuery);
  const [activeTab, setActiveTab] = useState<Tab>("all");
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => setQ(searchQuery.trim()), SEARCH_DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  const countsQuery = useQuery({
    queryKey: ["feedCounts", lang],
    queryFn: () => articlesApi.feedCounts(lang),
    staleTime: 60_000,
  });

  const feedQuery = useInfiniteQuery({
    queryKey: ["articles", { activeTab, q, lang }],
    placeholderData: keepPreviousData,
    queryFn: ({ pageParam }) => {
      const params = {
        page: pageParam,
        page_size: PAGE_SIZE,
        q: q === "" ? undefined : q,
        lang,
      };
      if (activeTab === "all") {
        return articlesApi.browseAll(params);
      }
      if (activeTab === "my-edition") {
        return articlesApi.feed(params);
      }
      return articlesApi.browseCategory(activeTab, params);
    },
    initialPageParam: 1,
    getNextPageParam: (lastPage) => {
      const fetched = lastPage.page * lastPage.page_size;
      return fetched < lastPage.total ? lastPage.page + 1 : undefined;
    },
  });

  const categories = countsQuery.data?.categories ?? [];
  const activeCategory =
    typeof activeTab === "number" ? categories.find((c) => c.id === activeTab) : undefined;
  const articles = feedQuery.data?.pages.flatMap((page) => page.items) ?? [];

  // Front-page layout hierarchy:
  // - lead: Front page grand headline (left side headline/details, right side image on laptop; image first on mobile)
  // - rest: 3-column broadsheet grid below the lead story (3 news in a row)
  const [lead, ...rest] = articles;
  const total = feedQuery.data?.pages[0]?.total ?? 0;

  const navButtonClass = (active: boolean) =>
    active
      ? "bg-ink text-paper font-black px-2.5 py-1 text-xs tracking-widest shadow-sm"
      : "text-ink/70 hover:text-ink hover:underline font-bold px-2 py-1 text-xs tracking-widest";

  return (
    <div className="w-full">
      {/* Newspaper Section Ribbon - Kept strictly in ONE line on laptop view, smooth swipe on mobile */}
      <div className="border-b-2 border-ink pb-2.5 mb-6 w-full max-w-full overflow-hidden">
        <div className="w-full max-w-full">
          {/* Section tabs */}
          <nav className="flex items-center gap-x-2 sm:gap-x-3 uppercase overflow-x-auto scrollbar-none whitespace-nowrap w-full py-0.5 px-0.5">
            <button
              type="button"
              onClick={() => setActiveTab("all")}
              className={`${navButtonClass(activeTab === "all")} shrink-0`}
            >
              All
              <span className="ml-1 text-[10px] opacity-75">
                ({countsQuery.data?.total ?? 0})
              </span>
            </button>
            <button
              type="button"
              onClick={() => setActiveTab("my-edition")}
              className={`${navButtonClass(activeTab === "my-edition")} shrink-0`}
              title="Sections you follow"
            >
              My Edition
              <span className="ml-1 text-[10px] opacity-75">
                ({countsQuery.data?.followed_total ?? 0})
              </span>
            </button>
            <span className="text-ink/30 shrink-0">|</span>
            {categories.map((category) => (
              <button
                key={category.id}
                type="button"
                onClick={() => setActiveTab(category.id)}
                className={`${navButtonClass(activeTab === category.id)} shrink-0`}
                title={category.followed ? "In your personalized edition" : undefined}
              >
                {category.followed && <span className="mr-0.5">•</span>}
                {category.name}
                <span className="ml-1 text-[10px] opacity-60">({category.count})</span>
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Active Search Filter Banner if searching */}
      {q && (
        <div className="mb-6 flex items-center justify-between border border-ink/30 bg-white/80 px-4 py-2 text-xs font-semibold">
          <div className="flex items-center gap-2">
            <span className="uppercase tracking-wider text-ink/60 text-[10px]">Filtering Wire:</span>
            <span className="font-bold text-ink">“{q}”</span>
            <span className="text-[10px] text-ink/60">({total} matching stories)</span>
          </div>
          {onClearSearch && (
            <button
              type="button"
              onClick={onClearSearch}
              className="font-bold uppercase tracking-wider text-[10px] text-ink underline hover:bg-ink hover:text-paper px-2 py-0.5 transition cursor-pointer"
            >
              Clear Filter ✕
            </button>
          )}
        </div>
      )}

      {/* Loading state */}
      {feedQuery.isLoading && (
        <div className="py-24 text-center">
          <p className="font-display text-3xl italic text-ink/60">
            Setting the type for today's broadsheet edition…
          </p>
          <p className="mt-2 text-xs uppercase tracking-widest text-ink/40">
            Fetching wires across global desks
          </p>
        </div>
      )}

      {/* Error state */}
      {feedQuery.isError && (
        <div className="my-6 border-2 border-ink bg-white p-6 text-center">
          <p className="font-display text-lg text-red-800 font-bold">
            Could not retrieve wire dispatches at this time.
          </p>
          <button
            onClick={() => feedQuery.refetch()}
            className="mt-3 border border-ink px-4 py-1 text-xs font-bold uppercase tracking-wider hover:bg-ink hover:text-paper"
          >
            Retry Connection
          </button>
        </div>
      )}

      {/* Empty archive state */}
      {!feedQuery.isLoading && !feedQuery.isError && articles.length === 0 && (
        <div className="my-10 border-2 border-ink bg-white/50 p-12 text-center">
          {q !== "" ? (
            <p className="font-display text-2xl italic text-ink/75">
              Nothing in the archive matches “{q}”.
            </p>
          ) : (
            <>
              <p className="font-display text-2xl italic text-ink/75">
                {activeCategory
                  ? `No dispatches filed under ${activeCategory.name} yet`
                  : activeTab === "my-edition"
                  ? "No stories in your followed sections yet"
                  : "No stories filed on the wire yet"}
              </p>
              <p className="mt-2 text-xs uppercase tracking-widest text-ink/50">
                The presses are standing by — check back shortly.
              </p>
            </>
          )}
        </div>
      )}

      {/* TOP FOLD: LEAD STORY */}
      {!feedQuery.isLoading && lead !== undefined && (
        <section className="mb-8 pb-8 border-b-4 border-ink">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-start">
            {/* LEFT SIDE ON LAPTOP: HEADLINE AND DETAILS (ORDER-2 ON MOBILE, LG:ORDER-1 ON LAPTOP) */}
            <div
              className={`${
                lead.image_url ? "lg:col-span-7" : "lg:col-span-12"
              } order-2 lg:order-1 flex flex-col justify-between`}
            >
              <div>
                {/* Category Kicker & Date */}
                <div className="flex items-center gap-2.5 text-[11px] uppercase tracking-[0.25em] font-bold">
                  {lead.category !== null && (
                    <span className="bg-ink px-2 py-0.5 text-paper">
                      {lead.category.name}
                    </span>
                  )}
                  <span className="text-ink/60">{formatTimeAgo(lead.published_at)}</span>
                  <span className="text-ink/40">·</span>
                  <span className="text-ink/80 font-bold">{lead.source.name}</span>
                </div>

                {/* Grand Headline */}
                <h2 className="mt-3 font-display text-2xl sm:text-3xl lg:text-5xl font-black leading-tight sm:leading-[1.12] tracking-tight text-ink">
                  <button
                    type="button"
                    onClick={() => setSelectedArticle(lead)}
                    className="text-left hover:underline hover:text-ink/85 transition cursor-pointer"
                  >
                    {lead.title}
                  </button>
                </h2>

                {/* Teaser Subtitle if distinct */}
                {lead.description && lead.summary && lead.description !== lead.summary && (
                  <p className="mt-3 text-base sm:text-lg font-display italic leading-snug text-ink/80">
                    {lead.description}
                  </p>
                )}

                {/* Lead Summary with Dropcap */}
                {lead.summary !== null && (
                  <div className="mt-4 font-body text-base sm:text-lg leading-relaxed text-ink/90 newspaper-dropcap">
                    {lead.summary}
                  </div>
                )}
              </div>

              {/* Bottom Meta & Action buttons */}
              <div className="mt-6 pt-4 border-t border-ink/20">
                {lead.keywords !== null && lead.keywords.length > 0 && (
                  <p className="text-[10px] uppercase tracking-widest text-ink/60 mb-2 font-semibold">
                    Filed under: {lead.keywords.join(" · ")}
                  </p>
                )}
                <div className="flex items-center justify-between text-[11px] uppercase tracking-widest">
                  <span className="font-bold text-ink">Source: {lead.source.name}</span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setSelectedArticle(lead)}
                      className="font-bold underline underline-offset-2 hover:bg-ink hover:text-paper px-2 py-1 transition cursor-pointer"
                    >
                      Read detailed story ↗
                    </button>
                    <a
                      href={lead.url}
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

            {/* RIGHT SIDE ON LAPTOP: IMAGE (ORDER-1 ON MOBILE - IMAGE FIRST!) */}
            {lead.image_url && (
              <div
                className="lg:col-span-5 order-1 lg:order-2 flex flex-col cursor-pointer"
                onClick={() => setSelectedArticle(lead)}
              >
                <div className="overflow-hidden border-2 border-ink shadow-sm bg-stone-200">
                  <img
                    src={lead.image_url}
                    alt=""
                    loading="eager"
                    className="w-full aspect-[16/11] sm:aspect-[4/3] object-cover transition duration-300 hover:scale-[1.02]"
                  />
                </div>
                <div className="mt-1.5 flex items-center justify-between text-[10px] uppercase tracking-wider text-ink/60 font-semibold">
                  <span>Featured Lead Dispatch</span>
                  <span>Photo via {lead.source.name}</span>
                </div>
              </div>
            )}
          </div>
        </section>
      )}

      {/* BELOW THE FOLD: MULTI-COLUMN BROADSHEET GRID */}
      {!feedQuery.isLoading && rest.length > 0 && (
        <section className="mt-8">
          {/* Section Masthead Ribbon */}
          <div className="flex items-center justify-between border-b-2 border-ink pb-2 mb-8">
            <h3 className="font-display text-xl sm:text-2xl font-black uppercase tracking-wider">
              {q !== ""
                ? `Search Dispatches for “${q}”`
                : activeCategory
                ? `${activeCategory.name} Reports`
                : "The Wire · General Reports & Features"}
            </h3>
            <span className="text-[10px] font-bold uppercase tracking-widest text-ink/60">
              Showing {articles.length} of {total} stories
            </span>
          </div>

          {/* 3 Column Newspaper Grid - 3 news in a row */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 lg:gap-10">
            {rest.map((article) => (
              <ArticleCard key={article.id} article={article} onOpenReader={setSelectedArticle} />
            ))}
          </div>
        </section>
      )}

      {/* Load More Dispatches */}
      {feedQuery.hasNextPage && (
        <div className="mt-14 py-8 text-center border-t border-ink/20">
          <button
            type="button"
            onClick={() => feedQuery.fetchNextPage()}
            disabled={feedQuery.isFetchingNextPage}
            className="border-2 border-ink bg-white px-8 py-3 text-xs font-black uppercase tracking-[0.25em] text-ink hover:bg-ink hover:text-paper transition shadow-sm disabled:opacity-50"
          >
            {feedQuery.isFetchingNextPage ? "Setting Type…" : "Load More Wire Dispatches ▾"}
          </button>
        </div>
      )}

      {/* All Caught Up */}
      {!feedQuery.hasNextPage && articles.length > 0 && (
        <div className="mt-12 py-8 text-center text-xs font-bold uppercase tracking-[0.25em] text-ink/40 border-t border-ink/20">
          ❖ You have reached the end of today's edition ❖
        </div>
      )}

      {/* In-Page Detailed News Reader Modal (Daybreak style) */}
      <ReaderModal
        article={selectedArticle}
        isOpen={Boolean(selectedArticle)}
        onClose={() => setSelectedArticle(null)}
      />
    </div>
  );
}
