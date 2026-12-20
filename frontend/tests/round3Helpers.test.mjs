import test from "node:test";
import assert from "node:assert/strict";
import {
  INPUT_LANGUAGE_OPTIONS,
  OUTPUT_LANGUAGE_OPTIONS,
  PROJECT_TEMPLATE_OPTIONS,
  formatCompleteBriefText,
  formatScopeComparisonReport,
} from "../src/utils/formatters.js";

test("supported language and template option lists match Round 3 contract", () => {
  assert.deepEqual(
    INPUT_LANGUAGE_OPTIONS.map((o) => o.id),
    ["auto", "en", "hi", "te", "es", "fr"]
  );
  assert.deepEqual(
    OUTPUT_LANGUAGE_OPTIONS.map((o) => o.id),
    ["en", "original"]
  );
  assert.deepEqual(
    PROJECT_TEMPLATE_OPTIONS.map((o) => o.id),
    ["auto", "website", "mobile", "ecommerce", "ai_ml"]
  );
});

test("formatCompleteBriefText exports edited template fields and language metadata", () => {
  const sampleAnalysis = {
    original_request: "मुझे restaurant website with contact form चाहिए।",
    confirmed_requirements: [{ id: "conf-1" }],
    unclear_requirements: [],
    missing_information: [{ id: "miss-1" }],
    language_metadata: {
      detected_language_name: "Hindi",
      is_mixed_language: true,
      output_language_name: "English",
    },
    template_analysis: {
      selected_template: "website",
      template_label: "Website Development",
      fields: [
        {
          key: "project_overview",
          label: "Project overview",
          value: "Edited custom overview text",
          status: "Confirmed",
        },
        {
          key: "budget",
          label: "Budget",
          value: "To be confirmed",
          status: "To be confirmed",
        },
      ],
    },
    project_brief: {
      project_overview: "Fallback",
    },
    deliverables_checklist: [{ id: "chk-1", text: "Confirm budget", completed: true }],
    client_questions: [{ id: "q-1", question: "What is your budget?", priority: "High" }],
  };

  const exported = formatCompleteBriefText(sampleAnalysis);
  assert.match(exported, /Detected Language: Hindi \(Mixed\) \| Output Language: English/);
  assert.match(exported, /Project Template: Website Development/);
  assert.match(exported, /Project overview \[Confirmed\]:\nEdited custom overview text/);
  assert.match(exported, /Budget \[To be confirmed\]:\nTo be confirmed/);
  assert.match(exported, /\[x\] Confirm budget/);
});

test("formatScopeComparisonReport includes summary, categorized changes, and exact quotes", () => {
  const report = formatScopeComparisonReport({
    original_request: "Build a website with homepage.",
    updated_request: "Build a website with homepage and payment integration.",
    no_changes_detected: false,
    summary: {
      added_count: 1,
      modified_count: 0,
      removed_count: 0,
      uncertain_count: 0,
      overall_impact: "Medium",
    },
    added_requirements: [
      {
        id: "add-1",
        title: "Payment integration",
        updated_text: "payment integration",
        reason: "Added in updated request.",
        evidence_quote: "payment integration",
        priority: "High",
      },
    ],
    modified_requirements: [],
    removed_requirements: [],
    uncertain_changes: [],
  });

  assert.match(report, /Overall Scope Impact: Medium/);
  assert.match(report, /Added: 1 \| Modified: 0 \| Removed: 0 \| Uncertain: 0/);
  assert.match(report, /\+ \[High\] Payment integration/);
  assert.match(report, /Evidence: "payment integration"/);
});
