from fastapi import APIRouter
from app.api.v1 import reviews, health

router = APIRouter()

router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
router.include_router(health.router, tags=["health"])
