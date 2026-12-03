import { useEffect, useState } from "react";
import { apiService } from "../services/api";
import type {
  AnswerOption,
  AssessmentRecord,
  Question,
  QuestionnaireResponse,
} from "../types/assessment";

interface QuestionnaireProps {
  onAssessmentCompleted?: (record: AssessmentRecord) => void;
  onAssessmentDeleted?: (id: string) => void;
}

export function Questionnaire({
  onAssessmentCompleted,
  onAssessmentDeleted,
}: QuestionnaireProps = {}) {
  const [data, setData] = useState<QuestionnaireResponse | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const [sectionIndex, setSectionIndex] = useState<number>(0);
  const [isReview, setIsReview] = useState<boolean>(false);
  const [responses, setResponses] = useState<Record<string, AnswerOption>>({});
  const [validationError, setValidationError] = useState<string | null>(null);

  const [submitting, setSubmitting] = useState<boolean>(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submittedRecord, setSubmittedRecord] =
    useState<AssessmentRecord | null>(null);
  const [confirmDelete, setConfirmDelete] = useState<boolean>(false);
  const [deleting, setDeleting] = useState<boolean>(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [deletedMessage, setDeletedMessage] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    apiService
      .getQuestionnaire()
      .then((res) => {
        if (active) {
          setData(res);
          setLoadError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setLoadError(
            err instanceof Error ? err.message : "Failed to load questionnaire."
          );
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

  if (loading) {
    return <p className="muted">Loading privacy questionnaire...</p>;
  }

  if (loadError || !data) {
    return (
      <div className="alert alert-error" role="alert">
        Unable to load questionnaire: {loadError ?? "Unknown error"}
      </div>
    );
  }

  const handleDelete = async () => {
    if (!submittedRecord || deleting) return;
    setDeleting(true);
    setDeleteError(null);
    try {
      await apiService.deleteAssessment(submittedRecord.id);
      const deletedId = submittedRecord.id;
      setDeletedMessage(
        `Assessment ${deletedId} has been permanently deleted.`
      );
      setSubmittedRecord(null);
      setConfirmDelete(false);
      onAssessmentDeleted?.(deletedId);
    } catch (err: unknown) {
      setDeleteError(
        err instanceof Error ? err.message : "Failed to delete assessment."
      );
    } finally {
      setDeleting(false);
    }
  };

  const handleReset = () => {
    setSubmittedRecord(null);
    setResponses({});
    setSectionIndex(0);
    setIsReview(false);
    setValidationError(null);
    setSubmitError(null);
    setConfirmDelete(false);
    setDeleteError(null);
    setDeletedMessage(null);
  };

  if (deletedMessage) {
    return (
      <div className="alert alert-success" role="status">
        <h2>Assessment Deleted</h2>
        <p>{deletedMessage}</p>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={handleReset}
        >
          Start New Assessment
        </button>
      </div>
    );
  }

  if (submittedRecord) {
    return (
      <div className="alert alert-success" role="status">
        <h2>Assessment Submitted</h2>
        <p>
          Your self-assessment responses have been saved. This is an educational
          self-assessment and does not guarantee account safety or compromise.
        </p>
        <p>
          <strong>Assessment ID:</strong> <code>{submittedRecord.id}</code>
        </p>
        <p>
          <strong>Saved At:</strong>{" "}
          {new Date(submittedRecord.created_at).toLocaleString()}
        </p>

        {deleteError && (
          <div className="alert alert-error" role="alert">
            Deletion failed: {deleteError}
          </div>
        )}

        {!confirmDelete ? (
          <div className="nav-actions">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleReset}
            >
              Start New Assessment
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => {
                setConfirmDelete(true);
                setDeleteError(null);
              }}
            >
              Delete Assessment
            </button>
          </div>
        ) : (
          <div className="alert alert-error" role="region" aria-label="Confirm deletion">
            <p>
              <strong>Confirm Permanent Deletion:</strong> This will permanently
              delete this locally stored assessment record. This local
              educational tool does not use authenticated multi-user ownership.
            </p>
            <div className="nav-actions">
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setConfirmDelete(false)}
                disabled={deleting}
              >
                Cancel
              </button>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleDelete}
                disabled={deleting}
              >
                {deleting ? "Deleting..." : "Confirm Delete"}
              </button>
            </div>
          </div>
        )}
      </div>
    );
  }

  const totalQuestions = data.total_questions;
  const answeredCount = Object.keys(responses).length;
  const progressPercent = Math.round((answeredCount / totalQuestions) * 100);

  const currentSection = data.sections[sectionIndex];
  const sectionQuestions: Question[] = data.questions.filter(
    (q) => q.section_id === currentSection.id
  );

  const handleSelect = (questionId: string, option: AnswerOption) => {
    setResponses((prev) => ({ ...prev, [questionId]: option }));
    setValidationError(null);
  };

  const getUnansweredInSection = (questions: Question[]): Question[] =>
    questions.filter((q) => !responses[q.id]);

  const handleNext = () => {
    const unanswered = getUnansweredInSection(sectionQuestions);
    if (unanswered.length > 0) {
      setValidationError(
        `Please answer all questions in this section before continuing (unanswered: ${unanswered
          .map((q) => `#${q.number}`)
          .join(", ")}).`
      );
      return;
    }
    setValidationError(null);
    if (sectionIndex < data.sections.length - 1) {
      setSectionIndex((prev) => prev + 1);
    } else {
      setIsReview(true);
    }
  };

  const handlePrevious = () => {
    setValidationError(null);
    if (isReview) {
      setIsReview(false);
    } else if (sectionIndex > 0) {
      setSectionIndex((prev) => prev - 1);
    }
  };

  const handleSubmit = async () => {
    if (submitting) return;
    if (answeredCount < totalQuestions) {
      setValidationError(
        `Please answer all ${totalQuestions} questions before submitting.`
      );
      return;
    }
    setSubmitting(true);
    setSubmitError(null);
    try {
      const record = await apiService.submitAssessment(responses);
      setSubmittedRecord(record);
      onAssessmentCompleted?.(record);
    } catch (err: unknown) {
      setSubmitError(
        err instanceof Error ? err.message : "Failed to submit assessment."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="questionnaire">
      <div className="progress-header">
        <div className="progress-meta">
          <span>
            Progress: {answeredCount} of {totalQuestions} answered (
            {progressPercent}%)
          </span>
          <span>
            {isReview
              ? "Review & Submit"
              : `Step ${sectionIndex + 1} of ${data.sections.length}`}
          </span>
        </div>
        <div
          className="progress-track"
          role="progressbar"
          aria-valuenow={progressPercent}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div
            className="progress-fill"
            style={{ width: `${progressPercent}%` }}
          />
        </div>
      </div>

      {validationError && (
        <div className="alert alert-error" role="alert">
          {validationError}
        </div>
      )}

      {submitError && (
        <div className="alert alert-error" role="alert">
          Submission failed: {submitError}
        </div>
      )}

      {!isReview ? (
        <section aria-labelledby="section-heading">
          <h2 id="section-heading" className="section-title">
            {currentSection.title}
          </h2>

          <div className="question-list">
            {sectionQuestions.map((q) => {
              const isUnanswered = !responses[q.id];
              return (
                <fieldset
                  key={q.id}
                  className={`question-card ${
                    validationError && isUnanswered ? "question-unanswered" : ""
                  }`}
                >
                  <legend className="question-legend">
                    <span className="question-number">Q{q.number}.</span>{" "}
                    {q.question}
                  </legend>
                  <p className="question-explanation">{q.explanation}</p>
                  <div className="radio-group">
                    {q.options.map((option) => (
                      <label key={option} className="radio-label">
                        <input
                          type="radio"
                          name={q.id}
                          value={option}
                          checked={responses[q.id] === option}
                          onChange={() => handleSelect(q.id, option)}
                        />
                        <span>{option}</span>
                      </label>
                    ))}
                  </div>
                </fieldset>
              );
            })}
          </div>

          <div className="nav-actions">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handlePrevious}
              disabled={sectionIndex === 0}
            >
              Previous
            </button>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleNext}
            >
              {sectionIndex < data.sections.length - 1
                ? "Next Section"
                : "Review Answers"}
            </button>
          </div>
        </section>
      ) : (
        <section aria-labelledby="review-heading">
          <h2 id="review-heading" className="section-title">
            Review Your Answers
          </h2>
          <p className="muted">
            Please verify your responses below before submitting.
          </p>

          <ul className="review-list">
            {data.questions.map((q) => (
              <li key={q.id} className="review-item">
                <div>
                  <strong>Q{q.number}:</strong> {q.indicator}
                </div>
                <span className="review-answer">
                  {responses[q.id] ?? "Unanswered"}
                </span>
              </li>
            ))}
          </ul>

          <div className="nav-actions">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handlePrevious}
              disabled={submitting}
            >
              Back to Questions
            </button>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleSubmit}
              disabled={submitting}
            >
              {submitting ? "Submitting..." : "Submit Assessment"}
            </button>
          </div>
        </section>
      )}
    </div>
  );
}
