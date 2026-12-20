import { FileText, GitCompareArrows, RotateCcw, Wifi, WifiOff } from "lucide-react";

export default function Header({
  activeTab = "analysis",
  onSelectTab,
  scopeHistoryCount = 0,
  hasResults,
  backendStatus,
  lastSavedAt,
  onNewAnalysis,
}) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
        <div className="flex items-center gap-3">
          <img
            src="/briefready-logo.webp.png"
            alt="BriefReady logo"
            className="h-10 w-10 shrink-0 object-contain sm:h-11 sm:w-11 md:h-12 md:w-12"
          />
          <div>
            <span className="text-lg font-semibold tracking-tight text-slate-900">
              BriefReady
            </span>
            <p className="text-xs text-slate-500">
              Turn unclear requests into clear project briefs.
            </p>
          </div>
        </div>

        <nav
          aria-label="Workspace navigation"
          className="flex flex-wrap items-center gap-2 sm:gap-3"
        >
          {/* Mode Switcher: Requirement Analysis vs Scope Change Detection */}
          <div
            role="tablist"
            aria-label="Workspace tools"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-100 p-1"
          >
            <button
              type="button"
              role="tab"
              aria-selected={activeTab === "analysis"}
              onClick={() => onSelectTab?.("analysis")}
              className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs font-semibold transition ${
                activeTab === "analysis"
                  ? "bg-white text-indigo-700 shadow-xs"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <FileText className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Brief Analysis</span>
            </button>

            <button
              type="button"
              role="tab"
              aria-selected={activeTab === "scope"}
              onClick={() => onSelectTab?.("scope")}
              className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs font-semibold transition ${
                activeTab === "scope"
                  ? "bg-white text-indigo-700 shadow-xs"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <GitCompareArrows className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Scope Detection</span>
              {scopeHistoryCount > 0 && (
                <span className="rounded-full bg-indigo-100 px-1.5 py-0.5 text-[10px] font-bold text-indigo-700">
                  {scopeHistoryCount}
                </span>
              )}
            </button>
          </div>

          {activeTab === "analysis" && hasResults && (
            <div className="hidden items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 p-1 lg:flex">
              <a
                href="#summary-section"
                className="rounded-md px-2.5 py-1 text-xs font-medium text-slate-600 transition hover:bg-white hover:text-slate-900"
              >
                Summary
              </a>
              <a
                href="#brief-section"
                className="rounded-md px-2.5 py-1 text-xs font-medium text-slate-600 transition hover:bg-white hover:text-slate-900"
              >
                Project Brief
              </a>
              <a
                href="#checklist-section"
                className="rounded-md px-2.5 py-1 text-xs font-medium text-slate-600 transition hover:bg-white hover:text-slate-900"
              >
                Checklist
              </a>
              <a
                href="#questions-section"
                className="rounded-md px-2.5 py-1 text-xs font-medium text-slate-600 transition hover:bg-white hover:text-slate-900"
              >
                Questions
              </a>
            </div>
          )}

          <div
            className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${
              backendStatus === "online"
                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                : backendStatus === "offline"
                ? "border-rose-200 bg-rose-50 text-rose-700"
                : "border-slate-200 bg-slate-50 text-slate-600"
            }`}
            title="Backend API connection status"
          >
            {backendStatus === "online" ? (
              <Wifi className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <WifiOff className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            <span>
              {backendStatus === "online"
                ? "API Connected"
                : backendStatus === "offline"
                ? "API Offline"
                : "Checking API..."}
            </span>
          </div>

          {lastSavedAt && (
            <span className="hidden text-xs text-slate-400 xl:inline">
              Draft saved {lastSavedAt}
            </span>
          )}

          <button
            type="button"
            onClick={onNewAnalysis}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-1"
          >
            <RotateCcw className="h-4 w-4 text-slate-500" aria-hidden="true" />
            <span>New Analysis</span>
          </button>
        </nav>
      </div>
    </header>
  );
}
