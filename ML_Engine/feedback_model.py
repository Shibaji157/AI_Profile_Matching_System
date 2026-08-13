import pandas as pd
import joblib
from pathlib import Path
from sklearn.linear_model import LogisticRegression


# =========================================================
# PROJECT PATHS
# =========================================================

CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = CURRENT_FILE.parents[1]

FEEDBACK_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "feedback.csv"
)

MODEL_FILE = (
    CURRENT_FILE.parent
    / "model_storage"
    / "feedback_model.pkl"
)


# =========================================================
# LOAD FEEDBACK DATA
# =========================================================

def load_feedback():

    if not FEEDBACK_FILE.exists():

        raise FileNotFoundError(
            f"Feedback dataset not found: {FEEDBACK_FILE}"
        )

    return pd.read_csv(
        FEEDBACK_FILE
    )


# =========================================================
# PREPARE TRAINING DATA
# =========================================================

def prepare_training_data():

    df = load_feedback()


    # -----------------------------------------------------
    # Feature columns
    # -----------------------------------------------------

    feature_columns = [
        "similarity_score",
        "mbti_score",
        "location_score"
    ]


    # -----------------------------------------------------
    # Convert features to numeric
    # -----------------------------------------------------

    for column in feature_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )


    # -----------------------------------------------------
    # Clean action column
    # -----------------------------------------------------

    df["action"] = (
        df["action"]
        .astype(str)
        .str.strip()
        .str.lower()
    )


    # -----------------------------------------------------
    # Convert feedback into target values
    #
    # accepted = 1
    # rejected = 0
    # -----------------------------------------------------

    df["target"] = df["action"].map({

        "accepted": 1,

        "rejected": 0

    })


    # -----------------------------------------------------
    # Remove invalid / incomplete rows
    # -----------------------------------------------------

    df = df.dropna(
        subset=feature_columns + ["target"]
    )


    # -----------------------------------------------------
    # Create X and y
    # -----------------------------------------------------

    X = df[
        feature_columns
    ]

    y = df[
        "target"
    ].astype(int)


    return X, y


# =========================================================
# TRAIN FEEDBACK MODEL
# =========================================================

def train_feedback_model():

    print(
        "Loading feedback dataset..."
    )


    X, y = prepare_training_data()


    # -----------------------------------------------------
    # Validate dataset size
    # -----------------------------------------------------

    if len(X) < 10:

        raise ValueError(
            "Not enough valid feedback data "
            "to train the model."
        )


    # -----------------------------------------------------
    # Validate classes
    # -----------------------------------------------------

    if y.nunique() < 2:

        raise ValueError(
            "Feedback data must contain both "
            "accepted and rejected examples."
        )


    print(
        f"Training samples: {len(X)}"
    )

    print(
        f"Accepted samples: {(y == 1).sum()}"
    )

    print(
        f"Rejected samples: {(y == 0).sum()}"
    )


    # =====================================================
    # LOGISTIC REGRESSION MODEL
    # =====================================================

    model = LogisticRegression(
        max_iter=1000
    )


    model.fit(
        X,
        y
    )


    # =====================================================
    # CREATE MODEL DIRECTORY
    # =====================================================

    MODEL_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    # =====================================================
    # SAVE MODEL
    # =====================================================

    joblib.dump(
        model,
        MODEL_FILE
    )


    # =====================================================
    # DISPLAY MODEL INFORMATION
    # =====================================================

    print(
        "\nFeedback model trained successfully."
    )

    print(
        f"Model saved to:\n{MODEL_FILE}"
    )


    print(
        "\nModel coefficients:"
    )

    for feature, coefficient in zip(
        X.columns,
        model.coef_[0]
    ):

        print(
            f"  {feature}: {coefficient:.6f}"
        )


    print(
        f"\nModel intercept: "
        f"{model.intercept_[0]:.6f}"
    )


    return model


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    train_feedback_model()