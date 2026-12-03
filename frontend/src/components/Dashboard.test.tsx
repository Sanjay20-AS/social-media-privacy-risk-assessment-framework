import "@testing-library/jest-dom";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { CategoryRiskChart } from "./CategoryRiskChart";
import { PrivacyChecklist } from "./PrivacyChecklist";
import { RecommendationList } from "./RecommendationList";
import { RiskOverviewCard } from "./RiskOverviewCard";
import { LandingPage } from "../pages/LandingPage";
import { apiService } from "../services/api";
import type {
  QuestionnaireResponse,
  RecommendationsResponse,
  ScoringResponse,
} from "../types/assessment";

const mockScoring: ScoringResponse = {
  assessment_id: "assess-1",
  overall_score: 35,
  risk_level: "MODERATE",
  category_scores: {
    profile_visibility: 50.0,
    personal_information_exposure: 25.0,
    contact_location_exposure: 0.0,
    social_interaction_controls: 33.33,
    third_party_access: 100.0,
    authentication_security: 50.0,
    suspicious_activity_awareness: 0.0,
    historical_content_exposure: 0.0,
  },
  category_weights: {
    profile_visibility: 10,
    personal_information_exposure: 15,
    contact_location_exposure: 15,
    social_interaction_controls: 10,
    third_party_access: 10,
    authentication_security: 20,
    suspicious_activity_awareness: 10,
    historical_content_exposure: 10,
  },
  indicator_contributions: [],
  unknown_answer_count: 1,
  total_questions: 20,
  explanation: "Overall educational privacy risk score is 35/100 (MODERATE).",
};

const mockRecs: RecommendationsResponse = {
  assessment_id: "assess-1",
  overall_score: 35,
  risk_level: "MODERATE",
  total_recommendations: 2,
  recommendations: [
    {
      recommendation_id: "REC-13",
      question_id: "q13",
      category: "authentication_security",
      title: "Enable multi-factor authentication (MFA)",
      explanation: "Without MFA, anyone who obtains your password can access your account.",
      priority: "Critical",
      actions: ["Enable MFA using an authenticator app."],
      checklist_item_id: "CHK-Q13",
    },
    {
      recommendation_id: "REC-01",
      question_id: "q1",
      category: "profile_visibility",
      title: "Restrict overall profile visibility",
      explanation: "Review your account privacy settings.",
      priority: "Low",
      actions: ["Inspect your account privacy settings."],
      checklist_item_id: "CHK-Q1",
    },
  ],
  checklist: [
    {
      id: "CHK-Q13",
      question_id: "q13",
      category: "authentication_security",
      priority: "Critical",
      action: "Enable multi-factor authentication (MFA)",
    },
    {
      id: "CHK-Q1",
      question_id: "q1",
      category: "profile_visibility",
      priority: "Low",
      action: "Verify: Set profile visibility to approved connections only",
    },
  ],
};

const mockQuestionnaire: QuestionnaireResponse = {
  sections: [{ id: "section_a", title: "Section A — Profile" }],
  questions: [
    {
      id: "q1",
      number: 1,
      section_id: "section_a",
      indicator: "Profile visibility",
      question: "Is your profile public?",
      explanation: "Public profiles expose info.",
      options: ["Yes", "No", "Not Sure"],
    },
  ],
  total_questions: 1,
};

describe("Phase 6 Dashboard Components & Integration", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    cleanup();
  });

  it("renders RiskOverviewCard with overall score and risk level", () => {
    render(<RiskOverviewCard scoring={mockScoring} />);
    expect(screen.getByText("35")).toBeInTheDocument();
    expect(screen.getByText("MODERATE")).toBeInTheDocument();
    expect(screen.getByText(/35\/100 \(MODERATE\)/i)).toBeInTheDocument();
  });

  it("renders CategoryRiskChart with all eight categories", () => {
    render(<CategoryRiskChart scoring={mockScoring} />);
    expect(screen.getByText("Profile Visibility")).toBeInTheDocument();
    expect(screen.getByText("Personal Information Exposure")).toBeInTheDocument();
    expect(screen.getByText("Contact & Location Exposure")).toBeInTheDocument();
    expect(screen.getByText("Social Interaction Controls")).toBeInTheDocument();
    expect(screen.getByText("Third-Party Access")).toBeInTheDocument();
    expect(screen.getByText("Authentication Security")).toBeInTheDocument();
    expect(screen.getByText("Suspicious Activity Awareness")).toBeInTheDocument();
    expect(screen.getByText("Historical Content Exposure")).toBeInTheDocument();
  });

  it("renders RecommendationList with priorities and empty state", () => {
    const { rerender } = render(
      <RecommendationList recommendations={mockRecs.recommendations} />
    );
    expect(
      screen.getByText("Enable multi-factor authentication (MFA)")
    ).toBeInTheDocument();
    expect(screen.getByText("Critical")).toBeInTheDocument();
    expect(screen.getByText("Low")).toBeInTheDocument();

    rerender(<RecommendationList recommendations={[]} />);
    expect(
      screen.getByText(/No corrective recommendations were generated/i)
    ).toBeInTheDocument();
  });

  it("toggles PrivacyChecklist items and updates completion progress", () => {
    const completed: Record<string, boolean> = {};
    const onToggle = vi.fn((id: string) => {
      completed[id] = !completed[id];
    });

    const { rerender } = render(
      <PrivacyChecklist
        items={mockRecs.checklist}
        completedIds={completed}
        onToggle={onToggle}
      />
    );
    expect(screen.getByText("0 of 2 completed (0%)")).toBeInTheDocument();

    const checkboxes = screen.getAllByRole("checkbox");
    fireEvent.click(checkboxes[0]);
    expect(onToggle).toHaveBeenCalledWith("CHK-Q13");

    rerender(
      <PrivacyChecklist
        items={mockRecs.checklist}
        completedIds={{ "CHK-Q13": true }}
        onToggle={onToggle}
      />
    );
    expect(screen.getByText("1 of 2 completed (50%)")).toBeInTheDocument();
  });

  it("submits questionnaire, loads dashboard results, and handles loading/error states", async () => {
    vi.spyOn(apiService, "getHealth").mockResolvedValue({
      status: "ok",
      service: "Social Media Privacy Risk Assessment Framework",
      environment: "development",
      database: "connected",
    });
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "assess-1",
      created_at: "2026-12-03T13:00:00Z",
      responses: { q1: "Yes" },
    });
    vi.spyOn(apiService, "scoreAssessment").mockResolvedValue(mockScoring);
    vi.spyOn(apiService, "getRecommendations").mockResolvedValue(mockRecs);

    render(<LandingPage />);

    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Overall Risk Overview")).toBeInTheDocument();
    expect(screen.getByText("35")).toBeInTheDocument();
    expect(screen.getByText("MODERATE")).toBeInTheDocument();
  });

  it("displays API error state when scoring fails", async () => {
    vi.spyOn(apiService, "getHealth").mockResolvedValue({
      status: "ok",
      service: "Social Media Privacy Risk Assessment Framework",
      environment: "development",
      database: "connected",
    });
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "assess-err",
      created_at: "2026-12-03T13:00:00Z",
      responses: { q1: "Yes" },
    });
    vi.spyOn(apiService, "scoreAssessment").mockRejectedValue(
      new Error("Scoring service unavailable")
    );
    vi.spyOn(apiService, "getRecommendations").mockResolvedValue(mockRecs);

    render(<LandingPage />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    await waitFor(() => {
      expect(screen.getByText("Unable to Load Results")).toBeInTheDocument();
      expect(screen.getByText("Scoring service unavailable")).toBeInTheDocument();
    });
  });

  it("invokes onAssessmentDeleted on successful deletion and not on failure", async () => {
    const { Questionnaire } = await import("./Questionnaire");
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "assess-del-1",
      created_at: "2026-12-03T13:00:00Z",
      responses: { q1: "Yes" },
    });
    const deleteSpy = vi
      .spyOn(apiService, "deleteAssessment")
      .mockRejectedValueOnce(new Error("Delete failed"))
      .mockResolvedValueOnce(undefined);
    const onDeleted = vi.fn();

    render(<Questionnaire onAssessmentDeleted={onDeleted} />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Assessment Submitted")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Delete Assessment/i }));
    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));

    expect(
      await screen.findByText(/Deletion failed: Delete failed/i)
    ).toBeInTheDocument();
    expect(onDeleted).not.toHaveBeenCalled();

    // Retry deletion -> succeeds
    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));
    expect(await screen.findByText("Assessment Deleted")).toBeInTheDocument();
    expect(deleteSpy).toHaveBeenCalledWith("assess-del-1");
    expect(onDeleted).toHaveBeenCalledWith("assess-del-1");
  });

  it("preserves Questionnaire across tab switches and clears Dashboard after deletion", async () => {
    vi.spyOn(apiService, "getHealth").mockResolvedValue({
      status: "ok",
      service: "Social Media Privacy Risk Assessment Framework",
      environment: "development",
      database: "connected",
    });
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "assess-life-1",
      created_at: "2026-12-03T13:00:00Z",
      responses: { q1: "Yes" },
    });
    vi.spyOn(apiService, "scoreAssessment").mockResolvedValue(mockScoring);
    vi.spyOn(apiService, "getRecommendations").mockResolvedValue(mockRecs);
    vi.spyOn(apiService, "deleteAssessment")
      .mockRejectedValueOnce(new Error("Delete failed"))
      .mockResolvedValueOnce(undefined);

    render(<LandingPage />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Overall Risk Overview")).toBeInTheDocument();

    // Return to New Assessment tab -> Questionnaire still shows submitted state
    fireEvent.click(screen.getByRole("button", { name: "New Assessment" }));
    fireEvent.click(screen.getByRole("button", { name: /Delete Assessment/i }));
    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));

    // Failed deletion preserves Dashboard results
    expect(
      await screen.findByText(/Deletion failed: Delete failed/i)
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Dashboard" }));
    expect(await screen.findByText("Overall Risk Overview")).toBeInTheDocument();

    // Return and retry deletion -> succeeds and clears Dashboard
    fireEvent.click(screen.getByRole("button", { name: "New Assessment" }));
    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));
    expect(await screen.findByText("Assessment Deleted")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Dashboard" }));
    expect(await screen.findByText("No Assessment Selected")).toBeInTheDocument();
  });

  it("handles PDF and JSON report downloads and download errors", async () => {
    vi.spyOn(apiService, "getHealth").mockResolvedValue({
      status: "ok",
      service: "Social Media Privacy Risk Assessment Framework",
      environment: "development",
      database: "connected",
    });
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "assess-exp-1",
      created_at: "2026-12-03T13:00:00Z",
      responses: { q1: "Yes" },
    });
    vi.spyOn(apiService, "scoreAssessment").mockResolvedValue(mockScoring);
    vi.spyOn(apiService, "getRecommendations").mockResolvedValue(mockRecs);
    vi.spyOn(apiService, "downloadPdfReport").mockResolvedValue(
      new Blob(["%PDF-1.4"], { type: "application/pdf" })
    );
    vi.spyOn(apiService, "downloadJsonReport").mockRejectedValue(
      new Error("JSON export unavailable")
    );

    const createObjectURL = vi.fn(() => "blob:mock-url");
    const revokeObjectURL = vi.fn();
    Object.defineProperty(URL, "createObjectURL", { value: createObjectURL, writable: true });
    Object.defineProperty(URL, "revokeObjectURL", { value: revokeObjectURL, writable: true });

    render(<LandingPage />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Export Assessment Report")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Download PDF Report/i }));
    expect(
      await screen.findByText(/Downloaded privacy_assessment_assess-exp-1\.pdf/i)
    ).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Download JSON Report/i }));
    expect(
      await screen.findByText(/JSON export unavailable/i)
    ).toBeInTheDocument();
  });

  it("displays synthetic analytics with explicit demonstration disclaimer", async () => {
    vi.spyOn(apiService, "getHealth").mockResolvedValue({
      status: "ok",
      service: "Social Media Privacy Risk Assessment Framework",
      environment: "development",
      database: "connected",
    });
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "getSyntheticAnalytics").mockResolvedValue({
      data_label: "Synthetic Demonstration Data",
      disclaimer:
        "All analytics shown here are synthetic demonstration data and do not represent actual user assessments.",
      simulated_assessment_count: 120,
      simulated_average_score: 43.5,
      risk_level_distribution: { LOW: 24, MODERATE: 42, HIGH: 39, CRITICAL: 15 },
      category_average_scores: {
        profile_visibility: 48.0,
        personal_information_exposure: 41.25,
        contact_location_exposure: 38.5,
        social_interaction_controls: 44.0,
        third_party_access: 52.5,
        authentication_security: 36.0,
        suspicious_activity_awareness: 46.5,
        historical_content_exposure: 51.0,
      },
      common_weaknesses: [
        {
          question_id: "q11",
          indicator: "Third-party application access",
          affected_percentage: 52.5,
        },
      ],
    });

    render(<LandingPage />);
    fireEvent.click(screen.getByRole("button", { name: "Synthetic Analytics" }));

    expect(await screen.findByText("Aggregate Privacy Analytics")).toBeInTheDocument();
    expect(screen.getByText("Synthetic Demonstration Data")).toBeInTheDocument();
    expect(
      screen.getByText(
        /All analytics shown here are synthetic demonstration data and do not represent actual user assessments\./i
      )
    ).toBeInTheDocument();
    expect(screen.getByText("120")).toBeInTheDocument();
  });
});
