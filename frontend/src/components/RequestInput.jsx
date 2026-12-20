import {
  AlertCircle,
  ArrowRight,
  Bot,
  Eraser,
  FlaskConical,
  Globe,
  LayoutTemplate,
  Loader2,
  Sparkles,
} from "lucide-react";
import { MAX_REQUEST_LENGTH } from "../services/api";
import {
  INPUT_LANGUAGE_OPTIONS,
  OUTPUT_LANGUAGE_OPTIONS,
  PROJECT_TEMPLATE_OPTIONS,
} from "../utils/formatters";
import { PROVIDER_OPTIONS } from "../utils/providerSelection";

export default function RequestInput({
  requestText,
  onChange,
  onClear,
  onAnalyze,
  isLoading,
  validationError,
  textareaRef,
  selectedProvider,
  onSelectProvider,
  geminiStatus,
  inputLanguage = "auto",
  onSelectInputLanguage,
  outputLanguage = "en",
  onSelectOutputLanguage,
  projectType = "auto",
  onSelectProjectType,
}) {
  const charCount = requestText.length;
  const isOverLimit = charCount > MAX_REQUEST_LENGTH;
  const isNearLimit = charCount > MAX_REQUEST_LENGTH * 0.85;

  const activeProviderOption =
    PROVIDER_OPTIONS.find((option) => option.id === selectedProvider) ||
    PROVIDER_OPTIONS[0];

  const handleSubmit = (event) => {
    event.preventDefault();
    onAnalyze();
  };

  return (
    <section
      aria-labelledby="hero-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8"
    >
      <div className="max-w-3xl">
        <h1
          id="hero-heading"
          className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl"
        >
          Let&apos;s clarify your next project.
        </h1>
        <p className="mt-2 text-base leading-relaxed text-slate-600">
          Paste a client request. Identify what&apos;s confirmed, what&apos;s
          unclear and what needs an answer before work begins.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="mt-6 space-y-5" noValidate>
        <div>
          <div className="mb-2 flex items-center justify-between gap-2">
            <label
              htmlFor="client-request-input"
              className="text-sm font-medium text-slate-800"
            >
              Client project request
            </label>
            <span
              className={`text-xs font-medium ${
                isOverLimit
                  ? "text-rose-600"
                  : isNearLimit
                  ? "text-amber-600"
                  : "text-slate-500"
              }`}
              aria-live="polite"
            >
              {charCount.toLocaleString()} / {MAX_REQUEST_LENGTH.toLocaleString()} characters
            </span>
          </div>

          <textarea
            ref={textareaRef}
            id="client-request-input"
            rows={5}
            value={requestText}
            onChange={(e) => onChange(e.target.value)}
            placeholder="Example: Build a modern e-commerce website with payment integration..."
            aria-invalid={Boolean(validationError || isOverLimit)}
            aria-describedby={
              validationError ? "request-validation-error" : undefined
            }
            className={`w-full rounded-xl border bg-slate-50/60 px-4 py-3 text-sm leading-relaxed text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 ${
              validationError || isOverLimit
                ? "border-rose-300 focus:border-rose-500 focus:ring-rose-200"
                : "border-slate-300 focus:border-indigo-500 focus:ring-indigo-200"
            }`}
          />

          {validationError && (
            <div
              id="request-validation-error"
              role="alert"
              className="mt-2 flex items-center gap-2 text-sm text-rose-600"
            >
              <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{validationError}</span>
            </div>
          )}
        </div>

        {/* Language Settings & Project Template Selector */}
        <div className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50/50 p-4 sm:grid-cols-3">
          <div>
            <label
              htmlFor="input-language-select"
              className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-slate-700"
            >
              <Globe className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
              <span>Request Language</span>
            </label>
            <select
              id="input-language-select"
              value={inputLanguage}
              disabled={isLoading}
              onChange={(e) => onSelectInputLanguage?.(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:opacity-60"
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
              htmlFor="output-language-select"
              className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-slate-700"
            >
              <Globe className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
              <span>Brief Output Language</span>
            </label>
            <select
              id="output-language-select"
              value={outputLanguage}
              disabled={isLoading}
              onChange={(e) => onSelectOutputLanguage?.(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:opacity-60"
            >
              {OUTPUT_LANGUAGE_OPTIONS.map((opt) => (
                <option key={opt.id} value={opt.id}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="project-type-select"
              className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-slate-700"
            >
              <LayoutTemplate className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
              <span>Project Brief Template</span>
            </label>
            <select
              id="project-type-select"
              value={projectType}
              disabled={isLoading}
              onChange={(e) => onSelectProjectType?.(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs font-medium text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200 disabled:opacity-60"
            >
              {PROJECT_TEMPLATE_OPTIONS.map((opt) => (
                <option key={opt.id} value={opt.id}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Provider Selector */}
        <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <span
              id="provider-selector-label"
              className="text-xs font-semibold uppercase tracking-wider text-slate-600"
            >
              Analysis Provider
            </span>
            <span className="text-xs text-slate-500">
              Choose deterministic Demo output or Live AI via Google Gemini
            </span>
          </div>

          <div
            role="radiogroup"
            aria-labelledby="provider-selector-label"
            className="grid gap-3 sm:grid-cols-2"
          >
            {PROVIDER_OPTIONS.map((option) => {
              const isSelected = selectedProvider === option.id;
              const isGemini = option.id === "gemini";
              const geminiUnavailable =
                isGemini && geminiStatus && geminiStatus.available === false;

              return (
                <button
                  key={option.id}
                  type="button"
                  role="radio"
                  aria-checked={isSelected}
                  disabled={isLoading}
                  onClick={() => onSelectProvider(option.id)}
                  className={`flex flex-col items-start rounded-xl border p-3.5 text-left transition focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-60 ${
                    isSelected
                      ? "border-indigo-500 bg-white ring-1 ring-indigo-500 shadow-xs"
                      : "border-slate-200 bg-white/70 hover:border-slate-300 hover:bg-white"
                  }`}
                >
                  <div className="flex w-full items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-2 text-sm font-semibold text-slate-900">
                      {isGemini ? (
                        <Sparkles
                          className={`h-4 w-4 ${
                            isSelected ? "text-indigo-600" : "text-slate-500"
                          }`}
                          aria-hidden="true"
                        />
                      ) : (
                        <FlaskConical
                          className={`h-4 w-4 ${
                            isSelected ? "text-indigo-600" : "text-slate-500"
                          }`}
                          aria-hidden="true"
                        />
                      )}
                      {option.name}
                    </span>

                    <div className="flex items-center gap-1.5">
                      {geminiUnavailable && (
                        <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-700">
                          Unavailable
                        </span>
                      )}
                      <span
                        className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${
                          isGemini
                            ? "border-indigo-200 bg-indigo-50 text-indigo-700"
                            : "border-slate-200 bg-slate-100 text-slate-700"
                        }`}
                      >
                        {option.badge}
                      </span>
                    </div>
                  </div>

                  <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
                    {option.description}
                  </p>

                  {option.quotaNote && (
                    <p className="mt-1 text-[11px] font-medium text-slate-500">
                      {option.quotaNote}
                    </p>
                  )}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={onClear}
            disabled={!requestText || isLoading}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Eraser className="h-4 w-4 text-slate-500" aria-hidden="true" />
            <span>Clear Input</span>
          </button>

          <div className="flex flex-wrap items-center gap-3">
            <span
              data-testid="selected-provider-indicator"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-700"
            >
              <Bot className="h-3.5 w-3.5 text-indigo-600" aria-hidden="true" />
              <span>Selected: {activeProviderOption.shortLabel}</span>
            </span>

            <button
              type="submit"
              disabled={isLoading || isOverLimit}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  <span>
                    {selectedProvider === "gemini"
                      ? "Analyzing with Gemini..."
                      : "Analyzing Request..."}
                  </span>
                </>
              ) : (
                <>
                  <span>Analyze Request</span>
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </>
              )}
            </button>
          </div>
        </div>
      </form>
    </section>
  );
}
