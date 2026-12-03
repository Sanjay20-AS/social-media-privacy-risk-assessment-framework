import { useEffect, useState } from "react";
import { Questionnaire } from "../components/Questionnaire";
import { apiService } from "../services/api";
import type { HealthResponse } from "../types/health";

export function LandingPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    let active = true;
    apiService
      .getHealth()
      .then((data) => {
        if (active) {
          setHealth(data);
          setError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setError(err instanceof Error ? err.message : "Backend unreachable");
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="container">
      <section className="card">
        <span className="badge">
          Phase 2 · Privacy Self-Assessment Questionnaire
        </span>
        <h1>Social Media Privacy Risk Assessment Framework</h1>
        <p className="subtitle">
          A defensive, educational self-assessment framework for evaluating
          personal social media privacy posture without scraping, credential
          collection, or platform circumvention.
        </p>

        <div className="status-box">
          <h2>System Connectivity</h2>
          {loading && <p>Checking backend API...</p>}
          {!loading && error && (
            <p className="status-error">Backend unavailable: {error}</p>
          )}
          {!loading && health && (
            <ul className="status-list">
              <li>
                <strong>API Status:</strong> {health.status}
              </li>
              <li>
                <strong>Environment:</strong> {health.environment}
              </li>
              <li>
                <strong>Database (SQLite):</strong> {health.database}
              </li>
            </ul>
          )}
        </div>

        <Questionnaire />
      </section>
    </main>
  );
}
