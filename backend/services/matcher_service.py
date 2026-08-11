from pathlib import Path
import sys

# =========================================================
# Project Paths
# =========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[2]

ML_ENGINE_PATH = PROJECT_ROOT / "ML_Engine"


# =========================================================
# Add ML Engine to Python Path
# =========================================================

if str(ML_ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(ML_ENGINE_PATH))


# =========================================================
# Import Hybrid AI Engine
# =========================================================

from hybrid_matcher import recommend_users


# =========================================================
# Recommendation Service
# =========================================================

def get_recommendations(user_id: str):

    result = recommend_users(user_id)

    return result.to_dict(
        orient="records"
    )