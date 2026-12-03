import "@testing-library/jest-dom";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Questionnaire } from "./Questionnaire";
import { apiService } from "../services/api";
import type { QuestionnaireResponse } from "../types/assessment";

const mockQuestionnaire: QuestionnaireResponse = {
  sections: [
    { id: "section_a", title: "Section A — Profile" },
    { id: "section_b", title: "Section B — Controls" },
  ],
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
    {
      id: "q2",
      number: 2,
      section_id: "section_b",
      indicator: "Post visibility",
      question: "Are your posts public?",
      explanation: "Public posts expose activity.",
      options: ["Yes", "No", "Not Sure"],
    },
  ],
  total_questions: 2,
};

describe("Questionnaire", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    cleanup();
  });

  it("renders questionnaire, tracks progress, validates unanswered, navigates, and submits successfully", async () => {
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "test-uuid-123",
      created_at: "2026-12-03T12:00:00Z",
      responses: { q1: "No", q2: "No" },
    });

    render(<Questionnaire />);

    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    expect(screen.getByText(/Progress: 0 of 2 answered/i)).toBeInTheDocument();

    // Unanswered validation
    fireEvent.click(screen.getByRole("button", { name: /Next Section/i }));
    expect(
      screen.getByText(/Please answer all questions in this section/i)
    ).toBeInTheDocument();

    // Answer Q1 and advance
    fireEvent.click(screen.getByLabelText("No"));
    expect(screen.getByText(/Progress: 1 of 2 answered/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Next Section/i }));

    // Section B
    expect(await screen.findByText("Section B — Controls")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("No"));
    expect(screen.getByText(/Progress: 2 of 2 answered/i)).toBeInTheDocument();

    // Review screen
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    expect(await screen.findByText("Review Your Answers")).toBeInTheDocument();

    // Submit
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));
    expect(await screen.findByText("Assessment Submitted")).toBeInTheDocument();
    expect(screen.getByText("test-uuid-123")).toBeInTheDocument();
  });

  it("displays an error message when submission fails", async () => {
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockRejectedValue(
      new Error("Server validation error")
    );

    render(<Questionnaire />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();

    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Next Section/i }));
    expect(await screen.findByText("Section B — Controls")).toBeInTheDocument();

    fireEvent.click(screen.getByLabelText("Yes"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/Submission failed: Server validation error/i)
      ).toBeInTheDocument();
    });
  });

  it("confirms and deletes a submitted assessment successfully", async () => {
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "del-uuid-1",
      created_at: "2026-12-03T12:00:00Z",
      responses: { q1: "No", q2: "No" },
    });
    vi.spyOn(apiService, "deleteAssessment").mockResolvedValue(undefined);

    render(<Questionnaire />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("No"));
    fireEvent.click(screen.getByRole("button", { name: /Next Section/i }));
    expect(await screen.findByText("Section B — Controls")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("No"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Assessment Submitted")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Delete Assessment/i }));
    expect(
      screen.getByText(/Confirm Permanent Deletion/i)
    ).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));
    expect(await screen.findByText("Assessment Deleted")).toBeInTheDocument();
    expect(
      screen.getByText(/del-uuid-1 has been permanently deleted/i)
    ).toBeInTheDocument();
  });

  it("displays an error message when assessment deletion fails", async () => {
    vi.spyOn(apiService, "getQuestionnaire").mockResolvedValue(mockQuestionnaire);
    vi.spyOn(apiService, "submitAssessment").mockResolvedValue({
      id: "del-uuid-2",
      created_at: "2026-12-03T12:00:00Z",
      responses: { q1: "No", q2: "No" },
    });
    vi.spyOn(apiService, "deleteAssessment").mockRejectedValue(
      new Error("Assessment not found.")
    );

    render(<Questionnaire />);
    expect(await screen.findByText("Section A — Profile")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("No"));
    fireEvent.click(screen.getByRole("button", { name: /Next Section/i }));
    expect(await screen.findByText("Section B — Controls")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("No"));
    fireEvent.click(screen.getByRole("button", { name: /Review Answers/i }));
    fireEvent.click(screen.getByRole("button", { name: /Submit Assessment/i }));

    expect(await screen.findByText("Assessment Submitted")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Delete Assessment/i }));
    fireEvent.click(screen.getByRole("button", { name: /Confirm Delete/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/Deletion failed: Assessment not found\./i)
      ).toBeInTheDocument();
    });
  });
});
