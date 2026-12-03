import { CATEGORY_LABELS, type ScoringResponse } from "../types/assessment";

interface CategoryRiskChartProps {
  scoring: ScoringResponse;
}

function getBarColorClass(score: number): string {
  if (score <= 20) return "risk-low";
  if (score <= 40) return "risk-moderate";
  if (score <= 70) return "risk-high";
  return "risk-critical";
}

export function CategoryRiskChart({ scoring }: CategoryRiskChartProps) {
  const entries = Object.entries(scoring.category_scores);

  return (
    <section className="dash-card" aria-labelledby="category-risk-heading">
      <div className="dash-card-header">
        <h2 id="category-risk-heading">Category Risk Analysis</h2>
        <span className="dash-meta">0–100 scale per category</span>
      </div>

      <div className="category-chart">
        {entries.map(([key, score]) => {
          const label = CATEGORY_LABELS[key] ?? key;
          const weight = scoring.category_weights[key];
          const colorClass = getBarColorClass(score);

          return (
            <div key={key} className="category-row">
              <div className="category-row-header">
                <span className="category-label">
                  {label}
                  {weight !== undefined && (
                    <span className="category-weight"> ({weight}% weight)</span>
                  )}
                </span>
                <span className="category-score">{score.toFixed(2)}%</span>
              </div>
              <div
                className="category-bar-track"
                role="progressbar"
                aria-label={`${label} risk score`}
                aria-valuenow={score}
                aria-valuemin={0}
                aria-valuemax={100}
              >
                <div
                  className={`category-bar-fill ${colorClass}`}
                  style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
