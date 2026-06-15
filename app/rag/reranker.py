from sentence_transformers import (
    CrossEncoder
)

reranker = CrossEncoder(
    "BAAI/bge-reranker-base"
)

def rerank(query, results):

    pairs = [
        (
            query,
            item.payload["text"]
        )
        for item in results
    ]

    scores = reranker.predict(pairs)

    ranked = sorted(
        zip(results, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return ranked[:5]