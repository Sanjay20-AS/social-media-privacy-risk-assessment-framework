import {
  CATEGORY_LABELS,
  type SyntheticAnalyticsResponse,
} from "../types/assessment";

interface SyntheticAnalyticsPanelProps {
  analytics: SyntheticAnalyticsResponse | null;
  loading: boolean;
  error: string | null;
  onRetry: () => void;
}

export function SyntheticAnalyticsPanel({
  analytics,
  loading,
  error,
  onRetry,
}: SyntheticAnalyticsPanelProps) {
  if (loading) {
    return (
      <section className="dash-card" role="status">
        <p className="muted">Loading synthetic demonstration analytics...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="dash-card alert-error" role="alert">
        <h2>Unable to Load Synthetic Analytics</h2>
        <p>{error}</p>
        <button type="button" className="btn btn-primary" onClick={onRetry}>
          Retry
        </button>
      </section>
    );
  }

  if (!analytics) {
    return (
      <section className="dash-card">
        <p className="muted">No synthetic analytics data available.</p>
      </section>
    );
  }

  return (
    <div className="dash-grid">
      <section className="dash-card" aria-labelledby="synthetic-heading">
        <div className="dash-card-header">
          <h2 id="synthetic-heading">Aggregate Privacy Analytics</h2>
          <span className="badge">{analytics.data_label}</span>
        </div>

        <div className="alert alert-error" role="note">
          {analytics.disclaimer}
        </div>

        <div className="rec-list">
          <div className="rec-card">
            <div className="rec-card-header">
              <span>Simulated Assessments</span>
              <strong>{analytics.simulated_assessment_count}</strong>
            </div>
            <div className="rec-card-header">
              <span>Simulated Average Risk Score</span>
              <strong>{analytics.simulated_average_score} / 100</strong>
            </div>
          </div>
        </div>
      </section>

      <section className="dash-card" aria-labelledby="dist-heading">
        <h2 id="dist-heading">Simulated Risk-Level Distribution</h2>
        <div className="category-chart">
          {Object.entries(analytics.risk_level_distribution).map(
            ([level, count]) => {
              const pct =
                analytics.simulated_assessment_count > 0
                  ? Math.round(
                      (count / analytics.simulated_assessment_count) * 100
                    )
                  : 0;
              return (
                <div key={level} className="category-row">
                  <div className="category-row-header">
                    <span className="category-label">{level}</span>
                    <span className="category-score">
                      {count} ({pct}%)
                    </span>
                  </div>
                  <div className="category-bar-track">
                    <div
                      className={`category-bar-fill risk-${level.toLowerCase()}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            }
          )}
        </div>
      </section>

      <section className="dash-card" aria-labelledby="syn-cat-heading">
        <h2 id="syn-cat-heading">Simulated Category Risk Comparison</h2>
        <div className="category-chart">
          {Object.entries(analytics.category_average_scores).map(
            ([key, score]) => (
              <div key={key} className="category-row">
                <div className="category-row-header">
                  <span className="category-label">
                    {CATEGORY_LABELS[key] ?? key}
                  </span>
                  <span className="category-score">{score.toFixed(2)}%</span>
                </div>
                <div className="category-bar-track">
                  <div
                    className="category-bar-fill risk-moderate"
                    style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
                  />
                </div>
              </div>
            )
          )}
        </div>
      </section>

      <section className="dash-card" aria-labelledby="weakness-heading">
        <h2 id="weakness-heading">Simulated Common Privacy Weaknesses</h2>
        <ul className="review-list">
          {analytics.common_weaknesses.map((w) => (
            <li key={w.question_id} className="review-item">
              <span>
                <strong>{w.question_id.toUpperCase()}:</strong> {w.indicator}
              </span>
              <span className="review-answer">{w.affected_percentage}%</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
