import { useEffect, useState } from "react";
import { isValidAnalysisResponse, isValidScopeCompareResponse } from "../services/api";

const STORAGE_KEY = "briefready_stage1_draft_v1";
const PREFS_STORAGE_KEY = "briefready_round3_prefs_v1";
const SCOPE_HISTORY_KEY = "briefready_scope_history_v1";

const VALID_INPUT_LANGUAGES = new Set(["auto", "en", "hi", "te", "es", "fr"]);
const VALID_OUTPUT_LANGUAGES = new Set(["en", "original"]);
const VALID_PROJECT_TYPES = new Set(["auto", "website", "mobile", "ecommerce", "ai_ml"]);

function loadInitialDraft() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return { requestText: "", analysis: null, storageWarning: null };
    }

    const parsed = JSON.parse(raw);
    const requestText =
      typeof parsed?.requestText === "string" ? parsed.requestText : "";
    const analysis =
      parsed?.analysis && isValidAnalysisResponse(parsed.analysis)
        ? parsed.analysis
        : null;

    return {
      requestText,
      analysis,
      storageWarning:
        parsed?.analysis && !analysis
          ? "Saved draft data was incomplete and has been safely reset."
          : null,
    };
  } catch {
    return {
      requestText: "",
      analysis: null,
      storageWarning:
        "Previous saved draft could not be restored due to invalid storage data.",
    };
  }
}

function loadInitialPrefs() {
  try {
    const raw = window.localStorage.getItem(PREFS_STORAGE_KEY);
    if (!raw) {
      return { inputLanguage: "auto", outputLanguage: "en", projectType: "auto" };
    }
    const parsed = JSON.parse(raw);
    return {
      inputLanguage: VALID_INPUT_LANGUAGES.has(parsed?.inputLanguage)
        ? parsed.inputLanguage
        : "auto",
      outputLanguage: VALID_OUTPUT_LANGUAGES.has(parsed?.outputLanguage)
        ? parsed.outputLanguage
        : "en",
      projectType: VALID_PROJECT_TYPES.has(parsed?.projectType)
        ? parsed.projectType
        : "auto",
    };
  } catch {
    return { inputLanguage: "auto", outputLanguage: "en", projectType: "auto" };
  }
}

function loadInitialScopeHistory() {
  try {
    const raw = window.localStorage.getItem(SCOPE_HISTORY_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter(
        (entry) =>
          entry &&
          typeof entry.id === "string" &&
          typeof entry.createdAt === "string" &&
          isValidScopeCompareResponse(entry.result)
      )
      .slice(0, 15);
  } catch {
    return [];
  }
}

export function useLocalStorageDraft() {
  const [initial] = useState(() => loadInitialDraft());
  const [initialPrefs] = useState(() => loadInitialPrefs());
  const [requestText, setRequestText] = useState(initial.requestText);
  const [analysis, setAnalysis] = useState(initial.analysis);
  const [inputLanguage, setInputLanguage] = useState(initialPrefs.inputLanguage);
  const [outputLanguage, setOutputLanguage] = useState(initialPrefs.outputLanguage);
  const [projectType, setProjectType] = useState(initialPrefs.projectType);
  const [scopeHistory, setScopeHistory] = useState(() => loadInitialScopeHistory());
  const [storageWarning, setStorageWarning] = useState(initial.storageWarning);
  const [lastSavedAt, setLastSavedAt] = useState(null);

  useEffect(() => {
    try {
      const payload = JSON.stringify({
        requestText,
        analysis,
        updatedAt: new Date().toISOString(),
      });
      window.localStorage.setItem(STORAGE_KEY, payload);
      setLastSavedAt(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
    } catch {
      setStorageWarning("Unable to save draft to LocalStorage (storage may be full or disabled).");
    }
  }, [requestText, analysis]);

  useEffect(() => {
    try {
      window.localStorage.setItem(
        PREFS_STORAGE_KEY,
        JSON.stringify({ inputLanguage, outputLanguage, projectType })
      );
    } catch {
      // Ignore preference storage errors
    }
  }, [inputLanguage, outputLanguage, projectType]);

  useEffect(() => {
    try {
      window.localStorage.setItem(
        SCOPE_HISTORY_KEY,
        JSON.stringify(scopeHistory.slice(0, 15))
      );
    } catch {
      // Ignore history storage errors
    }
  }, [scopeHistory]);

  const addScopeHistoryEntry = (result) => {
    const entry = {
      id: `scope-${Date.now()}`,
      createdAt: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      result,
    };
    setScopeHistory((prev) => [entry, ...prev].slice(0, 15));
  };

  const clearScopeHistory = () => {
    setScopeHistory([]);
    try {
      window.localStorage.removeItem(SCOPE_HISTORY_KEY);
    } catch {
      // Ignore storage removal errors
    }
  };

  const clearDraft = () => {
    setRequestText("");
    setAnalysis(null);
    setStorageWarning(null);
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore storage removal errors
    }
  };

  return {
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
  };
}
