from sklearn.metrics.pairwise import cosine_similarity
from ML_Engine.text_embedding import generate_embeddings


# =========================================================
# Similarity Between Two Profiles
# =========================================================

def calculate_similarity(profile1, profile2):

    texts = [
        profile1,
        profile2
    ]

    embeddings = generate_embeddings(texts)

    score = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )

    similarity_percentage = round(
        float(score[0][0]) * 100,
        2
    )

    return similarity_percentage


# =========================================================
# Batch Similarity
# =========================================================

def calculate_batch_similarity(profile, profiles):

    if not profiles:
        return []

    texts = [profile] + profiles

    embeddings = generate_embeddings(texts)

    profile_embedding = embeddings[0]
    candidate_embeddings = embeddings[1:]

    scores = cosine_similarity(
        [profile_embedding],
        candidate_embeddings
    )[0]

    return [
        round(float(score) * 100, 2)
        for score in scores
    ]


# =========================================================
# Test
# =========================================================

if __name__ == "__main__":

    user1 = """
    AI engineer working on deep learning,
    neural networks and machine learning projects.
    """

    users = [
        """
        Machine learning developer creating
        artificial intelligence solutions.
        """,
        """
        Product manager working with software teams
        and technology products.
        """
    ]

    results = calculate_batch_similarity(
        user1,
        users
    )

    print("Batch Similarity Scores:")

    for score in results:
        print(score, "%")