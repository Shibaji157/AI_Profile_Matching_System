from pathlib import Path
import sys
import csv


# =========================================================
# Project Paths
# =========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[2]

ML_ENGINE_PATH = PROJECT_ROOT / "ML_Engine"

FEEDBACK_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "feedback.csv"
)


# =========================================================
# Add ML Engine to Python Path
# =========================================================

if str(ML_ENGINE_PATH) not in sys.path:

    sys.path.insert(
        0,
        str(ML_ENGINE_PATH)
    )


# =========================================================
# Import Hybrid AI Engine
# =========================================================

from hybrid_matcher import recommend_users


# =========================================================
# Load User Feedback
# =========================================================

def load_feedback():

    feedback = {}

    if not FEEDBACK_FILE.exists():

        return feedback


    try:

        with open(
            FEEDBACK_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)


            for row in reader:

                user_id = row.get("user_id", "").strip()

                matched_user_id = row.get(
                    "matched_user_id",
                    ""
                ).strip()

                action = row.get(
                    "action",
                    ""
                ).strip().lower()


                if not user_id or not matched_user_id:

                    continue


                key = (
                    user_id,
                    matched_user_id
                )


                feedback[key] = action


    except Exception as error:

        print(
            f"Feedback loading warning: {error}"
        )


    return feedback


# =========================================================
# Apply Feedback Personalization
# =========================================================

def apply_feedback(
    user_id,
    recommendations
):

    feedback = load_feedback()


    if recommendations is None:

        return recommendations


    recommendations = recommendations.copy()


    # -----------------------------------------------------
    # Apply feedback adjustments
    # -----------------------------------------------------

    for index, row in recommendations.iterrows():

        matched_user_id = str(
            row["user_id"]
        ).strip()


        key = (
            user_id,
            matched_user_id
        )


        action = feedback.get(key)


        if action == "accepted":

            recommendations.at[
                index,
                "score"
            ] = min(
                100,
                float(row["score"]) + 5
            )


        elif action == "rejected":

            recommendations.at[
                index,
                "score"
            ] = max(
                0,
                float(row["score"]) - 10
            )


    # -----------------------------------------------------
    # Re-rank after personalization
    # -----------------------------------------------------

    recommendations = recommendations.sort_values(
        by="score",
        ascending=False
    ).reset_index(drop=True)


    # -----------------------------------------------------
    # Round score
    # -----------------------------------------------------

    recommendations["score"] = (
        recommendations["score"]
        .astype(float)
        .round(2)
    )


    return recommendations


# =========================================================
# Main Recommendation Service
# =========================================================

def get_recommendations(user_id: str):


    # -----------------------------------------------------
    # Get original AI recommendations
    # -----------------------------------------------------

    result = recommend_users(user_id)


    # -----------------------------------------------------
    # Apply feedback-based personalization
    # -----------------------------------------------------

    result = apply_feedback(
        user_id,
        result
    )


    # -----------------------------------------------------
    # Convert to API response
    # -----------------------------------------------------

    return result.to_dict(
        orient="records"
    )