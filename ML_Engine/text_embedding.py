from sentence_transformers import SentenceTransformer


model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)



def generate_embeddings(texts):

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    return embeddings



if __name__ == "__main__":

    example = [

        "AI engineer working on deep learning",

        "Machine learning developer creating neural networks"

    ]


    vectors = generate_embeddings(example)


    print(vectors.shape)
