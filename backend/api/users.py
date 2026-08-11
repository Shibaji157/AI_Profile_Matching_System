from fastapi import APIRouter


# =========================================================
# Users Router
# =========================================================

router = APIRouter()


# =========================================================
# Users API
# =========================================================

@router.get("/")
def users_home():

    return {
        "message": "Users API is running"
    }