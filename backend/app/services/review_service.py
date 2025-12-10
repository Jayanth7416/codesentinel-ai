import time
from datetime import datetime
from typing import Optional, List, Tuple
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.review import Review, ReviewIssue, ReviewStatus, IssueSeverity, IssueCategory
from app.services.github_service import GitHubService
from app.services.ai_service import AIService, AIAnalysisResult
from app.schemas.review import (
    ReviewCreate,
    ReviewResponse,
    ReviewDetailResponse,
    ReviewIssueResponse,
    ReviewListResponse,
    ReviewStatsResponse,
    SeverityCount,
    CategoryCount,
)


class ReviewService:
    """Service for orchestrating code reviews."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.github = GitHubService()
        self.ai = AIService()

    async def create_review(self, review_data: ReviewCreate) -> Review:
        """Create and execute a new code review."""
        start_time = time.time()

        # Parse URL
        owner, repo, pr_number = self.github.parse_url(
            review_data.repo_url, review_data.pr_number
        )

        # Create initial review record
        review = Review(
            repo_owner=owner,
            repo_name=repo,
            pr_number=pr_number,
            pr_url=f"https://github.com/{owner}/{repo}/pull/{pr_number}",
            status=ReviewStatus.IN_PROGRESS,
        )
        self.db.add(review)
        await self.db.commit()
        await self.db.refresh(review)

        try:
            # Fetch PR data
            metadata = await self.github.get_pr_metadata(owner, repo, pr_number)
            diff = await self.github.get_pr_diff(owner, repo, pr_number)

            # Update review with PR metadata
            review.pr_title = metadata.title
            review.pr_author = metadata.author
            review.base_branch = metadata.base_branch
            review.head_branch = metadata.head_branch
            review.files_analyzed = diff.files_changed
            review.lines_reviewed = diff.additions + diff.deletions

            # Truncate diff if necessary
            truncated_diff = self.github.truncate_diff(diff.content)
            diff.content = truncated_diff

            # Run AI analysis
            analysis = await self.ai.analyze_pr(metadata, diff)

            # Update review with results
            review.status = ReviewStatus.COMPLETED
            review.summary = analysis.summary
            review.overall_score = analysis.overall_score
            review.key_findings = analysis.key_findings
            review.recommendations = analysis.recommendations
            review.issues_found = [
                {
                    "severity": issue.severity,
                    "category": issue.category,
                    "title": issue.title,
                }
                for issue in analysis.issues
            ]

            # Create issue records
            for issue in analysis.issues:
                review_issue = ReviewIssue(
                    review_id=review.id,
                    severity=IssueSeverity(issue.severity),
                    category=IssueCategory(issue.category),
                    file_path=issue.file_path,
                    line_start=issue.line_start,
                    line_end=issue.line_end,
                    title=issue.title,
                    description=issue.description,
                    suggestion=issue.suggestion,
                    code_snippet=issue.code_snippet,
                )
                self.db.add(review_issue)

            review.completed_at = datetime.utcnow()
            review.review_time_ms = int((time.time() - start_time) * 1000)

        except Exception as e:
            review.status = ReviewStatus.FAILED
            review.error_message = str(e)
            review.completed_at = datetime.utcnow()
            review.review_time_ms = int((time.time() - start_time) * 1000)

        await self.db.commit()
        await self.db.refresh(review)
        return review

    async def get_review(self, review_id: int) -> Optional[Review]:
        """Get a single review by ID with issues."""
        result = await self.db.execute(
            select(Review)
            .options(selectinload(Review.issues))
            .where(Review.id == review_id)
        )
        return result.scalar_one_or_none()

    async def list_reviews(
        self, page: int = 1, page_size: int = 10, status: Optional[str] = None
    ) -> Tuple[List[Review], int]:
        """List reviews with pagination."""
        query = select(Review).options(selectinload(Review.issues))

        if status:
            query = query.where(Review.status == ReviewStatus(status))

        # Get total count
        count_query = select(func.count(Review.id))
        if status:
            count_query = count_query.where(Review.status == ReviewStatus(status))
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # Get paginated results
        query = query.order_by(desc(Review.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        reviews = result.scalars().all()

        return list(reviews), total

    async def get_stats(self) -> ReviewStatsResponse:
        """Get aggregate review statistics."""
        # Total reviews
        total_result = await self.db.execute(select(func.count(Review.id)))
        total_reviews = total_result.scalar() or 0

        # Completed reviews
        completed_result = await self.db.execute(
            select(func.count(Review.id)).where(Review.status == ReviewStatus.COMPLETED)
        )
        completed_reviews = completed_result.scalar() or 0

        # Failed reviews
        failed_result = await self.db.execute(
            select(func.count(Review.id)).where(Review.status == ReviewStatus.FAILED)
        )
        failed_reviews = failed_result.scalar() or 0

        # Average score
        avg_score_result = await self.db.execute(
            select(func.avg(Review.overall_score)).where(
                Review.status == ReviewStatus.COMPLETED
            )
        )
        average_score = avg_score_result.scalar()

        # Average review time
        avg_time_result = await self.db.execute(
            select(func.avg(Review.review_time_ms)).where(
                Review.status == ReviewStatus.COMPLETED
            )
        )
        average_review_time_ms = avg_time_result.scalar()

        # Total issues
        total_issues_result = await self.db.execute(select(func.count(ReviewIssue.id)))
        total_issues_found = total_issues_result.scalar() or 0

        # Issues by severity
        severity_counts = SeverityCount()
        for severity in IssueSeverity:
            count_result = await self.db.execute(
                select(func.count(ReviewIssue.id)).where(
                    ReviewIssue.severity == severity
                )
            )
            setattr(severity_counts, severity.value, count_result.scalar() or 0)

        # Issues by category
        category_counts = CategoryCount()
        for category in IssueCategory:
            count_result = await self.db.execute(
                select(func.count(ReviewIssue.id)).where(
                    ReviewIssue.category == category
                )
            )
            setattr(category_counts, category.value, count_result.scalar() or 0)

        return ReviewStatsResponse(
            total_reviews=total_reviews,
            completed_reviews=completed_reviews,
            failed_reviews=failed_reviews,
            average_score=round(average_score, 1) if average_score else None,
            total_issues_found=total_issues_found,
            average_review_time_ms=round(average_review_time_ms, 0) if average_review_time_ms else None,
            issues_by_severity=severity_counts,
            issues_by_category=category_counts,
        )

    def to_response(self, review: Review) -> ReviewResponse:
        """Convert Review model to response schema."""
        return ReviewResponse(
            id=review.id,
            repo_owner=review.repo_owner,
            repo_name=review.repo_name,
            pr_number=review.pr_number,
            pr_title=review.pr_title,
            pr_url=review.pr_url,
            pr_author=review.pr_author,
            status=review.status.value,
            overall_score=review.overall_score,
            summary=review.summary,
            files_analyzed=review.files_analyzed,
            lines_reviewed=review.lines_reviewed,
            review_time_ms=review.review_time_ms,
            created_at=review.created_at,
            completed_at=review.completed_at,
            issue_count=len(review.issues) if review.issues else 0,
        )

    def to_detail_response(self, review: Review) -> ReviewDetailResponse:
        """Convert Review model to detailed response schema."""
        issues = [
            ReviewIssueResponse(
                id=issue.id,
                severity=issue.severity.value,
                category=issue.category.value,
                file_path=issue.file_path,
                line_start=issue.line_start,
                line_end=issue.line_end,
                title=issue.title,
                description=issue.description,
                suggestion=issue.suggestion,
                code_snippet=issue.code_snippet,
                created_at=issue.created_at,
            )
            for issue in (review.issues or [])
        ]

        return ReviewDetailResponse(
            id=review.id,
            repo_owner=review.repo_owner,
            repo_name=review.repo_name,
            pr_number=review.pr_number,
            pr_title=review.pr_title,
            pr_url=review.pr_url,
            pr_author=review.pr_author,
            base_branch=review.base_branch,
            head_branch=review.head_branch,
            status=review.status.value,
            overall_score=review.overall_score,
            summary=review.summary,
            key_findings=review.key_findings,
            recommendations=review.recommendations,
            files_analyzed=review.files_analyzed,
            lines_reviewed=review.lines_reviewed,
            review_time_ms=review.review_time_ms,
            created_at=review.created_at,
            completed_at=review.completed_at,
            issue_count=len(issues),
            issues=issues,
            error_message=review.error_message,
        )
