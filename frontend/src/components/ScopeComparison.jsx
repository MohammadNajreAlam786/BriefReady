import { useState } from "react";
import {
  AlertCircle,
  Check,
  Copy,
  Eraser,
  FileInput,
  GitCompareArrows,
  HelpCircle,
  History,
  Loader2,
  MinusCircle,
  PencilLine,
  PlusCircle,
  Trash2,
} from "lucide-react";
import { MAX_REQUEST_LENGTH, compareScopeRequests } from "../services/api";
import {
  INPUT_LANGUAGE_OPTIONS,
  OUTPUT_LANGUAGE_OPTIONS,
  formatScopeComparisonReport,
} from "../utils/formatters";
import { PROVIDER_OPTIONS } from "../utils/providerSelection";

const PRIORITY_STYLES = {
  High: "border-rose-200 bg-rose-50 text-rose-700",
  Medium: "border-amber-200 bg-amber-50 text-amber-700",
  Low: "border-slate-200 bg-slate-100 text-slate-700",
};

const IMPACT_STYLES = {
  None: "border-slate-200 bg-slate-50 text-slate-700",
  Low: "border-sky-200 bg-sky-50 text-sky-700",
  Medium: "border-amber-200 bg-amber-50 text-amber-800",
  High: "border-rose-200 bg-rose-50 text-rose-700",
};

export default function ScopeComparison({
  currentAnalysis = null,
  selectedProvider,
  onSelectProvider,
  geminiStatus = null,
  inputLanguage = "auto",
  onSelectInputLanguage,
  outputLanguage = "en",
  onSelectOutputLanguage,
  scopeHistory = [],
  onAddHistory,
  onClearHistory,
  onCopy,
  copiedKey,
  onBackendOnline,
  onBackendOffline,
}) {
  const [originalRequest, setOriginalRequest] = useState(
    currentAnalysis?.original_request || ""
  );
  const [updatedRequest, setUpdatedRequest] = useState("");
  const [scopeResult, setScopeResult] = useState(
    scopeHistory[0]?.result || null
  );
  const [isComparing, setIsComparing] = useState(false);
  const [validationError, setValidationError] = useState("");
  const [apiError, setApiError] = useState("");

  const handleLoadCurrentAnalysis = () => {
    if (!currentAnalysis?.original_request) return;
    setOriginalRequest(currentAnalysis.original_request);
    setValidationError("");
    setApiError("");
  };

  const handleClear = () => {
    setOriginalRequest("");
    setUpdatedRequest("");
    setScopeResult(null);
    setValidationError("");
    setApiError("");
  };

  const handleCompare = async (event) => {
    event?.preventDefault();
    setApiError("");

    const origTrimmed = originalRequest.trim();
    const updTrimmed = updatedRequest.trim();

    if (!origTrimmed || !updTrimmed) {
      setValidationError(
        "Please enter both the original and updated client requests before comparing scope."
      );
      return;
    }

    if (origTrimmed.length < 5 || updTrimmed.length < 5) {
      setValidationError(
        "Both requests must contain at least 5 characters for reliable comparison."
      );
      return;
    }

    if (
      originalRequest.length > MAX_REQUEST_LENGTH ||
      updatedRequest.length > MAX_REQUEST_LENGTH
    ) {
      setValidationError(
        `Requests must not exceed the ${MAX_REQUEST_LENGTH.toLocaleString()} character limit.`
      );
      return;
    }

    setValidationError("");
    setIsComparing(true);

    try {
      const priorBrief =
        currentAnalysis &&
        currentAnalysis.original_request.trim() === origTrimmed
          ? currentAnalysis.project_brief
          : null;

      const result = await compareScopeRequests({
        originalRequest: origTrimmed,
        updatedRequest: updTrimmed,
        provider: selectedProvider,
        originalBrief: priorBrief,
        inputLanguage,
        outputLanguage,
      });

      setScopeResult(result);
      onAddHistory?.(result);
      onBackendOnline?.();
    } catch (error) {
      setApiError(
        error?.message || "Failed to compare client requests for scope changes."
      );
      if (error?.isNetworkError) {
        onBackendOffline?.();
      }
    } finally {
      setIsComparing(false);
    }
  };

  const geminiUnavailable = geminiStatus && geminiStatus.available === false;

  return (
    <div className="space-y-6">
      {/* Scope Comparison Input Card */}
      <section
        aria-labelledby="scope-heading"
        className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8"
      >
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-3xl">
            <h1
              id="scope-heading"
              className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl"
            >
              Smart Scope-Change Detection
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-slate-600 sm:text-base">
              Compare an original client request against an updated request to
              identify evidence-grounded additions, modifications, removals, and
              uncertain scope changes.
            </p>
          </div>

          {currentAnalysis?.original_request && (
            <button
              type="button"
              onClick={handleLoadCurrentAnalysis}
              disabled={isComparing}
              className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100"
            >
              <FileInput className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Load Current Analysis Request</span>
            </button>
          )}
        </div>

        <form onSubmit={handleCompare} className="mt-6 space-y-5" noValidate>
          <div className="grid gap-4 lg:grid-cols-2">
            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label
                  htmlFor="scope-original-input"
                  className="text-sm font-medium text-slate-800"
                >
                  Original Client Request
                </label>
                <span className="text-xs text-slate-500">
                  {originalRequest.length.toLocaleString()} /{" "}
                  {MAX_REQUEST_LENGTH.toLocaleString()}
                </span>
              </div>
              <textarea
                id="scope-original-input"
                rows={5}
                value={originalRequest}
                onChange={(e) => {
                  setOriginalRequest(e.target.value);
                  if (validationError) setValidationError("");
                  if (apiError) setApiError("");
                }}
                placeholder="Paste the initial project request..."
                className="w-full rounded-xl border border-slate-300 bg-slate-50/60 px-4 py-3 text-sm leading-relaxed text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>

            <div>
              <div className="mb-1.5 flex items-center justify-between">
                <label
                  htmlFor="scope-updated-input"
                  className="text-sm font-medium text-slate-800"
                >
                  Updated Client Request
                </label>
                <span className="text-xs text-slate-500">
                  {updatedRequest.length.toLocaleString()} /{" "}
                  {MAX_REQUEST_LENGTH.toLocaleString()}
                </span>
              </div>
              <textarea
                id="scope-updated-input"
                rows={5}
                value={updatedRequest}
                onChange={(e) => {
                  setUpdatedRequest(e.target.value);
                  if (validationError) setValidationError("");
                  if (apiError) setApiError("");
                }}
                placeholder="Paste the revised client request..."
                className="w-full rounded-xl border border-slate-300 bg-slate-50/60 px-4 py-3 text-sm leading-relaxed text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-200"
              />
            </div>
          </div>

          {validationError && (
            <div
              role="alert"
              className="flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700"
            >
              <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{validationError}</span>
            </div>
          )}

          {/* Language & Provider Controls */}
          <div className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50/60 p-4 sm:grid-cols-3">
            <div>
              <label
                htmlFor="scope-provider-select"
                className="mb-1 block text-xs font-semibold text-slate-700"
              >
                Analysis Provider
              </label>
              <select
                id="scope-provider-select"
                value={selectedProvider}
                disabled={isComparing}
                onChange={(e) => onSelectProvider?.(e.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none"
              >
                {PROVIDER_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.name} ({opt.badge})
                    {opt.id === "gemini" && geminiUnavailable
                      ? " — Unavailable"
                      : ""}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="scope-input-lang"
                className="mb-1 block text-xs font-semibold text-slate-700"
              >
                Request Language
              </label>
              <select
                id="scope-input-lang"
                value={inputLanguage}
                disabled={isComparing}
                onChange={(e) => onSelectInputLanguage?.(e.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none"
              >
                {INPUT_LANGUAGE_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="scope-output-lang"
                className="mb-1 block text-xs font-semibold text-slate-700"
              >
                Report Output Language
              </label>
              <select
                id="scope-output-lang"
                value={outputLanguage}
                disabled={isComparing}
                onChange={(e) => onSelectOutputLanguage?.(e.target.value)}
                className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none"
              >
                {OUTPUT_LANGUAGE_OPTIONS.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3">
            <button
              type="button"
              onClick={handleClear}
              disabled={isComparing || (!originalRequest && !updatedRequest && !scopeResult)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
            >
              <Eraser className="h-4 w-4 text-slate-500" aria-hidden="true" />
              <span>Clear Comparison</span>
            </button>

            <button
              type="submit"
              disabled={isComparing}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-60"
            >
              {isComparing ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  <span>Comparing Scope...</span>
                </>
              ) : (
                <>
                  <GitCompareArrows className="h-4 w-4" aria-hidden="true" />
                  <span>Detect Scope Changes</span>
                </>
              )}
            </button>
          </div>
        </form>
      </section>

      {apiError && (
        <div
          role="alert"
          className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-800"
        >
          <div className="flex items-start gap-3">
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" aria-hidden="true" />
            <div>
              <p className="font-semibold">Scope Comparison Failed</p>
              <p className="mt-0.5 text-rose-700">{apiError}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={handleCompare}
            disabled={isComparing}
            className="rounded-lg border border-rose-300 bg-white px-3.5 py-1.5 text-xs font-semibold text-rose-700 transition hover:bg-rose-100"
          >
            Retry Comparison
          </button>
        </div>
      )}

      {scopeResult && (
        <div className="space-y-6">
          {/* Summary Bar */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Scope Comparison Summary
                </h2>
                <p className="text-xs text-slate-500">{scopeResult.message}</p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`rounded-full border px-3 py-1 text-xs font-semibold ${
                    IMPACT_STYLES[scopeResult.summary.overall_impact] ||
                    IMPACT_STYLES.Low
                  }`}
                >
                  Overall Impact: {scopeResult.summary.overall_impact}
                </span>

                <button
                  type="button"
                  onClick={() =>
                    onCopy?.("scope-report", formatScopeComparisonReport(scopeResult))
                  }
                  className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100"
                >
                  {copiedKey === "scope-report" ? (
                    <>
                      <Check className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copied Report!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copy Scope Report</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            <div className="mt-4 grid gap-3 sm:grid-cols-4">
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/60 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
                  Added
                </p>
                <p className="mt-1 text-2xl font-bold text-emerald-900">
                  {scopeResult.summary.added_count}
                </p>
              </div>
              <div className="rounded-xl border border-indigo-200 bg-indigo-50/60 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-indigo-700">
                  Modified
                </p>
                <p className="mt-1 text-2xl font-bold text-indigo-900">
                  {scopeResult.summary.modified_count}
                </p>
              </div>
              <div className="rounded-xl border border-rose-200 bg-rose-50/60 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-rose-700">
                  Removed
                </p>
                <p className="mt-1 text-2xl font-bold text-rose-900">
                  {scopeResult.summary.removed_count}
                </p>
              </div>
              <div className="rounded-xl border border-amber-200 bg-amber-50/60 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-amber-700">
                  Uncertain
                </p>
                <p className="mt-1 text-2xl font-bold text-amber-900">
                  {scopeResult.summary.uncertain_count}
                </p>
              </div>
            </div>
          </div>

          {scopeResult.no_changes_detected ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 text-center text-sm text-slate-600 shadow-xs">
              Original and updated client requests appear identical — no scope
              changes detected.
            </div>
          ) : (
            <div className="space-y-6">
              {/* Added Requirements */}
              {scopeResult.added_requirements.length > 0 && (
                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                  <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                    <PlusCircle className="h-5 w-5 text-emerald-600" aria-hidden="true" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Added Requirements ({scopeResult.added_requirements.length})
                    </h3>
                  </div>
                  <div className="mt-4 space-y-3">
                    {scopeResult.added_requirements.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-xl border border-emerald-200/80 bg-emerald-50/30 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-semibold text-slate-900">
                            {item.title}
                          </span>
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                              PRIORITY_STYLES[item.priority]
                            }`}
                          >
                            {item.priority} Priority
                          </span>
                        </div>
                        <p className="mt-1.5 text-sm text-slate-700">
                          {item.reason}
                        </p>
                        <p className="mt-2 rounded-lg border border-emerald-200 bg-white px-3 py-1.5 text-xs text-slate-600">
                          <span className="font-semibold text-emerald-700">
                            Updated Evidence:
                          </span>{" "}
                          &ldquo;{item.evidence_quote}&rdquo;
                        </p>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Modified Requirements */}
              {scopeResult.modified_requirements.length > 0 && (
                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                  <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                    <PencilLine className="h-5 w-5 text-indigo-600" aria-hidden="true" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Modified Requirements ({scopeResult.modified_requirements.length})
                    </h3>
                  </div>
                  <div className="mt-4 space-y-3">
                    {scopeResult.modified_requirements.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-xl border border-indigo-200/80 bg-indigo-50/30 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-semibold text-slate-900">
                            {item.title}
                          </span>
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                              PRIORITY_STYLES[item.priority]
                            }`}
                          >
                            {item.priority} Priority
                          </span>
                        </div>
                        <p className="mt-1.5 text-sm text-slate-700">
                          {item.reason}
                        </p>
                        <div className="mt-3 grid gap-2 sm:grid-cols-2">
                          <div className="rounded-lg border border-slate-200 bg-white p-2.5 text-xs">
                            <p className="font-semibold text-slate-500">Original</p>
                            <p className="mt-1 text-slate-800">{item.original_text}</p>
                            <p className="mt-1 text-slate-500">
                              Quote: &ldquo;{item.original_evidence_quote}&rdquo;
                            </p>
                          </div>
                          <div className="rounded-lg border border-indigo-200 bg-white p-2.5 text-xs">
                            <p className="font-semibold text-indigo-600">Updated</p>
                            <p className="mt-1 text-slate-800">{item.updated_text}</p>
                            <p className="mt-1 text-slate-500">
                              Quote: &ldquo;{item.updated_evidence_quote}&rdquo;
                            </p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Removed Requirements */}
              {scopeResult.removed_requirements.length > 0 && (
                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                  <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                    <MinusCircle className="h-5 w-5 text-rose-600" aria-hidden="true" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Removed Requirements ({scopeResult.removed_requirements.length})
                    </h3>
                  </div>
                  <div className="mt-4 space-y-3">
                    {scopeResult.removed_requirements.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-xl border border-rose-200/80 bg-rose-50/30 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-semibold text-slate-900">
                            {item.title}
                          </span>
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                              PRIORITY_STYLES[item.priority]
                            }`}
                          >
                            {item.priority} Priority
                          </span>
                        </div>
                        <p className="mt-1.5 text-sm text-slate-700">
                          {item.reason}
                        </p>
                        <p className="mt-2 rounded-lg border border-rose-200 bg-white px-3 py-1.5 text-xs text-slate-600">
                          <span className="font-semibold text-rose-700">
                            Original Evidence:
                          </span>{" "}
                          &ldquo;{item.evidence_quote}&rdquo;
                        </p>
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Uncertain Changes */}
              {scopeResult.uncertain_changes.length > 0 && (
                <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                  <div className="flex items-center gap-2 border-b border-slate-100 pb-3">
                    <HelpCircle className="h-5 w-5 text-amber-600" aria-hidden="true" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Uncertain / Needs Verification ({scopeResult.uncertain_changes.length})
                    </h3>
                  </div>
                  <div className="mt-4 space-y-3">
                    {scopeResult.uncertain_changes.map((item) => (
                      <div
                        key={item.id}
                        className="rounded-xl border border-amber-200/80 bg-amber-50/30 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-semibold text-slate-900">
                            {item.description}
                          </span>
                          <span
                            className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                              PRIORITY_STYLES[item.priority]
                            }`}
                          >
                            {item.priority} Priority
                          </span>
                        </div>
                        <p className="mt-1.5 text-sm text-slate-700">
                          {item.reason}
                        </p>
                        {(item.original_evidence_quote ||
                          item.updated_evidence_quote) && (
                          <div className="mt-2 space-y-1 text-xs text-slate-600">
                            {item.original_evidence_quote && (
                              <p>
                                Original quote: &ldquo;
                                {item.original_evidence_quote}&rdquo;
                              </p>
                            )}
                            {item.updated_evidence_quote && (
                              <p>
                                Updated quote: &ldquo;
                                {item.updated_evidence_quote}&rdquo;
                              </p>
                            )}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </div>
          )}
        </div>
      )}

      {/* Session Comparison History */}
      {scopeHistory.length > 0 && (
        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2">
              <History className="h-4 w-4 text-indigo-600" aria-hidden="true" />
              <h3 className="text-sm font-semibold text-slate-900">
                Session Comparison History ({scopeHistory.length})
              </h3>
            </div>
            <button
              type="button"
              onClick={onClearHistory}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50"
            >
              <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Clear History</span>
            </button>
          </div>

          <ul className="mt-3 divide-y divide-slate-100">
            {scopeHistory.map((entry) => (
              <li
                key={entry.id}
                className="flex flex-wrap items-center justify-between gap-3 py-2.5 text-xs"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium text-slate-800">
                    {entry.result.updated_request}
                  </p>
                  <p className="text-slate-500">
                    {entry.createdAt} &middot; +{entry.result.summary.added_count} / ~
                    {entry.result.summary.modified_count} / -
                    {entry.result.summary.removed_count} &middot; Impact:{" "}
                    {entry.result.summary.overall_impact}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setOriginalRequest(entry.result.original_request);
                    setUpdatedRequest(entry.result.updated_request);
                    setScopeResult(entry.result);
                    setValidationError("");
                    setApiError("");
                  }}
                  className="shrink-0 rounded-lg border border-slate-300 bg-white px-2.5 py-1 font-semibold text-slate-700 hover:bg-slate-50"
                >
                  View
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
