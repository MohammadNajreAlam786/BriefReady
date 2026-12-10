import { AlertCircle, ArrowRight, Eraser, Loader2 } from "lucide-react";
import { MAX_REQUEST_LENGTH } from "../services/api";

export default function RequestInput({
  requestText,
  onChange,
  onClear,
  onAnalyze,
  isLoading,
  validationError,
  textareaRef,
}) {
  const charCount = requestText.length;
  const isOverLimit = charCount > MAX_REQUEST_LENGTH;
  const isNearLimit = charCount > MAX_REQUEST_LENGTH * 0.85;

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

      <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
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

          <button
            type="submit"
            disabled={isLoading || isOverLimit}
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isLoading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                <span>Analyzing Request...</span>
              </>
            ) : (
              <>
                <span>Analyze Request</span>
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}
