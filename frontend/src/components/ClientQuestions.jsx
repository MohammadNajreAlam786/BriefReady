import { Check, Copy, MessageCircleQuestion } from "lucide-react";

const PRIORITY_STYLES = {
  High: "border-rose-200 bg-rose-50 text-rose-700",
  Medium: "border-amber-200 bg-amber-50 text-amber-700",
  Low: "border-slate-200 bg-slate-100 text-slate-700",
};

export default function ClientQuestions({
  questions = [],
  onUpdateQuestion,
  onUpdatePriority,
  onCopyQuestion,
  onCopyAllQuestions,
  copiedKey,
}) {
  return (
    <section
      id="questions-section"
      aria-labelledby="questions-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-indigo-100 p-2 text-indigo-700">
            <MessageCircleQuestion className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="questions-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Client Clarification Questions
            </h2>
            <p className="text-xs text-slate-500">
              Edit wording or priority before copying to send to your client
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onCopyAllQuestions}
          className="inline-flex items-center gap-1.5 rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {copiedKey === "all-questions" ? (
            <>
              <Check className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copied All Questions</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copy All Questions</span>
            </>
          )}
        </button>
      </div>

      {questions.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
          No clarification questions generated.
        </p>
      ) : (
        <ol className="mt-4 space-y-3">
          {questions.map((item, index) => {
            const badgeStyle =
              PRIORITY_STYLES[item.priority] || PRIORITY_STYLES.Medium;
            const isCopied = copiedKey === item.id;

            return (
              <li
                key={item.id}
                className="rounded-xl border border-slate-200 bg-slate-50/40 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-semibold text-slate-500">
                      Question {index + 1}
                    </span>
                    <label htmlFor={`priority-${item.id}`} className="sr-only">
                      Priority for question {index + 1}
                    </label>
                    <select
                      id={`priority-${item.id}`}
                      value={item.priority}
                      onChange={(e) =>
                        onUpdatePriority(item.id, e.target.value)
                      }
                      className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-300 ${badgeStyle}`}
                    >
                      <option value="High">High Priority</option>
                      <option value="Medium">Medium Priority</option>
                      <option value="Low">Low Priority</option>
                    </select>
                  </div>

                  <button
                    type="button"
                    onClick={() => onCopyQuestion(item)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 transition hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  >
                    {isCopied ? (
                      <>
                        <Check
                          className="h-3.5 w-3.5 text-emerald-600"
                          aria-hidden="true"
                        />
                        <span className="text-emerald-700">Copied</span>
                      </>
                    ) : (
                      <>
                        <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                        <span>Copy Question</span>
                      </>
                    )}
                  </button>
                </div>

                <label htmlFor={`question-${item.id}`} className="sr-only">
                  Clarification question {index + 1}
                </label>
                <textarea
                  id={`question-${item.id}`}
                  rows={2}
                  value={item.question}
                  onChange={(e) => onUpdateQuestion(item.id, e.target.value)}
                  className="mt-2.5 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-800 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
                />
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
