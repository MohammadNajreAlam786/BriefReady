import { AlertTriangle, CheckCircle2, HelpCircle } from "lucide-react";

export default function SummaryCards({
  confirmedCount,
  unclearCount,
  missingCount,
}) {
  const cards = [
    {
      label: "Confirmed Requirements",
      count: confirmedCount,
      description: "Explicitly stated in the client's original request.",
      icon: CheckCircle2,
      cardClass: "border-emerald-200 bg-emerald-50/40",
      iconClass: "bg-emerald-100 text-emerald-700",
      countClass: "text-emerald-800",
    },
    {
      label: "Unclear Requirements",
      count: unclearCount,
      description: "Mentioned in the request, but ambiguous or subjective.",
      icon: AlertTriangle,
      cardClass: "border-amber-200 bg-amber-50/40",
      iconClass: "bg-amber-100 text-amber-700",
      countClass: "text-amber-800",
    },
    {
      label: "Missing Information",
      count: missingCount,
      description: "Critical scope decisions not yet provided by the client.",
      icon: HelpCircle,
      cardClass: "border-rose-200 bg-rose-50/40",
      iconClass: "bg-rose-100 text-rose-700",
      countClass: "text-rose-800",
    },
  ];

  return (
    <section id="summary-section" aria-labelledby="summary-heading">
      <h2 id="summary-heading" className="sr-only">
        Analysis Summary
      </h2>
      <div className="grid gap-4 sm:grid-cols-3">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className={`rounded-xl border p-5 shadow-xs ${card.cardClass}`}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-sm font-medium text-slate-700">
                    {card.label}
                  </p>
                  <p className={`mt-2 text-3xl font-bold ${card.countClass}`}>
                    {card.count}
                  </p>
                </div>
                <div className={`rounded-lg p-2.5 ${card.iconClass}`}>
                  <Icon className="h-5 w-5" aria-hidden="true" />
                </div>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-600">
                {card.description}
              </p>
            </div>
          );
        })}
      </div>
    </section>
  );
}
