from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.schemas.review import (
    ReviewCreate,
    ReviewResponse,
    ReviewDetailResponse,
    ReviewListResponse,
    ReviewStatsResponse,
)
from app.services.review_service import ReviewService

router = APIRouter()


@router.post("", response_model=ReviewDetailResponse, status_code=201)
async def create_review(
    review_data: ReviewCreate,
    db: AsyncSession = Depends(get_db),
) -> ReviewDetailResponse:
    """
    Create a new code review for a GitHub Pull Request.

    Accepts a GitHub PR URL and triggers AI-powered code analysis.
    """
    service = ReviewService(db)
    try:
        review = await service.create_review(review_data)
        return service.to_detail_response(review)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("", response_model=ReviewListResponse)
async def list_reviews(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    db: AsyncSession = Depends(get_db),
) -> ReviewListResponse:
    """
    List all code reviews with pagination.

    Optionally filter by status (pending, in_progress, completed, failed).
    """
    service = ReviewService(db)
    reviews, total = await service.list_reviews(page, page_size, status)

    total_pages = (total + page_size - 1) // page_size

    return ReviewListResponse(
        items=[service.to_response(r) for r in reviews],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/stats", response_model=ReviewStatsResponse)
async def get_stats(
    db: AsyncSession = Depends(get_db),
) -> ReviewStatsResponse:
    """
    Get aggregate statistics for all reviews.

    Returns counts, averages, and breakdowns by severity/category.
    """
    service = ReviewService(db)
    return await service.get_stats()


@router.get("/{review_id}", response_model=ReviewDetailResponse)
async def get_review(
    review_id: int,
    db: AsyncSession = Depends(get_db),
) -> ReviewDetailResponse:
    """
    Get detailed information about a specific review.

    Includes all issues found during the review.
    """
    service = ReviewService(db)
    review = await service.get_review(review_id)

    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    return service.to_detail_response(review)
