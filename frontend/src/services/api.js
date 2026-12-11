const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const API_TIMEOUT_MS = Number(import.meta.env.VITE_API_TIMEOUT_MS || 50000);

export const MAX_REQUEST_LENGTH = Number(
  import.meta.env.VITE_MAX_REQUEST_LENGTH || 5000
);

const REQUIRED_BRIEF_FIELDS = [
  "project_overview",
  "project_objectives",
  "scope_of_work",
  "deliverables",
  "features",
  "constraints",
  "timeline",
  "responsibilities",
  "acceptance_criteria",
];

/**
 * Validate that the API response matches the expected BriefReady contract.
 */
export function isValidAnalysisResponse(data) {
  if (!data || typeof data !== "object") return false;
  if (typeof data.original_request !== "string") return false;
  if (!Array.isArray(data.confirmed_requirements)) return false;
  if (!Array.isArray(data.unclear_requirements)) return false;
  if (!Array.isArray(data.missing_information)) return false;
  if (!Array.isArray(data.deliverables_checklist)) return false;
  if (!Array.isArray(data.client_questions)) return false;
  if (!data.project_brief || typeof data.project_brief !== "object") return false;

  for (const field of REQUIRED_BRIEF_FIELDS) {
    if (typeof data.project_brief[field] !== "string") {
      return false;
    }
  }

  return true;
}

async function fetchWithTimeout(url, options = {}, timeoutMs = API_TIMEOUT_MS) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    return response;
  } catch (error) {
    if (error.name === "AbortError") {
      const timeoutErr = new Error(
        "The request timed out while waiting for the backend server. Please try again."
      );
      timeoutErr.isNetworkError = true;
      throw timeoutErr;
    }
    const networkErr = new Error(
      `Unable to reach the BriefReady backend at ${API_BASE_URL}. Please ensure the backend server is running.`
    );
    networkErr.isNetworkError = true;
    throw networkErr;
  } finally {
    clearTimeout(timer);
  }
}

function extractErrorMessage(payload, fallback) {
  if (!payload || typeof payload !== "object") return fallback;

  if (typeof payload.detail === "string") {
    return payload.detail;
  }

  if (Array.isArray(payload.detail) && payload.detail.length > 0) {
    const first = payload.detail[0];
    if (first?.msg) {
      return first.msg.replace(/^Value error,\s*/i, "");
    }
  }

  return fallback;
}

export async function checkBackendHealth() {
  const response = await fetchWithTimeout(`${API_BASE_URL}/api/health`, {
    method: "GET",
  });

  if (!response.ok) {
    throw new Error(`Health check failed with status ${response.status}.`);
  }

  const data = await response.json();
  if (!data || data.status !== "ok") {
    throw new Error("Backend health check returned an invalid status.");
  }

  return data;
}

export async function analyzeProjectRequest(requestText, provider = "mock") {
  const response = await fetchWithTimeout(`${API_BASE_URL}/api/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      request_text: requestText,
      provider,
    }),
  });

  let payload = null;
  try {
    payload = await response.json();
  } catch {
    if (!response.ok) {
      throw new Error(`Backend error (${response.status}): Could not parse error details.`);
    }
    throw new Error("Received an invalid JSON response from the backend.");
  }

  if (!response.ok) {
    const apiErr = new Error(
      extractErrorMessage(
        payload,
        `Analysis failed with HTTP status ${response.status}.`
      )
    );
    apiErr.httpStatus = response.status;
    apiErr.isNetworkError = false;
    throw apiErr;
  }

  if (!isValidAnalysisResponse(payload)) {
    throw new Error(
      "The backend returned an incomplete or invalid analysis structure."
    );
  }

  return payload;
}
