export type ReviewStatus = 'pending' | 'in_progress' | 'completed' | 'failed';
export type IssueSeverity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type IssueCategory =
  | 'security'
  | 'performance'
  | 'bug'
  | 'style'
  | 'maintainability'
  | 'documentation'
  | 'testing'
  | 'best_practice';

export interface ReviewIssue {
  id: number;
  severity: IssueSeverity;
  category: IssueCategory;
  file_path: string | null;
  line_start: number | null;
  line_end: number | null;
  title: string;
  description: string;
  suggestion: string | null;
  code_snippet: string | null;
  created_at: string;
}

export interface Review {
  id: number;
  repo_owner: string;
  repo_name: string;
  pr_number: number;
  pr_title: string | null;
  pr_url: string;
  pr_author: string | null;
  status: ReviewStatus;
  overall_score: number | null;
  summary: string | null;
  files_analyzed: number;
  lines_reviewed: number;
  review_time_ms: number | null;
  created_at: string;
  completed_at: string | null;
  issue_count: number;
}

export interface ReviewDetail extends Review {
  base_branch: string | null;
  head_branch: string | null;
  key_findings: string[] | null;
  recommendations: string[] | null;
  issues: ReviewIssue[];
  error_message: string | null;
}

export interface ReviewListResponse {
  items: Review[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface SeverityCount {
  critical: number;
  high: number;
  medium: number;
  low: number;
  info: number;
}

export interface CategoryCount {
  security: number;
  performance: number;
  bug: number;
  style: number;
  maintainability: number;
  documentation: number;
  testing: number;
  best_practice: number;
}

export interface ReviewStats {
  total_reviews: number;
  completed_reviews: number;
  failed_reviews: number;
  average_score: number | null;
  total_issues_found: number;
  average_review_time_ms: number | null;
  issues_by_severity: SeverityCount;
  issues_by_category: CategoryCount;
}

export interface HealthResponse {
  status: string;
  version: string;
  database: string;
}

export interface ReviewCreateRequest {
  repo_url: string;
  pr_number?: number;
}
