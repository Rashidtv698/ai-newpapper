import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { isAxiosError } from "axios";
import { useAuth } from "../auth/useAuth";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/", { replace: true });
    } catch (err) {
      const detail =
        isAxiosError(err) && typeof err.response?.data?.detail === "string"
          ? err.response.data.detail
          : "Login failed. Check your credentials and try again.";
      setError(detail);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-paper px-4 text-ink">
      <h1 className="font-display text-3xl font-black tracking-tight sm:text-4xl">
        The AI Newspaper
      </h1>
      <p className="mt-1 mb-6 text-[10px] uppercase tracking-[0.3em] text-ink/60">
        Summarized by machines · Curated by you
      </p>
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 border border-ink/40 bg-white p-6"
      >
        <h2 className="border-b border-ink/30 pb-2 font-display text-xl font-bold">
          Sign in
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
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full border border-ink/40 px-3 py-2 text-sm focus:border-ink focus:outline-none"
          />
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
          {submitting ? "Signing in…" : "Sign in"}
        </button>
        <p className="text-center text-sm text-ink/70">
          No subscription yet?{" "}
          <Link to="/register" className="font-medium underline underline-offset-2">
            Create an account
          </Link>
        </p>
      </form>
    </div>
  );
}
