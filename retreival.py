from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from ingestion import load_documents
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

chunks = load_documents()
texts = [chunk["doc_id"].replace("_"," ") + "\n" + chunk["text"] for chunk in chunks]
embeddings = model.encode(texts)


def retrieve(question, k=5):
    question_embedding = model.encode([question])

    score = cosine_similarity(
        question_embedding, embeddings
    )[0]

    top_indices = np.argsort(score)[::-1][:k]

    return [chunks[i] for i in top_indices]


if __name__ == "__main__":
    question = "How many days of annual leave do I get?"

    results = retrieve(question)

    for result in results:
        print(result["doc_id"])
        print(result["section"])
        print(result["text"])
        print("-" * 40)