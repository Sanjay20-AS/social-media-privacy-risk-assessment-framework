import { useCallback, useEffect, useRef, useState } from "react";
import { CategoryRiskChart } from "../components/CategoryRiskChart";
import { PrivacyChecklist } from "../components/PrivacyChecklist";
import { Questionnaire } from "../components/Questionnaire";
import { RecommendationList } from "../components/RecommendationList";
import { RiskOverviewCard } from "../components/RiskOverviewCard";
import { apiService } from "../services/api";
import type {
  AssessmentRecord,
  RecommendationsResponse,
  ScoringResponse,
} from "../types/assessment";
import type { HealthResponse } from "../types/health";

type NavTab = "dashboard" | "assessment" | "recommendations" | "checklist";

export function LandingPage() {
  const [activeTab, setActiveTab] = useState<NavTab>("assessment");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);

  const [assessmentId, setAssessmentId] = useState<string | null>(null);
  const [scoring, setScoring] = useState<ScoringResponse | null>(null);
  const [recommendations, setRecommendations] =
    useState<RecommendationsResponse | null>(null);
  const [resultsLoading, setResultsLoading] = useState<boolean>(false);
  const [resultsError, setResultsError] = useState<string | null>(null);
  const [completedChecklist, setCompletedChecklist] = useState<
    Record<string, boolean>
  >({});
  const requestEpochRef = useRef(0);

  useEffect(() => {
    let active = true;
    apiService
      .getHealth()
      .then((data) => {
        if (active) {
          setHealth(data);
          setHealthError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setHealthError(
            err instanceof Error ? err.message : "Backend unreachable"
          );
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const loadAssessmentResults = useCallback(async (id: string) => {
    const epoch = ++requestEpochRef.current;
    setResultsLoading(true);
    setResultsError(null);
    try {
      const [scoreRes, recRes] = await Promise.all([
        apiService.scoreAssessment(id),
        apiService.getRecommendations(id),
      ]);
      if (epoch !== requestEpochRef.current) return;
      setScoring(scoreRes);
      setRecommendations(recRes);
      setCompletedChecklist({});
    } catch (err: unknown) {
      if (epoch !== requestEpochRef.current) return;
      setScoring(null);
      setRecommendations(null);
      setResultsError(
        err instanceof Error
          ? err.message
          : "Failed to load assessment analysis."
      );
    } finally {
      if (epoch === requestEpochRef.current) {
        setResultsLoading(false);
      }
    }
  }, []);

  const handleAssessmentCompleted = (record: AssessmentRecord) => {
    setAssessmentId(record.id);
    setActiveTab("dashboard");
    void loadAssessmentResults(record.id);
  };

  const handleAssessmentDeleted = () => {
    requestEpochRef.current += 1;
    setAssessmentId(null);
    setScoring(null);
    setRecommendations(null);
    setCompletedChecklist({});
    setResultsError(null);
    setResultsLoading(false);
  };

  const handleToggleChecklist = (itemId: string) => {
    setCompletedChecklist((prev) => ({
      ...prev,
      [itemId]: !prev[itemId],
    }));
  };

  const renderEmptyState = () => (
    <section className="dash-card empty-panel">
      <h2>No Assessment Selected</h2>
      <p className="muted">
        Complete the 20-indicator privacy self-assessment questionnaire to view
        your risk overview, category breakdown, and prioritized recommendations.
      </p>
      <button
        type="button"
        className="btn btn-primary"
        onClick={() => setActiveTab("assessment")}
      >
        Start New Assessment
      </button>
    </section>
  );

  const renderLoadingOrError = () => {
    if (resultsLoading) {
      return (
        <section className="dash-card" role="status">
          <p className="muted">Analyzing assessment results...</p>
        </section>
      );
    }
    if (resultsError) {
      return (
        <section className="dash-card alert-error" role="alert">
          <h2>Unable to Load Results</h2>
          <p>{resultsError}</p>
          <div className="nav-actions">
            {assessmentId && (
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => void loadAssessmentResults(assessmentId)}
              >
                Retry
              </button>
            )}
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setActiveTab("assessment")}
            >
              Return to New Assessment
            </button>
          </div>
        </section>
      );
    }
    return null;
  };

  return (
    <div className="app-shell">
      <aside className="sidebar" aria-label="Primary Navigation">
        <div className="brand">
          <span className="brand-tag">SPRF · Educational</span>
          <h1 className="brand-title">Privacy Risk Framework</h1>
        </div>

        <nav className="nav-menu">
          <button
            type="button"
            className={`nav-btn ${activeTab === "dashboard" ? "active" : ""}`}
            onClick={() => setActiveTab("dashboard")}
          >
            Dashboard
          </button>
          <button
            type="button"
            className={`nav-btn ${activeTab === "assessment" ? "active" : ""}`}
            onClick={() => setActiveTab("assessment")}
          >
            New Assessment
          </button>
          <button
            type="button"
            className={`nav-btn ${
              activeTab === "recommendations" ? "active" : ""
            }`}
            onClick={() => setActiveTab("recommendations")}
          >
            Recommendations
          </button>
          <button
            type="button"
            className={`nav-btn ${activeTab === "checklist" ? "active" : ""}`}
            onClick={() => setActiveTab("checklist")}
          >
            Privacy Checklist
          </button>
        </nav>

        <div className="sidebar-status">
          <span className="status-label">API Status</span>
          {health ? (
            <span className="status-ok">
              {health.status} · SQLite {health.database}
            </span>
          ) : healthError ? (
            <span className="status-err">Unavailable</span>
          ) : (
            <span className="muted">Checking...</span>
          )}
        </div>
      </aside>

      <main className="main-content">
        <section className="dash-card" hidden={activeTab !== "assessment"}>
          <div className="dash-card-header">
            <h2>Privacy Self-Assessment Questionnaire</h2>
            <span className="badge">20 Indicators</span>
          </div>
          <Questionnaire
            onAssessmentCompleted={handleAssessmentCompleted}
            onAssessmentDeleted={handleAssessmentDeleted}
          />
        </section>

        {activeTab === "dashboard" && (
          <>
            {!assessmentId && renderEmptyState()}
            {assessmentId && renderLoadingOrError()}
            {assessmentId && !resultsLoading && !resultsError && scoring && (
              <div className="dash-grid">
                <RiskOverviewCard scoring={scoring} />
                <CategoryRiskChart scoring={scoring} />
              </div>
            )}
          </>
        )}

        {activeTab === "recommendations" && (
          <>
            {!assessmentId && renderEmptyState()}
            {assessmentId && renderLoadingOrError()}
            {assessmentId &&
              !resultsLoading &&
              !resultsError &&
              recommendations && (
                <RecommendationList
                  recommendations={recommendations.recommendations}
                />
              )}
          </>
        )}

        {activeTab === "checklist" && (
          <>
            {!assessmentId && renderEmptyState()}
            {assessmentId && renderLoadingOrError()}
            {assessmentId &&
              !resultsLoading &&
              !resultsError &&
              recommendations && (
                <PrivacyChecklist
                  items={recommendations.checklist}
                  completedIds={completedChecklist}
                  onToggle={handleToggleChecklist}
                />
              )}
          </>
        )}
      </main>
    </div>
  );
}
