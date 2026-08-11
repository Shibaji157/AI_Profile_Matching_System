import pandas as pd


def load_users():

    df = pd.read_csv("../dataset/users.csv")

    return df



def create_profile_text(row):

    text = (

        str(row["profession"])
        + " "
        + str(row["career_goal"])
        + " "
        + str(row["skills"])
        + " "
        + str(row["professional_summary"])
        + " "
        + str(row["about_me"])

    )

    return text



def prepare_profiles():

    df = load_users()

    df["profile_text"] = df.apply(
        create_profile_text,
        axis=1
    )

    return df



if __name__ == "__main__":

    data = prepare_profiles()

    print(data.head())
