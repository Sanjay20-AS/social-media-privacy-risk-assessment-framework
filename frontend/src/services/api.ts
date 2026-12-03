import type {
  AnswerOption,
  AssessmentRecord,
  QuestionnaireResponse,
  RecommendationsResponse,
  ScoringResponse,
  SyntheticAnalyticsResponse,
} from "../types/assessment";
import type { HealthResponse } from "../types/health";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, "") ||
  "http://127.0.0.1:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers ?? {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = `API request failed with status ${response.status}`;
    try {
      const errBody = (await response.json()) as { detail?: unknown };
      if (typeof errBody.detail === "string") {
        detail = errBody.detail;
      }
    } catch {
      // Ignore JSON parse errors on non-JSON error responses
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export const apiService = {
  getHealth: () => request<HealthResponse>("/api/health"),
  getQuestionnaire: () => request<QuestionnaireResponse>("/api/questionnaire"),
  submitAssessment: (responses: Record<string, AnswerOption>) =>
    request<AssessmentRecord>("/api/assessments", {
      method: "POST",
      body: JSON.stringify({ responses }),
    }),
  getAssessment: (id: string) =>
    request<AssessmentRecord>(`/api/assessments/${encodeURIComponent(id)}`),
  deleteAssessment: (id: string) =>
    request<void>(`/api/assessments/${encodeURIComponent(id)}`, {
      method: "DELETE",
    }),
  scoreAssessment: (id: string) =>
    request<ScoringResponse>(`/api/assessments/${encodeURIComponent(id)}/score`, {
      method: "POST",
    }),
  getRecommendations: (id: string) =>
    request<RecommendationsResponse>(
      `/api/assessments/${encodeURIComponent(id)}/recommendations`,
      {
        method: "POST",
      }
    ),
  downloadPdfReport: async (id: string): Promise<Blob> => {
    const response = await fetch(
      `${API_BASE_URL}/api/assessments/${encodeURIComponent(id)}/report/pdf`
    );
    if (!response.ok) {
      throw new Error(`PDF download failed with status ${response.status}`);
    }
    return response.blob();
  },
  downloadJsonReport: async (id: string): Promise<Blob> => {
    const response = await fetch(
      `${API_BASE_URL}/api/assessments/${encodeURIComponent(id)}/report/json`
    );
    if (!response.ok) {
      throw new Error(`JSON download failed with status ${response.status}`);
    }
    return response.blob();
  },
  getSyntheticAnalytics: () =>
    request<SyntheticAnalyticsResponse>("/api/analytics/synthetic"),
};
