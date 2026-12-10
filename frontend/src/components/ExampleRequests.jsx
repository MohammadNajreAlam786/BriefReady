import { Globe, ShoppingBag, Smartphone } from "lucide-react";
import { EXAMPLE_REQUESTS } from "../utils/formatters";

const ICON_MAP = {
  website: Globe,
  mobile: Smartphone,
  ecommerce: ShoppingBag,
};

export default function ExampleRequests({ currentText, onSelectExample }) {
  return (
    <section aria-labelledby="examples-heading" className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2
          id="examples-heading"
          className="text-sm font-semibold uppercase tracking-wider text-slate-500"
        >
          Try an Example Client Request
        </h2>
        <span className="text-xs text-slate-500">
          Select a sample to populate the request editor
        </span>
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        {EXAMPLE_REQUESTS.map((example) => {
          const Icon = ICON_MAP[example.id] || Globe;
          const isSelected = currentText.trim() === example.text.trim();

          return (
            <button
              key={example.id}
              type="button"
              onClick={() => onSelectExample(example.text)}
              className={`group flex flex-col items-start rounded-xl border p-4 text-left transition focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                isSelected
                  ? "border-indigo-500 bg-indigo-50/50 ring-1 ring-indigo-500"
                  : "border-slate-200 bg-white hover:border-indigo-300 hover:bg-slate-50/70"
              }`}
            >
              <div className="flex w-full items-center justify-between gap-2">
                <span className="inline-flex items-center gap-2 text-sm font-semibold text-slate-900">
                  <Icon
                    className={`h-4 w-4 ${
                      isSelected ? "text-indigo-600" : "text-slate-500 group-hover:text-indigo-600"
                    }`}
                    aria-hidden="true"
                  />
                  {example.label}
                </span>
                <span className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600">
                  {example.category}
                </span>
              </div>

              <p className="mt-2 line-clamp-2 text-xs leading-relaxed text-slate-600">
                &ldquo;{example.text}&rdquo;
              </p>
            </button>
          );
        })}
      </div>
    </section>
  );
}
