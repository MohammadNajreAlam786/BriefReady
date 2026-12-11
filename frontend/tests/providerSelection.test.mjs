import test from "node:test";
import assert from "node:assert/strict";
import {
  DEFAULT_PROVIDER,
  PROVIDER_OPTIONS,
  getInitialSessionProvider,
  normalizeProviderChoice,
  saveSessionProvider,
} from "../src/utils/providerSelection.js";

function createMemoryStorage() {
  const store = new Map();
  return {
    getItem(key) {
      return store.has(key) ? store.get(key) : null;
    },
    setItem(key, value) {
      store.set(key, String(value));
    },
  };
}

test("new sessions default to mock provider", () => {
  const emptySession = createMemoryStorage();
  assert.equal(DEFAULT_PROVIDER, "mock");
  assert.equal(getInitialSessionProvider(emptySession), "mock");
  assert.equal(getInitialSessionProvider(null), "mock");
});

test("only mock and gemini are exposed as frontend provider options", () => {
  const ids = PROVIDER_OPTIONS.map((option) => option.id);
  assert.deepEqual(ids, ["mock", "gemini"]);
  assert.equal(PROVIDER_OPTIONS[0].badge, "Mock / Demo");
  assert.equal(PROVIDER_OPTIONS[1].badge, "Live AI");
  assert.match(PROVIDER_OPTIONS[1].quotaNote, /free-tier quotas/i);
});

test("user can switch to gemini within a session and invalid values fall back to mock", () => {
  const session = createMemoryStorage();
  assert.equal(getInitialSessionProvider(session), "mock");

  saveSessionProvider(session, "gemini");
  assert.equal(getInitialSessionProvider(session), "gemini");

  // New session starts with mock again
  const newSession = createMemoryStorage();
  assert.equal(getInitialSessionProvider(newSession), "mock");

  // Removed/invalid providers normalize safely to mock
  assert.equal(normalizeProviderChoice("openai"), "mock");
  assert.equal(normalizeProviderChoice("unknown"), "mock");
  assert.equal(normalizeProviderChoice(null), "mock");
});
