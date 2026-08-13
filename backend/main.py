from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.users import router as users_router
from backend.api.recommendation import router as recommendation_router
from backend.api.feedback import router as feedback_router


# =========================================================
# FastAPI Application
# =========================================================

app = FastAPI(
    title="AI Profile Matching System",
    description="AI-powered profile compatibility recommendation platform",
    version="1.0.0"
)


# =========================================================
# CORS CONFIGURATION
# =========================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:5176",

        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://127.0.0.1:5176",
        "https://ai-profile-matching-system.vercel.app",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# =========================================================
# API ROUTERS
# =========================================================

app.include_router(
    users_router,
    prefix="/users",
    tags=["Users"]
)


app.include_router(
    recommendation_router,
    prefix="/recommendation",
    tags=["Recommendation"]
)


app.include_router(
    feedback_router,
    prefix="/feedback",
    tags=["Feedback"]
)


# =========================================================
# ROOT ENDPOINT
# =========================================================

@app.get("/")
def home():

    return {
        "message": "AI Profile Matching API Running"
    }