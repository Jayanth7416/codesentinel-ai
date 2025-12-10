from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
import re


class ReviewCreate(BaseModel):
    """Schema for creating a new review."""
    repo_url: str = Field(..., description="GitHub repository URL or PR URL")
    pr_number: Optional[int] = Field(None, description="PR number (optional if included in URL)")

    @field_validator("repo_url")
    @classmethod
    def validate_repo_url(cls, v: str) -> str:
        """Validate and normalize GitHub URL."""
        v = v.strip()
        patterns = [
            r"^https?://github\.com/([^/]+)/([^/]+)/?$",
            r"^https?://github\.com/([^/]+)/([^/]+)/pull/(\d+)/?$",
            r"^([^/]+)/([^/]+)$",
        ]
        for pattern in patterns:
            if re.match(pattern, v):
                return v
        raise ValueError("Invalid GitHub URL format. Expected: owner/repo, https://github.com/owner/repo, or https://github.com/owner/repo/pull/123")


class ReviewIssueResponse(BaseModel):
    """Schema for a single review issue."""
    id: int
    severity: str
    category: str
    file_path: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    title: str
    description: str
    suggestion: Optional[str] = None
    code_snippet: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReviewResponse(BaseModel):
    """Schema for review list item."""
    id: int
    repo_owner: str
    repo_name: str
    pr_number: int
    pr_title: Optional[str] = None
    pr_url: str
    pr_author: Optional[str] = None
    status: str
    overall_score: Optional[int] = None
    summary: Optional[str] = None
    files_analyzed: int = 0
    lines_reviewed: int = 0
    review_time_ms: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    issue_count: int = 0

    class Config:
        from_attributes = True


class ReviewDetailResponse(ReviewResponse):
    """Schema for detailed review response."""
    base_branch: Optional[str] = None
    head_branch: Optional[str] = None
    key_findings: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    issues: List[ReviewIssueResponse] = []
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class ReviewListResponse(BaseModel):
    """Schema for paginated review list."""
    items: List[ReviewResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class SeverityCount(BaseModel):
    """Count of issues by severity."""
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    info: int = 0


class CategoryCount(BaseModel):
    """Count of issues by category."""
    security: int = 0
    performance: int = 0
    bug: int = 0
    style: int = 0
    maintainability: int = 0
    documentation: int = 0
    testing: int = 0
    best_practice: int = 0


class ReviewStatsResponse(BaseModel):
    """Schema for aggregate review statistics."""
    total_reviews: int = 0
    completed_reviews: int = 0
    failed_reviews: int = 0
    average_score: Optional[float] = None
    total_issues_found: int = 0
    average_review_time_ms: Optional[float] = None
    issues_by_severity: SeverityCount = SeverityCount()
    issues_by_category: CategoryCount = CategoryCount()


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str = "healthy"
    version: str = "1.0.0"
    database: str = "connected"
