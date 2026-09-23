import api from "./client";

export interface Category {
  id: number;
  slug: string;
  name: string;
}

export interface User {
  id: number;
  email: string;
  categories: Category[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const authApi = {
  login: (email: string, password: string) =>
    api.post<TokenResponse>("/auth/login", { email, password }).then((r) => r.data),
  register: (email: string, password: string, categoryIds: number[]) =>
    api
      .post<User>("/auth/register", { email, password, category_ids: categoryIds })
      .then((r) => r.data),
  me: () => api.get<User>("/me").then((r) => r.data),
  updatePreferences: (categoryIds: number[]) =>
    api.put<User>("/me/preferences", { category_ids: categoryIds }).then((r) => r.data),
  categories: () => api.get<Category[]>("/categories").then((r) => r.data),
};
