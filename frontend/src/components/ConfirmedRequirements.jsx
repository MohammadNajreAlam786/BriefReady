import { CheckCircle2, Quote, ShieldCheck } from "lucide-react";

export default function ConfirmedRequirements({ items = [] }) {
  return (
    <section
      aria-labelledby="confirmed-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-emerald-100 p-2 text-emerald-700">
            <CheckCircle2 className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="confirmed-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Confirmed Requirements
            </h2>
            <p className="text-xs text-slate-500">
              Explicitly stated in the original client message
            </p>
          </div>
        </div>
        <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">
          {items.length} confirmed
        </span>
      </div>

      {items.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
          No explicit concrete requirements could be confirmed from the wording
          alone. Clarify core deliverables with the client before committing scope.
        </p>
      ) : (
        <ul className="mt-4 space-y-3">
          {items.map((item) => (
            <li
              key={item.id}
              className="rounded-xl border border-emerald-100 bg-emerald-50/30 p-4"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <h3 className="text-sm font-semibold text-slate-900">
                  {item.title}
                </h3>
                <span className="inline-flex items-center gap-1 rounded-full border border-emerald-200 bg-white px-2.5 py-0.5 text-xs font-medium text-emerald-700">
                  <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
                  {item.evidence_indicator || "Explicitly stated"}
                </span>
              </div>

              <p className="mt-1.5 text-sm text-slate-600">
                {item.explanation}
              </p>

              <div className="mt-3 flex items-start gap-2 rounded-lg border border-emerald-200/70 bg-white px-3 py-2 text-xs text-slate-700">
                <Quote
                  className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600"
                  aria-hidden="true"
                />
                <div className="space-y-1">
                  <div>
                    <span className="font-medium text-slate-500">
                      Original quote:{" "}
                    </span>
                    <span className="font-mono text-slate-900">
                      &ldquo;{item.original_quote}&rdquo;
                    </span>
                  </div>
                  {Array.isArray(item.evidence_quotes) &&
                    item.evidence_quotes.length > 1 && (
                      <div className="space-y-0.5 border-t border-emerald-100 pt-1">
                        {item.evidence_quotes.slice(1).map((extraQuote, qIdx) => (
                          <div key={qIdx}>
                            <span className="font-medium text-slate-500">
                              Supporting quote {qIdx + 2}:{" "}
                            </span>
                            <span className="font-mono text-slate-900">
                              &ldquo;{extraQuote}&rdquo;
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
