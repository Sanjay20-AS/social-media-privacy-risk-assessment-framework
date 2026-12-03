import type { RiskLevel, ScoringResponse } from "../types/assessment";

interface RiskOverviewCardProps {
  scoring: ScoringResponse;
}

const RISK_CLASS: Record<RiskLevel, string> = {
  LOW: "risk-low",
  MODERATE: "risk-moderate",
  HIGH: "risk-high",
  CRITICAL: "risk-critical",
};

export function RiskOverviewCard({ scoring }: RiskOverviewCardProps) {
  const riskClass = RISK_CLASS[scoring.risk_level];

  return (
    <section className="dash-card" aria-labelledby="risk-overview-heading">
      <div className="dash-card-header">
        <h2 id="risk-overview-heading">Overall Risk Overview</h2>
        <span className={`risk-badge ${riskClass}`}>{scoring.risk_level}</span>
      </div>

      <div className="score-display">
        <div className="score-value">
          <span className="score-number">{scoring.overall_score}</span>
          <span className="score-max">/ 100</span>
        </div>
        <div className="score-bar-track" aria-hidden="true">
          <div
            className={`score-bar-fill ${riskClass}`}
            style={{ width: `${scoring.overall_score}%` }}
          />
        </div>
      </div>

      <p className="dash-explanation">{scoring.explanation}</p>
      <p className="dash-meta">
        Based on {scoring.total_questions} self-reported indicators (
        {scoring.unknown_answer_count} marked Not Sure).
      </p>
    </section>
  );
}
