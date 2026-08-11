import pandas as pd
import csv
from pathlib import Path

from similarity_engine import calculate_similarity
from mbti_engine import calculate_mbti_score


# =========================================================
# PROJECT PATHS
# =========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[1]

DATASET_PATH = PROJECT_ROOT / "dataset"

USERS_FILE = DATASET_PATH / "users.csv"
FEEDBACK_FILE = DATASET_PATH / "feedback.csv"


# =========================================================
# LOCATION SCORE
# =========================================================

def location_score(loc1, loc2):

    if str(loc1).strip().lower() == str(loc2).strip().lower():
        return 100.0

    return 50.0


# =========================================================
# FEEDBACK LEARNING
# =========================================================

def get_feedback_adjustment(target_user_id, matched_user_id):

    """
    Reads previous feedback and adjusts the recommendation score.

    Accepted  -> positive boost
    Rejected  -> negative penalty

    Adjustment is limited so feedback cannot completely
    override the AI compatibility score.
    """

    if not FEEDBACK_FILE.exists():
        return 0.0

    accepted_count = 0
    rejected_count = 0

    try:

        with open(
            FEEDBACK_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            for row in reader:

                if not row:
                    continue

                # Skip header
                if row[0].strip().lower() == "feedback_id":
                    continue

                # =================================================
                # Simple frontend feedback format
                #
                # U001,U015,accepted
                # =================================================

                if len(row) >= 3:

                    if (
                        row[0].strip().upper().startswith("U")
                        and
                        row[1].strip().upper().startswith("U")
                        and
                        row[2].strip().lower() in [
                            "accepted",
                            "rejected"
                        ]
                    ):

                        user_id = row[0].strip()
                        matched_id = row[1].strip()
                        action = row[2].strip().lower()

                        if (
                            user_id == str(target_user_id)
                            and
                            matched_id == str(matched_user_id)
                        ):

                            if action == "accepted":
                                accepted_count += 1

                            elif action == "rejected":
                                rejected_count += 1

                        continue

                # =================================================
                # Generated dataset feedback format
                #
                # feedback_id,user_id,matched_user_id,
                # similarity_score,mbti_score,
                # location_score,action,timestamp
                # =================================================

                if len(row) >= 7:

                    user_id = row[1].strip()
                    matched_id = row[2].strip()
                    action = row[6].strip().lower()

                    if (
                        user_id == str(target_user_id)
                        and
                        matched_id == str(matched_user_id)
                    ):

                        if action == "accepted":
                            accepted_count += 1

                        elif action == "rejected":
                            rejected_count += 1

    except Exception as error:

        print(
            "Warning: Could not read feedback file:",
            error
        )

        return 0.0


    # =========================================================
    # CONTROLLED FEEDBACK ADJUSTMENT
    # =========================================================

    adjustment = (
        accepted_count * 3
        -
        rejected_count * 4
    )

    # Keep feedback influence controlled.

    adjustment = max(
        -10.0,
        min(10.0, adjustment)
    )

    return adjustment


# =========================================================
# SCORE CALCULATION
# =========================================================

def calculate_score_breakdown(user1, user2):

    """
    Calculates all individual compatibility components.

    NLP       = 55%
    MBTI      = 30%
    Location  = 15%
    """

    # ---------------------------------------------------------
    # NLP / Profile Similarity
    # ---------------------------------------------------------

    nlp_score = calculate_similarity(
        user1["profile_text"],
        user2["profile_text"]
    )

    nlp_score = float(nlp_score)


    # ---------------------------------------------------------
    # MBTI Compatibility
    # ---------------------------------------------------------

    mbti_score = calculate_mbti_score(
        user1["mbti"],
        user2["mbti"]
    )

    mbti_score = float(mbti_score)


    # ---------------------------------------------------------
    # Location Compatibility
    # ---------------------------------------------------------

    loc_score = location_score(
        user1["location"],
        user2["location"]
    )


    # ---------------------------------------------------------
    # Hybrid AI Score
    # ---------------------------------------------------------

    base_score = (

        0.55 * nlp_score

        +

        0.30 * mbti_score

        +

        0.15 * loc_score

    )


    return {

        "nlp_score": round(
            nlp_score,
            2
        ),

        "mbti_score": round(
            mbti_score,
            2
        ),

        "location_score": round(
            loc_score,
            2
        ),

        "base_score": round(
            base_score,
            2
        )

    }


# =========================================================
# RECOMMENDATION ENGINE
# =========================================================

def recommend_users(target_user_id):

    # ---------------------------------------------------------
    # Load users
    # ---------------------------------------------------------

    users = pd.read_csv(
        USERS_FILE
    )


    # ---------------------------------------------------------
    # Create combined profile text
    # ---------------------------------------------------------

    users["profile_text"] = (

        users["profession"].fillna("").astype(str)

        + " "

        + users["career_goal"].fillna("").astype(str)

        + " "

        + users["skills"].fillna("").astype(str)

        + " "

        + users["professional_summary"].fillna("").astype(str)

        + " "

        + users["about_me"].fillna("").astype(str)

    )


    # ---------------------------------------------------------
    # Validate target user
    # ---------------------------------------------------------

    matching_users = users[
        users["user_id"].astype(str)
        ==
        str(target_user_id)
    ]


    if matching_users.empty:

        raise ValueError(
            f"User {target_user_id} was not found."
        )


    target = matching_users.iloc[0]

    recommendations = []


    # =========================================================
    # CALCULATE RECOMMENDATIONS
    # =========================================================

    for _, user in users.iterrows():

        # Don't recommend the same user.

        if str(user["user_id"]) == str(target_user_id):
            continue


        # -----------------------------------------------------
        # AI SCORE BREAKDOWN
        # -----------------------------------------------------

        breakdown = calculate_score_breakdown(
            target,
            user
        )


        nlp_score = breakdown["nlp_score"]

        mbti_score = breakdown["mbti_score"]

        loc_score = breakdown["location_score"]

        base_score = breakdown["base_score"]


        # -----------------------------------------------------
        # FEEDBACK ADJUSTMENT
        # -----------------------------------------------------

        feedback_adjustment = get_feedback_adjustment(
            target_user_id,
            str(user["user_id"])
        )


        # -----------------------------------------------------
        # FINAL PERSONALIZED SCORE
        # -----------------------------------------------------

        final_score = (
            base_score
            +
            feedback_adjustment
        )


        # Keep score between 0 and 100.

        final_score = max(
            0.0,
            min(
                100.0,
                final_score
            )
        )


        final_score = round(
            final_score,
            2
        )


        # -----------------------------------------------------
        # AI EXPLANATION
        # -----------------------------------------------------

        if feedback_adjustment > 0:

            reason = (
                "AI increased this profile's ranking because "
                "previous feedback showed positive interest "
                "in this match."
            )

            factors = [
                "Previous positive feedback",
                "AI profile similarity",
                "Compatible professional background"
            ]


        elif feedback_adjustment < 0:

            reason = (
                "AI adjusted this profile's ranking based on "
                "previous negative feedback while still "
                "considering profile compatibility."
            )

            factors = [
                "Previous negative feedback",
                "AI profile similarity",
                "Professional compatibility"
            ]


        else:

            reason = (
                "AI selected this profile because of strong "
                "similarity in professional background and skills."
            )

            factors = [
                "Similar AI/ML domain",
                "Related professional expertise",
                "High profile compatibility score"
            ]


        # -----------------------------------------------------
        # RECOMMENDATION OBJECT
        # -----------------------------------------------------

        recommendations.append({

            "user_id": str(
                user["user_id"]
            ),

            "name": str(
                user["name"]
            ),

            "profession": str(
                user["profession"]
            ),

            "score": final_score,

            "score_breakdown": {

                "nlp_similarity": nlp_score,

                "mbti_compatibility": mbti_score,

                "location_compatibility": loc_score,

                "base_ai_score": base_score,

                "feedback_adjustment": feedback_adjustment,

                "final_score": final_score

            },

            "explanation": {

                "reason": reason,

                "factors": factors,

                "confidence": round(
                    min(
                        100.0,
                        max(
                            0.0,
                            final_score
                        )
                    ),
                    2
                )

            }

        })


    # =========================================================
    # SORT RESULTS
    # =========================================================

    result = pd.DataFrame(
        recommendations
    )


    result = result.sort_values(
        by="score",
        ascending=False
    )


    # Return top 5.

    return result.head(5)


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    result = recommend_users(
        "U001"
    )

    print(
        result.to_string(
            index=False
        )
    )