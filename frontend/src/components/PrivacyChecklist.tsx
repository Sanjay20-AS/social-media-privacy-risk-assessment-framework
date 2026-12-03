import {
  CATEGORY_LABELS,
  type ChecklistItem,
  type PriorityLevel,
} from "../types/assessment";

interface PrivacyChecklistProps {
  items: ChecklistItem[];
  completedIds: Record<string, boolean>;
  onToggle: (id: string) => void;
}

const PRIORITY_CLASS: Record<PriorityLevel, string> = {
  Critical: "priority-critical",
  High: "priority-high",
  Medium: "priority-medium",
  Low: "priority-low",
};

export function PrivacyChecklist({
  items,
  completedIds,
  onToggle,
}: PrivacyChecklistProps) {
  const total = items.length;
  const completedCount = items.filter((item) => Boolean(completedIds[item.id])).length;
  const percent = total > 0 ? Math.round((completedCount / total) * 100) : 0;

  return (
    <section className="dash-card" aria-labelledby="checklist-heading">
      <div className="dash-card-header">
        <h2 id="checklist-heading">Privacy Improvement Checklist</h2>
        <span className="dash-meta">
          {completedCount} of {total} completed ({percent}%)
        </span>
      </div>

      {total > 0 && (
        <div
          className="progress-track"
          role="progressbar"
          aria-label="Checklist completion progress"
          aria-valuenow={percent}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div className="progress-fill" style={{ width: `${percent}%` }} />
        </div>
      )}

      {total === 0 ? (
        <p className="empty-state">
          No checklist items for this assessment.
        </p>
      ) : (
        <ul className="checklist-list">
          {items.map((item) => {
            const checked = Boolean(completedIds[item.id]);
            return (
              <li
                key={item.id}
                className={`checklist-item ${checked ? "checklist-done" : ""}`}
              >
                <label className="checklist-label">
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => onToggle(item.id)}
                  />
                  <span className="checklist-text">{item.action}</span>
                </label>
                <div className="checklist-badges">
                  <span className="checklist-category">
                    {CATEGORY_LABELS[item.category] ?? item.category}
                  </span>
                  <span className={`priority-badge ${PRIORITY_CLASS[item.priority]}`}>
                    {item.priority}
                  </span>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
