from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer

from .config import (
    EMBEDDING_MODEL, COLLECTION_NAME, QDRANT_PATH,
    QUERY_PREFIX, DEFAULT_TOP_K
)

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model

def get_client(path=QDRANT_PATH):
    return QdrantClient(path=path)

def search(client, query, top_k=DEFAULT_TOP_K, filters=None):
    model = get_model()
    vector = model.encode(QUERY_PREFIX + query, convert_to_numpy=True)
    
    query_filter = None
    if filters:
        conditions = [
            FieldCondition(key=k, match=MatchValue(value=v))
            for k, v in filters.items()
        ]
        query_filter = Filter(must=conditions)
    
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=vector.tolist(),
        limit=top_k,
        with_payload=True,
        query_filter=query_filter,
    )
    return results.points
