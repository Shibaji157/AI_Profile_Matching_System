import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression



def load_feedback():

    data = pd.read_csv(
        "../dataset/feedback.csv"
    )

    return data



def prepare_training_data():

    df = load_feedback()


    X = df[
        [
            "similarity_score",
            "mbti_score",
            "location_score"
        ]
    ]


    y = df["action"].map({

        "accepted":1,

        "rejected":0

    })


    return X,y



def train_feedback_model():


    X,y = prepare_training_data()


    model = LogisticRegression()


    model.fit(
        X,
        y
    )


    joblib.dump(
        model,
        "model_storage/feedback_model.pkl"
    )


    print(
        "Feedback model trained successfully"
    )



if __name__ == "__main__":

    train_feedback_model()