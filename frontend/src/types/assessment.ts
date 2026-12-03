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

export type RiskLevel = "LOW" | "MODERATE" | "HIGH" | "CRITICAL";

export type PriorityLevel = "Critical" | "High" | "Medium" | "Low";

export interface IndicatorContribution {
  question_id: string;
  normalized_answer: string;
  awarded_risk_points: number;
  maximum_risk_points: number;
  explanation: string;
}

export interface ScoringResponse {
  assessment_id: string | null;
  overall_score: number;
  risk_level: RiskLevel;
  category_scores: Record<string, number>;
  category_weights: Record<string, number>;
  indicator_contributions: IndicatorContribution[];
  unknown_answer_count: number;
  total_questions: number;
  explanation: string;
}

export interface RecommendationItem {
  recommendation_id: string;
  question_id: string;
  category: string;
  title: string;
  explanation: string;
  priority: PriorityLevel;
  actions: string[];
  checklist_item_id: string;
}

export interface ChecklistItem {
  id: string;
  question_id: string;
  category: string;
  priority: PriorityLevel;
  action: string;
}

export interface RecommendationsResponse {
  assessment_id: string | null;
  overall_score: number;
  risk_level: RiskLevel;
  total_recommendations: number;
  recommendations: RecommendationItem[];
  checklist: ChecklistItem[];
}

export const CATEGORY_LABELS: Record<string, string> = {
  profile_visibility: "Profile Visibility",
  personal_information_exposure: "Personal Information Exposure",
  contact_location_exposure: "Contact & Location Exposure",
  social_interaction_controls: "Social Interaction Controls",
  third_party_access: "Third-Party Access",
  authentication_security: "Authentication Security",
  suspicious_activity_awareness: "Suspicious Activity Awareness",
  historical_content_exposure: "Historical Content Exposure",
};

export interface CommonWeakness {
  question_id: string;
  indicator: string;
  affected_percentage: number;
}

export interface SyntheticAnalyticsResponse {
  data_label: string;
  disclaimer: string;
  simulated_assessment_count: number;
  simulated_average_score: number;
  risk_level_distribution: Record<string, number>;
  category_average_scores: Record<string, number>;
  common_weaknesses: CommonWeakness[];
}
