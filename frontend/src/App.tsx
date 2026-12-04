import { useEffect, useState } from "react";
import { Route, Routes } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { AuthProvider } from "./auth/AuthProvider";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import Feed from "./pages/Feed";
import Login from "./pages/Login";
import Register from "./pages/Register";
import { articlesApi } from "./api/articles";

function MainFeed() {
  const [selectedLang, setSelectedLang] = useState<string>(() => {
    return localStorage.getItem("news_language") || "en";
  });
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [refreshMessage, setRefreshMessage] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const queryClient = useQueryClient();

  const languagesQuery = useQuery({
    queryKey: ["languages"],
    queryFn: articlesApi.languages,
    staleTime: 60_000,
  });

  const triggerRefresh = async (targetLang?: string, showToast = true) => {
    const langToFetch = targetLang ?? selectedLang;
    try {
      setIsRefreshing(true);
      if (showToast) setRefreshMessage(null);
      const res = await articlesApi.refreshFeed(langToFetch);
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["articles"] }),
        queryClient.invalidateQueries({ queryKey: ["feedCounts"] }),
        queryClient.invalidateQueries({ queryKey: ["languages"] }),
      ]);
      if (showToast) {
        setRefreshMessage(
          res.new_articles > 0
            ? `+${res.new_articles} new articles`
            : "Archive up to date"
        );
        setTimeout(() => setRefreshMessage(null), 4000);
      }
    } catch {
      await queryClient.invalidateQueries({ queryKey: ["articles"] });
      if (showToast) {
        setRefreshMessage("Dispatches reloaded");
        setTimeout(() => setRefreshMessage(null), 3000);
      }
    } finally {
      setIsRefreshing(false);
    }
  };

  // Automatically fetch latest news on page refresh / initial load
  useEffect(() => {
    triggerRefresh(selectedLang, false);
  }, []);

  // Fetch news immediately when user clicks each language
  const handleSelectLang = (lang: string) => {
    setSelectedLang(lang);
    localStorage.setItem("news_language", lang);
    triggerRefresh(lang, true);
  };

  const handleRefresh = () => {
    triggerRefresh(selectedLang, true);
  };

  const searchSlot = (
    <form
      onSubmit={(e) => e.preventDefault()}
      className="flex items-center gap-1.5 w-full lg:w-auto"
    >
      <div className="relative flex-1 lg:w-60">
        <input
          type="search"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search headlines & archives…"
          className="w-full border border-ink/40 bg-white/90 px-3 py-1.5 text-xs font-body placeholder:text-ink/40 focus:border-ink focus:bg-white focus:outline-none rounded-sm min-h-[36px]"
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => setSearchQuery("")}
            className="absolute right-2 top-1/2 -translate-y-1/2 text-xs font-bold opacity-60 hover:opacity-100 cursor-pointer p-1"
            title="Clear search"
          >
            ✕
          </button>
        )}
      </div>
      <button
        type="submit"
        className="bg-ink px-3.5 py-1.5 text-xs font-black uppercase tracking-wider text-paper hover:bg-ink/80 transition rounded-sm cursor-pointer shadow-xs min-h-[36px] shrink-0"
      >
        Search
      </button>
    </form>
  );

  return (
    <Layout
      languages={languagesQuery.data}
      selectedLang={selectedLang}
      onSelectLang={handleSelectLang}
      onRefresh={handleRefresh}
      isRefreshing={isRefreshing}
      refreshMessage={refreshMessage}
      searchSlot={searchSlot}
    >
      <Feed
        lang={selectedLang}
        searchQuery={searchQuery}
        onClearSearch={() => setSearchQuery("")}
      />
    </Layout>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <MainFeed />
            </ProtectedRoute>
          }
        />
      </Routes>
    </AuthProvider>
  );
}
