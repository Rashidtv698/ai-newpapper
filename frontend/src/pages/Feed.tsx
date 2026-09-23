import { useAuth } from "../auth/useAuth";

export default function Feed() {
  const { user } = useAuth();
  const names = user?.categories.map((c) => c.name).join(", ") ?? "";

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-bold text-slate-900">Your feed</h1>
      <p className="mt-2 text-slate-600">
        Following: {names || "no categories selected yet"}
      </p>
      <div className="mt-10 rounded-xl border-2 border-dashed border-slate-300 bg-white p-12 text-center">
        <p className="font-medium text-slate-700">The news pipeline arrives in Phase 3</p>
        <p className="mt-1 text-sm text-slate-500">
          Once the worker fetches and summarizes articles, your personalized feed will
          render here.
        </p>
      </div>
    </div>
  );
}
