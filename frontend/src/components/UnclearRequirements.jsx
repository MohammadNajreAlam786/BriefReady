import { AlertTriangle, Quote } from "lucide-react";

export default function UnclearRequirements({ items = [] }) {
  return (
    <section
      aria-labelledby="unclear-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-amber-100 p-2 text-amber-700">
            <AlertTriangle className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="unclear-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Unclear Requirements
            </h2>
            <p className="text-xs text-slate-500">
              Mentioned in the request, but ambiguous or open to interpretation
            </p>
          </div>
        </div>
        <span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-700">
          {items.length} unclear
        </span>
      </div>

      {items.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
          No ambiguous phrasing detected.
        </p>
      ) : (
        <ul className="mt-4 space-y-3">
          {items.map((item) => (
            <li
              key={item.id}
              className="rounded-xl border border-amber-100 bg-amber-50/30 p-4"
            >
              <h3 className="text-sm font-semibold text-slate-900">
                {item.requirement}
              </h3>

              <div className="mt-2.5 flex items-start gap-2 rounded-lg border border-amber-200/70 bg-white px-3 py-2 text-xs text-slate-700">
                <Quote
                  className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-600"
                  aria-hidden="true"
                />
                <span>
                  <span className="font-medium text-slate-500">
                    Original wording:{" "}
                  </span>
                  <span className="font-mono text-slate-900">
                    &ldquo;{item.original_wording}&rdquo;
                  </span>
                </span>
              </div>

              <p className="mt-2.5 text-sm leading-relaxed text-slate-600">
                <span className="font-medium text-slate-800">
                  Why clarification is needed:{" "}
                </span>
                {item.why_clarification_needed}
              </p>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
