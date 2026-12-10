import { useState } from "react";
import {
  Check,
  CheckSquare,
  Copy,
  Pencil,
  Plus,
  Trash2,
  X,
} from "lucide-react";

export default function DeliverablesChecklist({
  items = [],
  onToggleItem,
  onAddItem,
  onEditItem,
  onDeleteItem,
  onCopyChecklist,
  copiedKey,
}) {
  const [newItemText, setNewItemText] = useState("");
  const [editingId, setEditingId] = useState(null);
  const [editingText, setEditingText] = useState("");

  const totalCount = items.length;
  const completedCount = items.filter((item) => item.completed).length;
  const progressPercent =
    totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  const handleAdd = (event) => {
    event.preventDefault();
    const cleaned = newItemText.trim();
    if (!cleaned) return;
    onAddItem(cleaned);
    setNewItemText("");
  };

  const startEditing = (item) => {
    setEditingId(item.id);
    setEditingText(item.text);
  };

  const saveEdit = (id) => {
    const cleaned = editingText.trim();
    if (cleaned) {
      onEditItem(id, cleaned);
    }
    setEditingId(null);
    setEditingText("");
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditingText("");
  };

  return (
    <section
      id="checklist-section"
      aria-labelledby="checklist-heading"
      className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="rounded-lg bg-blue-100 p-2 text-blue-700">
            <CheckSquare className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <h2
              id="checklist-heading"
              className="text-lg font-semibold text-slate-900"
            >
              Deliverables &amp; Readiness Checklist
            </h2>
            <p className="text-xs text-slate-500">
              Track clarification steps and deliverables before starting build
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onCopyChecklist}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          {copiedKey === "checklist" ? (
            <>
              <Check className="h-3.5 w-3.5 text-emerald-600" aria-hidden="true" />
              <span>Copied Checklist</span>
            </>
          ) : (
            <>
              <Copy className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Copy Checklist</span>
            </>
          )}
        </button>
      </div>

      {/* Completion progress indicator */}
      <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50/70 p-3.5">
        <div className="flex items-center justify-between text-xs font-medium text-slate-700">
          <span>
            Completion progress: {completedCount} of {totalCount} completed
          </span>
          <span className="font-semibold text-indigo-700">
            {progressPercent}%
          </span>
        </div>
        <div
          className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-200"
          role="progressbar"
          aria-valuenow={progressPercent}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Checklist completion progress"
        >
          <div
            className="h-full rounded-full bg-indigo-600 transition-all duration-300"
            style={{ width: `${progressPercent}%` }}
          />
        </div>
      </div>

      {/* Add item form */}
      <form onSubmit={handleAdd} className="mt-4 flex gap-2">
        <label htmlFor="new-checklist-item" className="sr-only">
          Add checklist item
        </label>
        <input
          id="new-checklist-item"
          type="text"
          value={newItemText}
          onChange={(e) => setNewItemText(e.target.value)}
          placeholder="Add a deliverable or pre-build verification item..."
          className="flex-1 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-200"
        />
        <button
          type="submit"
          disabled={!newItemText.trim()}
          className="inline-flex items-center gap-1.5 rounded-lg bg-slate-900 px-3.5 py-2 text-sm font-medium text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          <span>Add</span>
        </button>
      </form>

      {/* Checklist items */}
      {items.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-slate-200 bg-slate-50 p-4 text-center text-sm text-slate-500">
          No checklist items yet. Add one above to get started.
        </p>
      ) : (
        <ul className="mt-4 space-y-2">
          {items.map((item) => {
            const isEditing = editingId === item.id;

            return (
              <li
                key={item.id}
                className={`flex items-center justify-between gap-3 rounded-xl border px-3.5 py-2.5 transition ${
                  item.completed
                    ? "border-emerald-200/80 bg-emerald-50/30"
                    : "border-slate-200 bg-white"
                }`}
              >
                <div className="flex min-w-0 flex-1 items-center gap-3">
                  <input
                    id={`chk-${item.id}`}
                    type="checkbox"
                    checked={item.completed}
                    onChange={() => onToggleItem(item.id)}
                    className="h-4 w-4 shrink-0 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                  />

                  {isEditing ? (
                    <input
                      type="text"
                      value={editingText}
                      onChange={(e) => setEditingText(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") {
                          e.preventDefault();
                          saveEdit(item.id);
                        } else if (e.key === "Escape") {
                          cancelEdit();
                        }
                      }}
                      autoFocus
                      aria-label="Edit checklist item"
                      className="w-full rounded-md border border-indigo-300 bg-white px-2.5 py-1 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-200"
                    />
                  ) : (
                    <label
                      htmlFor={`chk-${item.id}`}
                      className={`min-w-0 flex-1 cursor-pointer text-sm ${
                        item.completed
                          ? "text-slate-400 line-through"
                          : "text-slate-800"
                      }`}
                    >
                      {item.text}
                    </label>
                  )}
                </div>

                <div className="flex shrink-0 items-center gap-1">
                  {isEditing ? (
                    <>
                      <button
                        type="button"
                        onClick={() => saveEdit(item.id)}
                        aria-label="Save checklist item"
                        className="rounded-md p-1.5 text-emerald-700 hover:bg-emerald-50"
                      >
                        <Check className="h-4 w-4" aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        onClick={cancelEdit}
                        aria-label="Cancel editing"
                        className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100"
                      >
                        <X className="h-4 w-4" aria-hidden="true" />
                      </button>
                    </>
                  ) : (
                    <>
                      <button
                        type="button"
                        onClick={() => startEditing(item)}
                        aria-label={`Edit "${item.text}"`}
                        className="rounded-md p-1.5 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
                      >
                        <Pencil className="h-4 w-4" aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        onClick={() => onDeleteItem(item.id)}
                        aria-label={`Delete "${item.text}"`}
                        className="rounded-md p-1.5 text-slate-400 transition hover:bg-rose-50 hover:text-rose-600"
                      >
                        <Trash2 className="h-4 w-4" aria-hidden="true" />
                      </button>
                    </>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
