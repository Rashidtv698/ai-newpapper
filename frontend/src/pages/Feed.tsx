import { useEffect, useState, type FormEvent } from "react";
import { keepPreviousData, useInfiniteQuery, useQuery } from "@tanstack/react-query";
import { articlesApi } from "../api/articles";
import ArticleCard from "../components/ArticleCard";

const PAGE_SIZE = 20;
const SEARCH_DEBOUNCE_MS = 350;

/** "all" = the whole wire, "my-edition" = followed categories, number = one section. */
type Tab = "all" | "my-edition" | number;

export default function Feed() {
  const [searchInput, setSearchInput] = useState("");
  const [q, setQ] = useState("");
  const [activeTab, setActiveTab] = useState<Tab>("all");

  // Live search: the filter follows the input after a short pause, so
  // clearing the box also clears the filter without touching any button.
  useEffect(() => {
    const timer = setTimeout(() => setQ(searchInput.trim()), SEARCH_DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [searchInput]);

  const countsQuery = useQuery({
    queryKey: ["feedCounts"],
    queryFn: articlesApi.feedCounts,
    staleTime: 60_000,
  });

  const feedQuery = useInfiniteQuery({
    queryKey: ["articles", { activeTab, q }],
    placeholderData: keepPreviousData,
    queryFn: ({ pageParam }) => {
      const params = {
        page: pageParam,
        page_size: PAGE_SIZE,
        q: q === "" ? undefined : q,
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
    typeof activeTab === "number"
      ? categories.find((c) => c.id === activeTab)
      : undefined;
  const articles = feedQuery.data?.pages.flatMap((page) => page.items) ?? [];
  const [lead, ...rest] = articles;
  const total = feedQuery.data?.pages[0]?.total ?? 0;

  const navButtonClass = (active: boolean) =>
    active
      ? "border-b-2 border-ink pb-0.5 font-bold text-ink"
      : "pb-0.5 text-ink/55 hover:text-ink";

  function handleSearch(event: FormEvent) {
    event.preventDefault();
    setQ(searchInput.trim());
  }

  function clearSearch() {
    setSearchInput("");
    setQ("");
  }

  return (
    <div className="mx-auto max-w-3xl px-4">
      <nav className="flex flex-wrap items-center justify-center gap-x-5 gap-y-1.5 border-b border-ink/30 py-3 text-[11px] uppercase tracking-widest">
        <button
          type="button"
          onClick={() => setActiveTab("all")}
          className={navButtonClass(activeTab === "all")}
        >
          All
          <span className="ml-1 text-ink/45">
            ({countsQuery.data?.total ?? 0})
          </span>
        </button>
        <button
          type="button"
          onClick={() => setActiveTab("my-edition")}
          className={navButtonClass(activeTab === "my-edition")}
          title="The sections you follow"
        >
          My edition
          <span className="ml-1 text-ink/45">
            ({countsQuery.data?.followed_total ?? 0})
          </span>
        </button>
        {categories.map((category) => (
          <button
            key={category.id}
            type="button"
            onClick={() => setActiveTab(category.id)}
            className={navButtonClass(activeTab === category.id)}
            title={category.followed ? "In your edition" : undefined}
          >
            {category.followed && <span className="mr-0.5">•</span>}
            {category.name}
            <span className="ml-1 text-ink/45">({category.count})</span>
          </button>
        ))}
      </nav>

      <form onSubmit={handleSearch} className="flex justify-end gap-2 py-3">
        <input
          type="search"
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          placeholder="Search the news…"
          className="w-48 border border-ink/40 bg-white px-3 py-1.5 font-body text-sm placeholder:text-ink/40 focus:border-ink focus:outline-none sm:w-60"
        />
        <button
          type="submit"
          className="bg-ink px-3 py-1.5 text-[11px] font-medium uppercase tracking-widest text-paper hover:bg-ink/80"
        >
          Search
        </button>
        {(searchInput !== "" || q !== "") && (
          <button
            type="button"
            onClick={clearSearch}
            className="border border-ink/40 px-2.5 py-1.5 text-[11px] font-medium uppercase tracking-widest text-ink/70 hover:border-ink hover:text-ink"
          >
            ✕ Clear
          </button>
        )}
      </form>

      <div className="border-t border-ink/30">
        {feedQuery.isLoading && (
          <p className="py-16 text-center font-display text-lg italic text-ink/50">
            Setting the type…
          </p>
        )}
        {feedQuery.isError && (
          <p className="my-4 border border-ink/40 bg-white px-3 py-2 text-sm text-red-800">
            Could not load your feed. Please try refreshing.
          </p>
        )}
        {!feedQuery.isLoading && !feedQuery.isError && articles.length === 0 && (
          <div className="my-6 border border-ink/40 bg-white px-6 py-12 text-center">
            {q !== "" ? (
              <p className="font-display text-lg italic text-ink/70">
                Nothing in the archive matches “{q}”.
              </p>
            ) : (
              <>
                <p className="font-display text-lg italic text-ink/70">
                  {activeCategory
                    ? `No stories filed under ${activeCategory.name} yet`
                    : activeTab === "my-edition"
                      ? "No stories in your edition yet"
                      : "No stories on the wire yet"}
                </p>
                <p className="mt-2 text-sm text-ink/55">
                  The presses are waiting — check back soon.
                </p>
              </>
            )}
          </div>
        )}
        {lead !== undefined && <ArticleCard article={lead} featured />}
        {rest.map((article) => (
          <ArticleCard key={article.id} article={article} />
        ))}
      </div>

      {feedQuery.hasNextPage && (
        <div className="py-6 text-center">
          <button
            type="button"
            onClick={() => feedQuery.fetchNextPage()}
            disabled={feedQuery.isFetchingNextPage}
            className="border border-ink px-4 py-2 text-[11px] font-medium uppercase tracking-widest text-ink hover:bg-ink hover:text-paper disabled:opacity-50"
          >
            {feedQuery.isFetchingNextPage ? "Setting the type…" : "Load more stories"}
          </button>
        </div>
      )}
      {articles.length > 0 && (
        <p className="pb-2 text-center text-[10px] uppercase tracking-widest text-ink/45">
          {q !== ""
            ? `Showing ${articles.length} of ${total} stories for “${q}”`
            : `Showing ${articles.length} of ${total} stories`}
        </p>
      )}
    </div>
  );
}
