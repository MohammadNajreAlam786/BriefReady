export const DEFAULT_PROVIDER = "mock";
export const SESSION_PROVIDER_KEY = "briefready_session_provider_v1";

export const PROVIDER_OPTIONS = [
  {
    id: "mock",
    name: "Mock Analysis",
    badge: "Mock / Demo",
    shortLabel: "Mock (Demo)",
    description: "Instant deterministic sample analysis. No external AI API calls.",
    quotaNote: null,
  },
  {
    id: "gemini",
    name: "Google Gemini",
    badge: "Live AI",
    shortLabel: "Google Gemini (Live AI)",
    description: "Real AI requirement clarification powered by Google Gemini.",
    quotaNote: "Free-tier quotas and rate limits apply.",
  },
];

export function normalizeProviderChoice(value) {
  if (typeof value !== "string") return DEFAULT_PROVIDER;
  const cleaned = value.trim().toLowerCase();
  return cleaned === "gemini" ? "gemini" : DEFAULT_PROVIDER;
}

export function getInitialSessionProvider(storage) {
  try {
    const saved = storage?.getItem(SESSION_PROVIDER_KEY);
    return normalizeProviderChoice(saved);
  } catch {
    return DEFAULT_PROVIDER;
  }
}

export function saveSessionProvider(storage, provider) {
  const normalized = normalizeProviderChoice(provider);
  try {
    storage?.setItem(SESSION_PROVIDER_KEY, normalized);
  } catch {
    // Ignore sessionStorage errors in restricted browser contexts
  }
  return normalized;
}
