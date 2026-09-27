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
  feedCounts: () => api.get<FeedCounts>("/feed/counts").then((r) => r.data),
};
