from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer

from .config import (
    MODEL_NAME, COLLECTION_NAME, QDRANT_PATH,
    QUERY_PREFIX, DEFAULT_TOP_K
)

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def get_client(qdrant_path=QDRANT_PATH):
    return QdrantClient(path=qdrant_path)

def embed_query(query):
    model = get_model()
    return model.encode(QUERY_PREFIX + query, convert_to_numpy=True)

def search(client, query, top_k=DEFAULT_TOP_K, filters=None):
    query_vector = embed_query(query)
    query_filter = None
    if filters:
        conditions = []
        for key, value in filters.items():
            conditions.append(FieldCondition(key=key, match=MatchValue(value=value)))
        query_filter = Filter(must=conditions)
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector.tolist(),
        limit=top_k,
        with_payload=True,
        query_filter=query_filter,
    )
    return results.points

def format_results(results):
    output = []
    for i, hit in enumerate(results, 1):
        text = hit.payload['text']
        output.append({
            'rank': i,
            'score': round(hit.score, 4),
            'program': hit.payload['program_name'],
            'faculty': hit.payload['faculty'],
            'chunk_type': hit.payload['chunk_type'],
            'preview': text[:200] + '...' if len(text) > 200 else text,
        })
    return output

if __name__ == '__main__':
    client = get_client()
    queries = [
        "программирование и математика",
        "экономика на английском",
        "юриспруденция карьера",
        "какие экзамены нужны на ПМИ",
    ]
    for q in queries:
        print(f"\n{'='*60}")
        print(f"query: {q}")
        print('='*60)
        results = search(client, q, top_k=3)
        for r in format_results(results):
            print(f"\n[{r['rank']}] {r['score']:.4f}")
            print(f"    {r['program']} ({r['faculty']})")
            print(f"    {r['chunk_type']}: {r['preview'][:80]}...")
