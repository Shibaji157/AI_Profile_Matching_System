from fastapi import APIRouter
from services.matcher_service import get_recommendations


router = APIRouter()


# =========================================================
# Recommendation Endpoint
# =========================================================

@router.get("/{user_id}")
def recommendation(user_id: str):

    return get_recommendations(user_id)