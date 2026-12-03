import {
  CATEGORY_LABELS,
  type PriorityLevel,
  type RecommendationItem,
} from "../types/assessment";

interface RecommendationListProps {
  recommendations: RecommendationItem[];
}

const PRIORITY_CLASS: Record<PriorityLevel, string> = {
  Critical: "priority-critical",
  High: "priority-high",
  Medium: "priority-medium",
  Low: "priority-low",
};

export function RecommendationList({ recommendations }: RecommendationListProps) {
  return (
    <section className="dash-card" aria-labelledby="recommendations-heading">
      <div className="dash-card-header">
        <h2 id="recommendations-heading">Prioritized Recommendations</h2>
        <span className="dash-meta">{recommendations.length} item(s)</span>
      </div>

      {recommendations.length === 0 ? (
        <p className="empty-state">
          No corrective recommendations were generated for this assessment. All
          indicators were answered protectively.
        </p>
      ) : (
        <div className="rec-list">
          {recommendations.map((rec) => (
            <article key={rec.recommendation_id} className="rec-card">
              <div className="rec-card-header">
                <h3 className="rec-title">{rec.title}</h3>
                <span className={`priority-badge ${PRIORITY_CLASS[rec.priority]}`}>
                  {rec.priority}
                </span>
              </div>
              <p className="rec-meta">
                <span>{CATEGORY_LABELS[rec.category] ?? rec.category}</span>
                <span> · </span>
                <span>{rec.question_id.toUpperCase()}</span>
              </p>
              <p className="rec-explanation">{rec.explanation}</p>
              <ul className="rec-actions">
                {rec.actions.map((action, idx) => (
                  <li key={idx}>{action}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
