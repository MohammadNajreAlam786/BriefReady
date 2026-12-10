import { useEffect, useState } from "react";
import { isValidAnalysisResponse } from "../services/api";

const STORAGE_KEY = "briefready_stage1_draft_v1";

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

export function useLocalStorageDraft() {
  const [initial] = useState(() => loadInitialDraft());
  const [requestText, setRequestText] = useState(initial.requestText);
  const [analysis, setAnalysis] = useState(initial.analysis);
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
    storageWarning,
    setStorageWarning,
    lastSavedAt,
    clearDraft,
  };
}
