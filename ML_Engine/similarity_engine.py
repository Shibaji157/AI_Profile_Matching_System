from sklearn.metrics.pairwise import cosine_similarity
from text_embedding import generate_embeddings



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



if __name__ == "__main__":


    user1 = """
    AI engineer working on deep learning,
    neural networks and machine learning projects.
    """


    user2 = """
    Machine learning developer creating
    artificial intelligence solutions.
    """


    result = calculate_similarity(
        user1,
        user2
    )


    print(
        "Compatibility Score:",
        result,
        "%"
    )