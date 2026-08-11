import pandas as pd
import random
from datetime import datetime, timedelta


users = pd.read_csv("users.csv")


feedback = []


actions = [
    "accepted",
    "rejected"
]


for i in range(300):

    user = random.choice(users["user_id"])

    matched_user = random.choice(users["user_id"])


    while matched_user == user:
        matched_user = random.choice(users["user_id"])


    feedback.append({

        "feedback_id": f"F{i+1:03}",

        "user_id": user,

        "matched_user_id": matched_user,

        "similarity_score":
        round(random.uniform(50,100),2),

        "mbti_score":
        round(random.uniform(40,100),2),

        "location_score":
        random.choice([0,50,100]),

        "action":
        random.choice(actions),

        "timestamp":
        datetime.now() -
        timedelta(days=random.randint(1,365))

    })


df = pd.DataFrame(feedback)


df.to_csv("feedback.csv",index=False)


print("feedback.csv created successfully")