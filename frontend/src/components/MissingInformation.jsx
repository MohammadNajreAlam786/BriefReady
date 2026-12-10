import { HelpCircle, MessageSquarePlus } from "lucide-react";

export default function MissingInformation({ items = [] }) {
  return (
    <section
      aria-labelledby="missing-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-rose-100 p-2 text-rose-700">
            <HelpCircle className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="missing-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Missing Information
            </h2>
            <p className="text-xs text-slate-500">
              Important project details omitted from the request
            </p>
          </div>
        </div>
        <span className="rounded-full bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-700">
          {items.length} gaps
        </span>
      </div>

      {items.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
          No missing project decisions identified.
        </p>
      ) : (
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {items.map((item) => (
            <article
              key={item.id}
              className="flex flex-col justify-between rounded-xl border border-rose-100 bg-rose-50/25 p-4"
            >
              <div>
                <h3 className="text-sm font-semibold text-slate-900">
                  {item.missing_decision}
                </h3>
                <p className="mt-1.5 text-sm leading-relaxed text-slate-600">
                  <span className="font-medium text-slate-800">
                    Why it matters:{" "}
                  </span>
                  {item.why_it_matters}
                </p>
              </div>

              <div className="mt-3 flex items-start gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs text-slate-700">
                <MessageSquarePlus
                  className="mt-0.5 h-3.5 w-3.5 shrink-0 text-indigo-600"
                  aria-hidden="true"
                />
                <span>
                  <span className="font-medium text-slate-800">
                    Suggested clarification:{" "}
                  </span>
                  {item.suggested_clarification}
                </span>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
