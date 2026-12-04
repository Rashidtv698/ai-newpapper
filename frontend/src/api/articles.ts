import api from "./client";
import type { Category } from "./auth";

export interface SourceInfo {
  id: number;
  name: string;
}

export interface Article {
  id: number;
  title: string;
  description: string | null;
  summary: string | null;
  url: string;
  image_url: string | null;
  published_at: string | null;
  status: string;
  keywords: string[] | null;
  source: SourceInfo;
  category: Category | null;
}

export interface ArticlePage {
  items: Article[];
  total: number;
  page: number;
  page_size: number;
}

export interface FeedParams {
  page?: number;
  page_size?: number;
  q?: string;
  category_id?: number;
  lang?: string;
}

export interface LanguageEdition {
  code: string;
  name: string;
  native_name: string;
  count: number;
}

export interface ArticleContent {
  id: number;
  title: string;
  summary: string | null;
  description: string | null;
  url: string;
  image_url: string | null;
  source: string;
  category: string | null;
  published_at: string | null;
  paragraphs: string[];
}

export interface CategoryCount {
  id: number;
  slug: string;
  name: string;
  followed: boolean;
  count: number;
}

export interface FeedCounts {
  total: number;
  followed_total: number;
  categories: CategoryCount[];
}

export const articlesApi = {
  feed: (params: FeedParams) =>
    api.get<ArticlePage>("/feed", { params }).then((r) => r.data),
  browseAll: (params: FeedParams) =>
    api
      .get<ArticlePage>("/articles", { params: { status: "summarized", ...params } })
      .then((r) => r.data),
  browseCategory: (categoryId: number, params: FeedParams) =>
    api
      .get<ArticlePage>(`/categories/${categoryId}/articles`, { params })
      .then((r) => r.data),
  feedCounts: (lang?: string) =>
    api.get<FeedCounts>("/feed/counts", { params: { lang } }).then((r) => r.data),
  languages: () => api.get<LanguageEdition[]>("/feed/languages").then((r) => r.data),
  getContent: (articleId: number) =>
    api.get<ArticleContent>(`/articles/${articleId}/content`).then((r) => r.data),
  refreshFeed: (lang?: string) =>
    api
      .post<{ status: string; new_articles: number; pending_processed: number; message: string }>(
        "/feed/refresh",
        null,
        { params: { lang } }
      )
      .then((r) => r.data),
};
