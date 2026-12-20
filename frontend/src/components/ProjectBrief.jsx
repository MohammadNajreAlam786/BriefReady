import { Check, Copy, FileEdit, LayoutTemplate, Loader2, Sparkles } from "lucide-react";
import { BRIEF_SECTIONS, PROJECT_TEMPLATE_OPTIONS } from "../utils/formatters";

const STATUS_BADGE_STYLES = {
  Confirmed: "border-emerald-200 bg-emerald-50 text-emerald-700",
  Unclear: "border-sky-200 bg-sky-50 text-sky-700",
  "To be confirmed": "border-amber-200 bg-amber-50 text-amber-700",
};

const TEMPLATE_CHOICE_OPTIONS = PROJECT_TEMPLATE_OPTIONS.filter(
  (opt) => opt.id !== "auto"
);

export default function ProjectBrief({
  brief,
  templateAnalysis = null,
  isSwitchingTemplate = false,
  onSwitchTemplate,
  onUpdateField,
  onUpdateTemplateField,
  onCopyBrief,
  copiedKey,
}) {
  const hasTemplateFields =
    templateAnalysis &&
    Array.isArray(templateAnalysis.fields) &&
    templateAnalysis.fields.length > 0;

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
              {hasTemplateFields
                ? `${templateAnalysis.template_label} Brief`
                : "Generated Project Brief"}
            </h2>
            <p className="text-xs text-slate-500">
              Edit any field directly. Missing or ungrounded items remain &ldquo;To be
              confirmed&rdquo;.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {hasTemplateFields && onSwitchTemplate && (
            <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1">
              <LayoutTemplate className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
              <label
                htmlFor="active-template-switcher"
                className="text-xs font-medium text-slate-600"
              >
                Template:
              </label>
              <select
                id="active-template-switcher"
                value={templateAnalysis.selected_template}
                disabled={isSwitchingTemplate}
                onChange={(e) => onSwitchTemplate(e.target.value)}
                className="rounded border border-slate-300 bg-white px-2 py-1 text-xs font-semibold text-slate-800 focus:border-indigo-500 focus:outline-none disabled:opacity-60"
              >
                {TEMPLATE_CHOICE_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>
              {isSwitchingTemplate && (
                <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" aria-hidden="true" />
              )}
            </div>
          )}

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
      </div>

      {hasTemplateFields && templateAnalysis.suggestion_reason && (
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-indigo-100 bg-indigo-50/50 px-3.5 py-2 text-xs text-indigo-900">
          <div className="flex items-center gap-2">
            <Sparkles className="h-3.5 w-3.5 shrink-0 text-indigo-600" aria-hidden="true" />
            <span>{templateAnalysis.suggestion_reason}</span>
          </div>
          {templateAnalysis.selected_template !== templateAnalysis.suggested_template && (
            <span className="rounded-full border border-indigo-200 bg-white px-2 py-0.5 text-[11px] font-medium text-indigo-700">
              Manual override (suggested: {templateAnalysis.suggested_template})
            </span>
          )}
        </div>
      )}

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        {hasTemplateFields
          ? templateAnalysis.fields.map((field) => {
              const value = field.value ?? "To be confirmed";
              const isTbc =
                field.status === "To be confirmed" ||
                value.trim().toLowerCase() === "to be confirmed" ||
                !value.trim();
              const badgeStyle =
                STATUS_BADGE_STYLES[field.status] ||
                STATUS_BADGE_STYLES["To be confirmed"];
              const isWide =
                field.key.includes("overview") ||
                field.key === "problem_statement" ||
                field.key === "core_features" ||
                field.key === "customer_functionality";

              return (
                <div
                  key={field.key}
                  className={`rounded-xl border p-4 transition ${
                    isTbc
                      ? "border-amber-200/80 bg-amber-50/20"
                      : "border-slate-200 bg-slate-50/40"
                  } ${isWide ? "md:col-span-2" : ""}`}
                >
                  <div className="mb-2 flex items-center justify-between gap-2">
                    <label
                      htmlFor={`template-${field.key}`}
                      className="text-sm font-semibold text-slate-800"
                    >
                      {field.label}
                    </label>
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${badgeStyle}`}
                    >
                      {field.status}
                    </span>
                  </div>

                  <textarea
                    id={`template-${field.key}`}
                    rows={isWide ? 3 : 2}
                    value={value}
                    onChange={(e) =>
                      onUpdateTemplateField?.(field.key, e.target.value)
                    }
                    onBlur={(e) => {
                      if (!e.target.value.trim()) {
                        onUpdateTemplateField?.(field.key, "To be confirmed");
                      }
                    }}
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm leading-relaxed text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
                  />
                </div>
              );
            })
          : BRIEF_SECTIONS.map((section) => {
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
