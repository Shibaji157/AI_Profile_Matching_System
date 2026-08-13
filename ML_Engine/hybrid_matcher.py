import pandas as pd
import joblib

from pathlib import Path

from ML_Engine.similarity_engine import (
    calculate_batch_similarity
)

from ML_Engine.mbti_engine import (
    calculate_mbti_score
)


# =========================================================
# PROJECT PATHS
# =========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[1]

DATASET_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "users.csv"
)

FEEDBACK_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "feedback.csv"
)

FEEDBACK_MODEL_FILE = (
    CURRENT_FILE.parent
    / "model_storage"
    / "feedback_model.pkl"
)


# =========================================================
# LOAD DATASET
# =========================================================

users = pd.read_csv(
    DATASET_FILE
)

users["user_id"] = (
    users["user_id"]
    .astype(str)
    .str.strip()
)


# =========================================================
# LOAD FEEDBACK MODEL
# =========================================================

feedback_model = None

if FEEDBACK_MODEL_FILE.exists():

    try:

        feedback_model = joblib.load(
            FEEDBACK_MODEL_FILE
        )

        print(
            "Feedback learning model loaded successfully."
        )

    except Exception as error:

        print(
            "Warning: Could not load feedback model:",
            error
        )

else:

    print(
        "Warning: Feedback model not found."
    )


# =========================================================
# SAFE VALUE HELPER
# =========================================================

def safe_value(
    row,
    column
):

    if column not in row.index:

        return ""

    value = row[column]

    if pd.isna(value):

        return ""

    return str(value).strip()


# =========================================================
# CREATE PROFILE TEXT
# =========================================================

def build_profile_text(
    row
):

    fields = [

        "name",
        "profession",
        "skills",
        "bio",
        "description",
        "interests",
        "education",
        "experience"

    ]

    parts = []

    for field in fields:

        if field in row.index:

            value = row[field]

            if pd.notna(value):

                value = str(
                    value
                ).strip()

                if value:

                    parts.append(
                        f"{field}: {value}"
                    )

    # -----------------------------------------------------
    # Fallback
    # -----------------------------------------------------

    if not parts:

        for column in row.index:

            if column in [

                "user_id",
                "mbti",
                "personality",
                "location"

            ]:

                continue

            value = row[column]

            if pd.notna(value):

                value = str(
                    value
                ).strip()

                if value:

                    parts.append(
                        value
                    )

    return " | ".join(
        parts
    )


# =========================================================
# LOAD USER
# =========================================================

def get_user(
    user_id
):

    user = users[
        users["user_id"]
        == str(user_id).strip()
    ]

    if user.empty:

        return None

    return user.iloc[0]


# =========================================================
# FEEDBACK HISTORY
# =========================================================

def get_feedback_for_user(
    user_id
):

    if not FEEDBACK_FILE.exists():

        return pd.DataFrame()

    try:

        feedback = pd.read_csv(
            FEEDBACK_FILE
        )

    except Exception:

        return pd.DataFrame()

    if "user_id" not in feedback.columns:

        return pd.DataFrame()

    feedback["user_id"] = (
        feedback["user_id"]
        .astype(str)
        .str.strip()
    )

    return feedback[
        feedback["user_id"]
        == str(user_id).strip()
    ]


# =========================================================
# FEEDBACK-BASED ADJUSTMENT
# =========================================================

def calculate_feedback_adjustment(
    user_id,
    matched_user_id
):

    feedback = get_feedback_for_user(
        user_id
    )

    if feedback.empty:

        return 0.0

    if "matched_user_id" not in feedback.columns:

        return 0.0

    if "action" not in feedback.columns:

        return 0.0

    feedback["matched_user_id"] = (
        feedback["matched_user_id"]
        .astype(str)
        .str.strip()
    )

    match_feedback = feedback[
        feedback["matched_user_id"]
        == str(matched_user_id).strip()
    ]

    if match_feedback.empty:

        return 0.0

    accepted = (
        match_feedback["action"]
        .astype(str)
        .str.lower()
        .eq("accepted")
        .sum()
    )

    rejected = (
        match_feedback["action"]
        .astype(str)
        .str.lower()
        .eq("rejected")
        .sum()
    )

    total = accepted + rejected

    if total == 0:

        return 0.0

    feedback_ratio = (
        (accepted - rejected)
        / total
    )

    adjustment = (
        feedback_ratio * 10
    )

    return round(
        adjustment,
        2
    )


# =========================================================
# ML FEEDBACK PROBABILITY
# =========================================================

def predict_feedback_probability(
    similarity_score,
    mbti_score,
    location_score
):

    if feedback_model is None:

        return 0.5

    try:

        features = pd.DataFrame(

            [[
                float(similarity_score),
                float(mbti_score),
                float(location_score)
            ]],

            columns=[

                "similarity_score",
                "mbti_score",
                "location_score"

            ]

        )

        probability = (
            feedback_model
            .predict_proba(features)[0][1]
        )

        return float(
            probability
        )

    except Exception as error:

        print(
            "Feedback prediction error:",
            error
        )

        return 0.5


# =========================================================
# DYNAMIC WEIGHTS
# =========================================================

def calculate_dynamic_weights(
    user_id
):

    feedback = get_feedback_for_user(
        user_id
    )

    default_weights = {

        "nlp": 0.55,

        "mbti": 0.30,

        "location": 0.15

    }

    if feedback.empty:

        return default_weights

    if "action" not in feedback.columns:

        return default_weights

    accepted = (
        feedback["action"]
        .astype(str)
        .str.lower()
        .eq("accepted")
        .sum()
    )

    rejected = (
        feedback["action"]
        .astype(str)
        .str.lower()
        .eq("rejected")
        .sum()
    )

    total = accepted + rejected

    if total < 5:

        return default_weights

    acceptance_rate = (
        accepted / total
    )

    nlp_weight = (
        0.50
        + (
            acceptance_rate
            * 0.15
        )
    )

    mbti_weight = (
        0.30
        + (
            (1 - acceptance_rate)
            * 0.10
        )
    )

    location_weight = (
        1
        - nlp_weight
        - mbti_weight
    )

    nlp_weight = max(
        0.40,
        min(
            0.70,
            nlp_weight
        )
    )

    mbti_weight = max(
        0.20,
        min(
            0.40,
            mbti_weight
        )
    )

    location_weight = max(
        0.05,
        min(
            0.25,
            location_weight
        )
    )

    total_weight = (
        nlp_weight
        + mbti_weight
        + location_weight
    )

    nlp_weight /= total_weight

    mbti_weight /= total_weight

    location_weight /= total_weight

    return {

        "nlp": round(
            nlp_weight,
            4
        ),

        "mbti": round(
            mbti_weight,
            4
        ),

        "location": round(
            location_weight,
            4
        )

    }


# =========================================================
# RECOMMEND USERS
# =========================================================

def recommend_users(
    user_id,
    top_n=5
):

    # =====================================================
    # LOAD TARGET USER
    # =====================================================

    target_user = get_user(
        user_id
    )

    if target_user is None:

        raise ValueError(
            f"User {user_id} not found"
        )

    # =====================================================
    # DYNAMIC WEIGHTS
    # =====================================================

    weights = calculate_dynamic_weights(
        user_id
    )

    print(
        "\nDynamic weights for",
        user_id,
        ":",
        weights
    )

    # =====================================================
    # TARGET PROFILE
    # =====================================================

    target_profile_text = (
        build_profile_text(
            target_user
        )
    )

    # =====================================================
    # BUILD CANDIDATE LIST
    # =====================================================

    candidates = []

    candidate_profiles = []

    for _, candidate in users.iterrows():

        candidate_id = str(
            candidate["user_id"]
        ).strip()

        # -------------------------------------------------
        # Skip target user
        # -------------------------------------------------

        if (
            candidate_id
            == str(user_id).strip()
        ):

            continue

        candidates.append(
            candidate
        )

        candidate_profiles.append(
            build_profile_text(
                candidate
            )
        )

    # =====================================================
    # BATCH NLP SIMILARITY
    # =====================================================

    print(
        f"Generating embeddings for "
        f"{len(candidate_profiles)} candidates..."
    )

    try:

        nlp_scores = (
            calculate_batch_similarity(

                target_profile_text,

                candidate_profiles

            )
        )

    except Exception as error:

        print(
            "Batch similarity error:",
            error
        )

        # -------------------------------------------------
        # Safe fallback
        # -------------------------------------------------

        nlp_scores = [
            0.0
            for _ in candidates
        ]

    print(
        "Embedding calculation completed."
    )

    # =====================================================
    # PROCESS CANDIDATES
    # =====================================================

    recommendations = []

    for index, candidate in enumerate(
        candidates
    ):

        candidate_id = str(
            candidate["user_id"]
        ).strip()

        # =================================================
        # NLP SCORE
        # =================================================

        try:

            nlp_similarity = float(
                nlp_scores[index]
            )

        except Exception:

            nlp_similarity = 0.0

        # =================================================
        # MBTI
        # =================================================

        target_mbti = safe_value(
            target_user,
            "mbti"
        )

        candidate_mbti = safe_value(
            candidate,
            "mbti"
        )

        try:

            mbti_score = (
                calculate_mbti_score(

                    target_mbti,

                    candidate_mbti

                )
            )

        except Exception as error:

            print(
                "MBTI error for",
                candidate_id,
                ":",
                error
            )

            mbti_score = 0.0

        mbti_score = float(
            mbti_score
        )

        # =================================================
        # LOCATION
        # =================================================

        target_location = (
            safe_value(
                target_user,
                "location"
            )
            .lower()
        )

        candidate_location = (
            safe_value(
                candidate,
                "location"
            )
            .lower()
        )

        if (

            target_location
            and candidate_location
            and target_location
            == candidate_location

        ):

            location_score = 100.0

        else:

            location_score = 50.0

        # =================================================
        # BASE AI SCORE
        # =================================================

        base_ai_score = (

            (
                nlp_similarity
                * weights["nlp"]
            )

            +

            (
                mbti_score
                * weights["mbti"]
            )

            +

            (
                location_score
                * weights["location"]
            )

        )

        base_ai_score = round(
            base_ai_score,
            2
        )

        # =================================================
        # FEEDBACK PROBABILITY
        # =================================================

        feedback_probability = (
            predict_feedback_probability(

                nlp_similarity,

                mbti_score,

                location_score

            )
        )

        # =================================================
        # ML FEEDBACK ADJUSTMENT
        # =================================================

        ml_adjustment = (

            feedback_probability
            - 0.5

        ) * 10

        ml_adjustment = round(
            ml_adjustment,
            2
        )

        # =================================================
        # HISTORICAL FEEDBACK
        # =================================================

        historical_adjustment = (
            calculate_feedback_adjustment(

                user_id,

                candidate_id

            )
        )

        # =================================================
        # TOTAL FEEDBACK
        # =================================================

        feedback_adjustment = round(

            ml_adjustment
            + historical_adjustment,

            2

        )

        # =================================================
        # FINAL SCORE
        # =================================================

        final_score = (

            base_ai_score
            + feedback_adjustment

        )

        final_score = max(
            0,
            min(
                100,
                final_score
            )
        )

        final_score = round(
            final_score,
            2
        )

        # =================================================
        # EXPLANATION
        # =================================================

        factors = [

            "AI profile similarity",

            "Compatible professional background"

        ]

        if feedback_adjustment > 0:

            factors.insert(

                0,

                "Positive feedback learning"

            )

        elif feedback_adjustment < 0:

            factors.insert(

                0,

                "Feedback-based ranking adjustment"

            )

        if mbti_score >= 70:

            factors.append(

                "Strong personality compatibility"

            )

        if location_score >= 100:

            factors.append(

                "Same location"

            )

        if historical_adjustment > 0:

            reason = (

                "AI increased this profile's "
                "ranking because previous feedback "
                "showed positive interest in this match."

            )

        elif historical_adjustment < 0:

            reason = (

                "AI adjusted this profile's ranking "
                "based on previous feedback for this match."

            )

        elif feedback_probability >= 0.55:

            reason = (

                "AI feedback learning predicts a "
                "positive interaction with this profile."

            )

        else:

            reason = (

                "AI selected this profile because "
                "of similarity in professional "
                "background and skills."

            )

        # =================================================
        # RESULT
        # =================================================

        recommendations.append({

            "user_id":
                candidate_id,

            "name":
                safe_value(
                    candidate,
                    "name"
                ),

            "profession":
                safe_value(
                    candidate,
                    "profession"
                ),

            "score":
                final_score,

            "score_breakdown": {

                "nlp_similarity":
                    round(
                        nlp_similarity,
                        2
                    ),

                "mbti_compatibility":
                    round(
                        mbti_score,
                        2
                    ),

                "location_compatibility":
                    round(
                        location_score,
                        2
                    ),

                "base_ai_score":
                    base_ai_score,

                "feedback_probability":
                    round(
                        feedback_probability * 100,
                        2
                    ),

                "ml_feedback_adjustment":
                    ml_adjustment,

                "historical_feedback_adjustment":
                    historical_adjustment,

                "feedback_adjustment":
                    feedback_adjustment,

                "final_score":
                    final_score

            },

            "dynamic_weights": {

                "nlp_weight":
                    weights["nlp"],

                "mbti_weight":
                    weights["mbti"],

                "location_weight":
                    weights["location"]

            },

            "explanation": {

                "reason":
                    reason,

                "factors":
                    factors,

                "confidence":
                    final_score

            }

        })

    # =====================================================
    # SORT
    # =====================================================

    recommendations = sorted(

        recommendations,

        key=lambda x: x["score"],

        reverse=True

    )

    # =====================================================
    # RETURN TOP N
    # =====================================================

    return recommendations[
        :top_n
    ]


# =========================================================
# DIRECT TEST
# =========================================================

if __name__ == "__main__":

    result = recommend_users(
        "U001"
    )

    for recommendation in result:

        print(
            recommendation
        )