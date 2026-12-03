export type AnswerOption = "Yes" | "No" | "Not Sure";

export interface Section {
  id: string;
  title: string;
}

export interface Question {
  id: string;
  number: number;
  section_id: string;
  indicator: string;
  question: string;
  explanation: string;
  options: AnswerOption[];
}

export interface QuestionnaireResponse {
  sections: Section[];
  questions: Question[];
  total_questions: number;
}

export interface AssessmentRecord {
  id: string;
  created_at: string;
  responses: Record<string, AnswerOption>;
}
