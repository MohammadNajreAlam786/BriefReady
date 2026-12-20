import { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  Check,
  CheckSquare,
  Copy,
  FileText,
  Globe,
  Info,
  MessageSquare,
  RotateCcw,
} from "lucide-react";
import Header from "../components/Header";
import RequestInput from "../components/RequestInput";
import ExampleRequests from "../components/ExampleRequests";
import SummaryCards from "../components/SummaryCards";
import ConfirmedRequirements from "../components/ConfirmedRequirements";
import UnclearRequirements from "../components/UnclearRequirements";
import MissingInformation from "../components/MissingInformation";
import ProjectBrief from "../components/ProjectBrief";
import DeliverablesChecklist from "../components/DeliverablesChecklist";
import ClientQuestions from "../components/ClientQuestions";
import ScopeComparison from "../components/ScopeComparison";
import {
  MAX_REQUEST_LENGTH,
  analyzeProjectRequest,
  checkBackendHealth,
} from "../services/api";
import { useLocalStorageDraft } from "../hooks/useLocalStorageDraft";
import { useSessionProvider } from "../hooks/useSessionProvider";
import {
  copyToClipboard,
  formatChecklistText,
  formatCompleteBriefText,
  formatQuestionsText,
} from "../utils/formatters";

export default function Workspace() {
  const {
    requestText,
    setRequestText,
    analysis,
    setAnalysis,
    inputLanguage,
    setInputLanguage,
    outputLanguage,
    setOutputLanguage,
    projectType,
    setProjectType,
    scopeHistory,
    addScopeHistoryEntry,
    clearScopeHistory,
    storageWarning,
    setStorageWarning,
    lastSavedAt,
    clearDraft,
  } = useLocalStorageDraft();
  const { selectedProvider, setSelectedProvider } = useSessionProvider();

  const [activeTab, setActiveTab] = useState("analysis");
  const [backendStatus, setBackendStatus] = useState("checking");
  const [geminiStatus, setGeminiStatus] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isSwitchingTemplate, setIsSwitchingTemplate] = useState(false);
  const [validationError, setValidationError] = useState("");
  const [apiError, setApiError] = useState("");
  const [clipboardError, setClipboardError] = useState("");
  const [copiedKey, setCopiedKey] = useState("");
  const textareaRef = useRef(null);
  const copyTimerRef = useRef(null);

  useEffect(() => {
    let active = true;
    checkBackendHealth()
      .then((health) => {
        if (!active) return;
        setBackendStatus("online");
        if (health?.providers?.gemini) {
          setGeminiStatus(health.providers.gemini);
        }
      })
      .catch(() => {
        if (active) setBackendStatus("offline");
      });

    return () => {
      active = false;
      if (copyTimerRef.current) clearTimeout(copyTimerRef.current);
    };
  }, []);

  const markCopied = (key) => {
    setCopiedKey(key);
    if (copyTimerRef.current) clearTimeout(copyTimerRef.current);
    copyTimerRef.current = setTimeout(() => setCopiedKey(""), 2200);
  };

  const handleCopy = async (key, text) => {
    setClipboardError("");
    const result = await copyToClipboard(text);
    if (result.ok) {
      markCopied(key);
    } else {
      setClipboardError(result.error);
    }
  };

  const handleTextChange = (value) => {
    setRequestText(value);
    if (validationError) setValidationError("");
    if (apiError) setApiError("");
  };

  const handleSelectExample = (text) => {
    setRequestText(text);
    setValidationError("");
    setApiError("");
    textareaRef.current?.focus();
  };

  const handleClearInput = () => {
    setRequestText("");
    setValidationError("");
    setApiError("");
    textareaRef.current?.focus();
  };

  const handleNewAnalysis = () => {
    clearDraft();
    setActiveTab("analysis");
    setValidationError("");
    setApiError("");
    setClipboardError("");
    setCopiedKey("");
    window.scrollTo({ top: 0, behavior: "smooth" });
    setTimeout(() => textareaRef.current?.focus(), 150);
  };

  const handleAnalyze = async () => {
    const trimmed = requestText.trim();
    setApiError("");
    setClipboardError("");

    if (!trimmed) {
      setValidationError(
        "Please enter a client project request before clicking Analyze Request."
      );
      textareaRef.current?.focus();
      return;
    }

    if (trimmed.length < 5) {
      setValidationError(
        "Please provide at least 5 characters so the request can be analyzed."
      );
      textareaRef.current?.focus();
      return;
    }

    if (requestText.length > MAX_REQUEST_LENGTH) {
      setValidationError(
        `Request exceeds the ${MAX_REQUEST_LENGTH.toLocaleString()} character limit.`
      );
      textareaRef.current?.focus();
      return;
    }

    setValidationError("");
    setIsLoading(true);

    try {
      const result = await analyzeProjectRequest(trimmed, selectedProvider, {
        inputLanguage,
        outputLanguage,
        projectType,
      });
      setAnalysis(result);
      setBackendStatus("online");
    } catch (error) {
      setApiError(
        error?.message || "An unexpected error occurred while analyzing the request."
      );
      if (error?.isNetworkError) {
        setBackendStatus("offline");
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleSwitchTemplate = async (nextCategory) => {
    setProjectType(nextCategory);
    const sourceText = (analysis?.original_request || requestText || "").trim();
    if (sourceText.length < 5) return;

    setApiError("");
    setIsSwitchingTemplate(true);
    try {
      const result = await analyzeProjectRequest(sourceText, selectedProvider, {
        inputLanguage,
        outputLanguage,
        projectType: nextCategory,
      });
      setAnalysis(result);
      setBackendStatus("online");
    } catch (error) {
      setApiError(
        error?.message || "Failed to regenerate project brief with selected template."
      );
      if (error?.isNetworkError) {
        setBackendStatus("offline");
      }
    } finally {
      setIsSwitchingTemplate(false);
    }
  };

  // Editable state handlers — all copy actions read directly from `analysis`
  const handleUpdateBriefField = (fieldKey, nextValue) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        project_brief: {
          ...prev.project_brief,
          [fieldKey]: nextValue,
        },
      };
    });
  };

  const handleUpdateTemplateField = (fieldKey, nextValue) => {
    setAnalysis((prev) => {
      if (!prev || !prev.template_analysis) return prev;
      return {
        ...prev,
        template_analysis: {
          ...prev.template_analysis,
          fields: prev.template_analysis.fields.map((field) =>
            field.key === fieldKey ? { ...field, value: nextValue } : field
          ),
        },
      };
    });
  };

  const handleToggleChecklistItem = (id) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        deliverables_checklist: prev.deliverables_checklist.map((item) =>
          item.id === id ? { ...item, completed: !item.completed } : item
        ),
      };
    });
  };

  const handleAddChecklistItem = (text) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      const newItem = {
        id: `chk-${Date.now()}`,
        text,
        completed: false,
      };
      return {
        ...prev,
        deliverables_checklist: [...prev.deliverables_checklist, newItem],
      };
    });
  };

  const handleEditChecklistItem = (id, text) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        deliverables_checklist: prev.deliverables_checklist.map((item) =>
          item.id === id ? { ...item, text } : item
        ),
      };
    });
  };

  const handleDeleteChecklistItem = (id) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        deliverables_checklist: prev.deliverables_checklist.filter(
          (item) => item.id !== id
        ),
      };
    });
  };

  const handleUpdateQuestion = (id, questionText) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        client_questions: prev.client_questions.map((item) =>
          item.id === id ? { ...item, question: questionText } : item
        ),
      };
    });
  };

  const handleUpdateQuestionPriority = (id, priority) => {
    setAnalysis((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        client_questions: prev.client_questions.map((item) =>
          item.id === id ? { ...item, priority } : item
        ),
      };
    });
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Header
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        scopeHistoryCount={scopeHistory.length}
        hasResults={Boolean(analysis)}
        backendStatus={backendStatus}
        lastSavedAt={lastSavedAt}
        onNewAnalysis={handleNewAnalysis}
      />

      <main className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
        {storageWarning && (
          <div
            role="status"
            className="flex items-center justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800"
          >
            <span>{storageWarning}</span>
            <button
              type="button"
              onClick={() => setStorageWarning(null)}
              className="text-xs font-semibold underline"
            >
              Dismiss
            </button>
          </div>
        )}

        {clipboardError && (
          <div
            role="alert"
            className="flex items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
          >
            <div className="flex items-center gap-2">
              <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{clipboardError}</span>
            </div>
            <button
              type="button"
              onClick={() => setClipboardError("")}
              className="text-xs font-semibold underline"
            >
              Dismiss
            </button>
          </div>
        )}

        {activeTab === "scope" ? (
          <ScopeComparison
            currentAnalysis={analysis}
            selectedProvider={selectedProvider}
            onSelectProvider={setSelectedProvider}
            geminiStatus={geminiStatus}
            inputLanguage={inputLanguage}
            onSelectInputLanguage={setInputLanguage}
            outputLanguage={outputLanguage}
            onSelectOutputLanguage={setOutputLanguage}
            scopeHistory={scopeHistory}
            onAddHistory={addScopeHistoryEntry}
            onClearHistory={clearScopeHistory}
            onCopy={handleCopy}
            copiedKey={copiedKey}
            onBackendOnline={() => setBackendStatus("online")}
            onBackendOffline={() => setBackendStatus("offline")}
          />
        ) : (
          <>
            <RequestInput
              requestText={requestText}
              onChange={handleTextChange}
              onClear={handleClearInput}
              onAnalyze={handleAnalyze}
              isLoading={isLoading}
              validationError={validationError}
              textareaRef={textareaRef}
              selectedProvider={selectedProvider}
              onSelectProvider={(nextProvider) => {
                setSelectedProvider(nextProvider);
                if (apiError) setApiError("");
              }}
              geminiStatus={geminiStatus}
              inputLanguage={inputLanguage}
              onSelectInputLanguage={setInputLanguage}
              outputLanguage={outputLanguage}
              onSelectOutputLanguage={setOutputLanguage}
              projectType={projectType}
              onSelectProjectType={setProjectType}
            />

            <ExampleRequests
              currentText={requestText}
              onSelectExample={handleSelectExample}
            />

            {apiError && (
              <div
                role="alert"
                className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-800"
              >
                <div className="flex items-start gap-3">
                  <AlertCircle
                    className="mt-0.5 h-5 w-5 shrink-0 text-rose-600"
                    aria-hidden="true"
                  />
                  <div>
                    <p className="font-semibold">Analysis Request Failed</p>
                    <p className="mt-0.5 text-rose-700">{apiError}</p>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={handleAnalyze}
                  disabled={isLoading}
                  className="rounded-lg border border-rose-300 bg-white px-3.5 py-1.5 text-xs font-semibold text-rose-700 transition hover:bg-rose-100"
                >
                  Retry Request
                </button>
              </div>
            )}

            {analysis && (
              <div className="space-y-6 pt-2">
                {/* Provider, Language & Grounding Disclosure Banner */}
                <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-indigo-200 bg-indigo-50/70 px-4 py-3.5 text-sm text-indigo-900">
                  <div className="flex items-start gap-2.5">
                    <Info
                      className="mt-0.5 h-4 w-4 shrink-0 text-indigo-600"
                      aria-hidden="true"
                    />
                    <div>
                      <span className="font-semibold">
                        {analysis.is_mock
                          ? "Mock / Demo Analysis (Not Live AI): "
                          : "Google Gemini · Live AI Analysis: "}
                      </span>
                      <span className="text-indigo-800">
                        {analysis.disclaimer ||
                          "Results come from the selected analysis provider."}
                      </span>
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {analysis.language_metadata && (
                      <span className="inline-flex items-center gap-1 rounded-full border border-indigo-200 bg-white px-2.5 py-0.5 text-xs font-medium text-indigo-700">
                        <Globe className="h-3 w-3" aria-hidden="true" />
                        <span>
                          {analysis.language_metadata.detected_language_name}
                          {analysis.language_metadata.is_mixed_language
                            ? " (Mixed)"
                            : ""}{" "}
                          &rarr; {analysis.language_metadata.output_language_name}
                        </span>
                      </span>
                    )}
                    <span
                      className={`shrink-0 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${
                        analysis.is_mock
                          ? "border-slate-300 bg-white text-slate-700"
                          : "border-indigo-300 bg-white text-indigo-700"
                      }`}
                    >
                      {analysis.is_mock ? "Mock / Demo" : "Google Gemini · Live AI"}
                    </span>
                  </div>
                </div>

            {/* Export & Copy Action Bar */}
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
              <div>
                <p className="text-sm font-semibold text-slate-900">
                  Export &amp; Workspace Actions
                </p>
                <p className="text-xs text-slate-500">
                  All copy actions export your latest edited brief, checklist,
                  and questions.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() =>
                    handleCopy("brief", formatCompleteBriefText(analysis))
                  }
                  className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  {copiedKey === "brief" ? (
                    <>
                      <Check className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copied Brief!</span>
                    </>
                  ) : (
                    <>
                      <FileText className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copy Complete Brief</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={() =>
                    handleCopy(
                      "checklist",
                      formatChecklistText(analysis.deliverables_checklist)
                    )
                  }
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  {copiedKey === "checklist" ? (
                    <>
                      <Check
                        className="h-3.5 w-3.5 text-emerald-600"
                        aria-hidden="true"
                      />
                      <span>Copied Checklist!</span>
                    </>
                  ) : (
                    <>
                      <CheckSquare className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copy Checklist</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={() =>
                    handleCopy(
                      "all-questions",
                      formatQuestionsText(analysis.client_questions)
                    )
                  }
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  {copiedKey === "all-questions" ? (
                    <>
                      <Check
                        className="h-3.5 w-3.5 text-emerald-600"
                        aria-hidden="true"
                      />
                      <span>Copied Questions!</span>
                    </>
                  ) : (
                    <>
                      <MessageSquare
                        className="h-3.5 w-3.5"
                        aria-hidden="true"
                      />
                      <span>Copy Client Questions</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={handleNewAnalysis}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>Start New Analysis</span>
                </button>
              </div>
            </div>

            <SummaryCards
              confirmedCount={analysis.confirmed_requirements.length}
              unclearCount={analysis.unclear_requirements.length}
              missingCount={analysis.missing_information.length}
            />

            <div className="grid gap-6 lg:grid-cols-2">
              <ConfirmedRequirements items={analysis.confirmed_requirements} />
              <UnclearRequirements items={analysis.unclear_requirements} />
            </div>

            <MissingInformation items={analysis.missing_information} />

            <ProjectBrief
              brief={analysis.project_brief}
              templateAnalysis={analysis.template_analysis}
              isSwitchingTemplate={isSwitchingTemplate}
              onSwitchTemplate={handleSwitchTemplate}
              onUpdateField={handleUpdateBriefField}
              onUpdateTemplateField={handleUpdateTemplateField}
              onCopyBrief={() =>
                handleCopy("brief", formatCompleteBriefText(analysis))
              }
              copiedKey={copiedKey}
            />

            <div className="grid gap-6 lg:grid-cols-2">
              <DeliverablesChecklist
                items={analysis.deliverables_checklist}
                onToggleItem={handleToggleChecklistItem}
                onAddItem={handleAddChecklistItem}
                onEditItem={handleEditChecklistItem}
                onDeleteItem={handleDeleteChecklistItem}
                onCopyChecklist={() =>
                  handleCopy(
                    "checklist",
                    formatChecklistText(analysis.deliverables_checklist)
                  )
                }
                copiedKey={copiedKey}
              />

              <ClientQuestions
                questions={analysis.client_questions}
                onUpdateQuestion={handleUpdateQuestion}
                onUpdatePriority={handleUpdateQuestionPriority}
                onCopyQuestion={(item) =>
                  handleCopy(
                    item.id,
                    `[${item.priority} Priority] ${item.question}`
                  )
                }
                onCopyAllQuestions={() =>
                  handleCopy(
                    "all-questions",
                    formatQuestionsText(analysis.client_questions)
                  )
                }
                copiedKey={copiedKey}
              />
            </div>
          </div>
        )}
          </>
        )}
      </main>

      <footer className="mt-12 border-t border-slate-200 bg-white py-6">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 text-xs text-slate-500 sm:px-6">
          <span>
            BriefReady — Built by Team PromptForge
          </span>
          <span>Drafts saved automatically in browser LocalStorage</span>
        </div>
      </footer>
    </div>
  );
}
