import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { isAxiosError } from "axios";
import { authApi } from "../api/auth";
import { useAuth } from "../auth/useAuth";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const { data: categories = [] } = useQuery({
    queryKey: ["categories"],
    queryFn: authApi.categories,
  });
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [selected, setSelected] = useState<number[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function toggleCategory(id: number) {
    setSelected((current) =>
      current.includes(id) ? current.filter((c) => c !== id) : [...current, id],
    );
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (selected.length === 0) {
      setError("Pick at least one section for your personalized edition.");
      return;
    }
    setSubmitting(true);
    try {
      await register(email, password, selected);
      navigate("/", { replace: true });
    } catch (err) {
      const detail =
        isAxiosError(err) && typeof err.response?.data?.detail === "string"
          ? err.response.data.detail
          : "Registration failed. Please try again.";
      setError(detail);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-paper px-4 py-10 text-ink">
      <h1 className="font-display text-3xl font-black tracking-tight sm:text-4xl">
        The AI Newspaper
      </h1>
      <p className="mt-1 mb-6 text-[10px] uppercase tracking-[0.3em] text-ink/60">
        Start your personalized edition
      </p>
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 border border-ink/40 bg-white p-6"
      >
        <h2 className="border-b border-ink/30 pb-2 font-display text-xl font-bold">
          Create an account
        </h2>
        <div>
          <label
            htmlFor="email"
            className="mb-1 block text-[10px] uppercase tracking-widest text-ink/70"
          >
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full border border-ink/40 px-3 py-2 text-sm focus:border-ink focus:outline-none"
          />
        </div>
        <div>
          <label
            htmlFor="password"
            className="mb-1 block text-[10px] uppercase tracking-widest text-ink/70"
          >
            Password
          </label>
          <input
            id="password"
            type="password"
            required
            minLength={8}
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border border-ink/40 px-3 py-2 text-sm focus:border-ink focus:outline-none"
          />
          <p className="mt-1 text-xs text-ink/55">At least 8 characters.</p>
        </div>
        <div>
          <span className="mb-2 block text-[10px] uppercase tracking-widest text-ink/70">
            Choose your sections
          </span>
          <div className="flex flex-wrap gap-2">
            {categories.map((category) => {
              const active = selected.includes(category.id);
              return (
                <button
                  key={category.id}
                  type="button"
                  onClick={() => toggleCategory(category.id)}
                  className={
                    active
                      ? "border border-ink bg-ink px-3 py-1 text-xs uppercase tracking-widest text-paper"
                      : "border border-ink/40 bg-white px-3 py-1 text-xs uppercase tracking-widest text-ink hover:border-ink"
                  }
                >
                  {category.name}
                </button>
              );
            })}
          </div>
        </div>
        {error !== null && (
          <p className="border border-red-800/30 bg-red-50 px-3 py-2 text-sm text-red-800">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-ink px-4 py-2 text-[11px] font-medium uppercase tracking-widest text-paper hover:bg-ink/80 disabled:opacity-50"
        >
          {submitting ? "Printing…" : "Subscribe"}
        </button>
        <p className="text-center text-sm text-ink/70">
          Already a subscriber?{" "}
          <Link to="/login" className="font-medium underline underline-offset-2">
            Sign in
          </Link>
        </p>
      </form>
    </div>
  );
}
