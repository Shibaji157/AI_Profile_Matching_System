from fastapi import APIRouter
from pydantic import BaseModel
from pathlib import Path
import csv


router = APIRouter()


# =========================================================
# REQUEST MODEL
# =========================================================

class FeedbackRequest(BaseModel):

    user_id: str
    matched_user_id: str
    action: str


# =========================================================
# FEEDBACK FILE
# =========================================================

FEEDBACK_FILE = (
    Path(__file__).resolve()
    .parents[2]
    / "dataset"
    / "feedback.csv"
)


# =========================================================
# FEEDBACK HOME
# =========================================================

@router.get("/")
def feedback_home():

    return {
        "message": "Feedback API is running"
    }


# =========================================================
# SUBMIT FEEDBACK
# =========================================================

@router.post("/")
def submit_feedback(
    feedback: FeedbackRequest
):

    action = feedback.action.lower().strip()


    if action not in [
        "accepted",
        "rejected"
    ]:

        return {
            "success": False,
            "message":
                "Action must be accepted or rejected"
        }


    with open(
        FEEDBACK_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            feedback.user_id,
            feedback.matched_user_id,
            action
        ])


    return {

        "success": True,

        "message":
            "Match accepted successfully"
            if action == "accepted"
            else
            "Match rejected successfully",

        "user_id":
            feedback.user_id,

        "matched_user_id":
            feedback.matched_user_id,

        "action":
            action

    }


# =========================================================
# ANALYTICS
# =========================================================

@router.get("/analytics/{user_id}")
def get_feedback_analytics(
    user_id: str
):

    accepted = 0
    rejected = 0


    try:

        with open(
            FEEDBACK_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            for row in reader:

                if len(row) < 3:
                    continue


                stored_user_id = row[0].strip()
                action = row[2].strip().lower()


                if stored_user_id != user_id:
                    continue


                if action == "accepted":

                    accepted += 1


                elif action == "rejected":

                    rejected += 1


    except FileNotFoundError:

        pass


    total_feedback = (
        accepted + rejected
    )


    if total_feedback > 0:

        acceptance_rate = round(
            (
                accepted
                / total_feedback
            ) * 100,
            2
        )

    else:

        acceptance_rate = 0


    if total_feedback > 0:

        learning_status = (
            "AI is learning from your feedback"
        )

    else:

        learning_status = (
            "Waiting for user feedback"
        )


    return {

        "user_id":
            user_id,

        "total_feedback":
            total_feedback,

        "accepted":
            accepted,

        "rejected":
            rejected,

        "acceptance_rate":
            acceptance_rate,

        "learning_status":
            learning_status

    }


# =========================================================
# RECOMMENDATION / FEEDBACK HISTORY
# =========================================================

@router.get("/history/{user_id}")
def get_feedback_history(
    user_id: str
):

    history = []


    try:

        with open(
            FEEDBACK_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)


            for row in reader:

                if len(row) < 3:
                    continue


                stored_user_id = row[0].strip()

                matched_user_id = row[1].strip()

                action = row[2].strip().lower()


                if stored_user_id != user_id:
                    continue


                if action not in [
                    "accepted",
                    "rejected"
                ]:
                    continue


                history.append({

                    "user_id":
                        stored_user_id,

                    "matched_user_id":
                        matched_user_id,

                    "action":
                        action

                })


    except FileNotFoundError:

        pass


    # Newest feedback first
    history.reverse()


    return {

        "user_id":
            user_id,

        "total":
            len(history),

        "history":
            history

    }