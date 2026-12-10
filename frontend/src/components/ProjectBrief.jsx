import { Check, Copy, FileEdit } from "lucide-react";
import { BRIEF_SECTIONS } from "../utils/formatters";

export default function ProjectBrief({
  brief,
  onUpdateField,
  onCopyBrief,
  copiedKey,
}) {
  return (
    <section
      id="brief-section"
      aria-labelledby="brief-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-indigo-100 p-2 text-indigo-700">
            <FileEdit className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="brief-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Generated Project Brief
            </h2>
            <p className="text-xs text-slate-500">
              Edit any field directly. Unresolved items default to &ldquo;To be
              confirmed&rdquo;.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onCopyBrief}
          className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {copiedKey === "brief" ? (
            <>
              <Check className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copied Complete Brief</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copy Complete Brief</span>
            </>
          )}
        </button>
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        {BRIEF_SECTIONS.map((section) => {
          const value = brief?.[section.key] ?? "To be confirmed";
          const isUnresolved =
            value.trim().toLowerCase() === "to be confirmed" ||
            value.trim() === "";

          return (
            <div
              key={section.key}
              className={`rounded-xl border p-4 transition ${
                isUnresolved
                  ? "border-amber-200/80 bg-amber-50/20"
                  : "border-slate-200 bg-slate-50/40"
              } ${section.key === "project_overview" || section.key === "features" ? "md:col-span-2" : ""}`}
            >
              <div className="mb-2 flex items-center justify-between gap-2">
                <label
                  htmlFor={`brief-${section.key}`}
                  className="text-sm font-semibold text-slate-800"
                >
                  {section.label}
                </label>
                {isUnresolved ? (
                  <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-700">
                    To be confirmed
                  </span>
                ) : (
                  <span className="rounded-full border border-slate-200 bg-white px-2 py-0.5 text-[11px] font-medium text-slate-500">
                    Editable
                  </span>
                )}
              </div>

              <textarea
                id={`brief-${section.key}`}
                rows={section.key === "features" || section.key === "scope_of_work" ? 3 : 2}
                value={value}
                onChange={(e) => onUpdateField(section.key, e.target.value)}
                onBlur={(e) => {
                  if (!e.target.value.trim()) {
                    onUpdateField(section.key, "To be confirmed");
                  }
                }}
                className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm leading-relaxed text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>
          );
        })}
      </div>
    </section>
  );
}
