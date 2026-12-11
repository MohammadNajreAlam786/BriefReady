import { useEffect, useState } from "react";
import {
  getInitialSessionProvider,
  normalizeProviderChoice,
  saveSessionProvider,
} from "../utils/providerSelection";

export function useSessionProvider() {
  const [selectedProvider, setSelectedProviderState] = useState(() =>
    getInitialSessionProvider(
      typeof window !== "undefined" ? window.sessionStorage : null
    )
  );

  useEffect(() => {
    if (typeof window !== "undefined") {
      saveSessionProvider(window.sessionStorage, selectedProvider);
    }
  }, [selectedProvider]);

  const setSelectedProvider = (nextProvider) => {
    setSelectedProviderState(normalizeProviderChoice(nextProvider));
  };

  return {
    selectedProvider,
    setSelectedProvider,
  };
}
