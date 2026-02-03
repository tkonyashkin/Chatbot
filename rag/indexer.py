import json
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer

from .config import (
    VERSION, EMBEDDING_MODEL, EMBEDDING_DIM, PASSAGE_PREFIX,
    COLLECTION_NAME, QDRANT_PATH, CHUNKS_PATH
)

def load_chunks(path=CHUNKS_PATH):
    chunks = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks

def create_collection(client):
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
    )

def index(chunks_path=CHUNKS_PATH, qdrant_path=QDRANT_PATH):
    chunks = load_chunks(chunks_path)
    print("indexer", VERSION, "chunks", len(chunks))
    
    model = SentenceTransformer(EMBEDDING_MODEL)
    texts = [PASSAGE_PREFIX + c['text'] for c in chunks]
    embeddings = model.encode(texts, batch_size=32, show_progress_bar=False)
    
    Path(qdrant_path).mkdir(parents=True, exist_ok=True)
    client = QdrantClient(path=qdrant_path)
    create_collection(client)
    
    points = []
    for i, (vector, chunk) in enumerate(zip(embeddings, chunks)):
        payload = {
            'text': chunk['text'],
            'chunk_type': chunk['chunk_type'],
            'program_slug': chunk['program_slug'],
            'program_name': chunk['program_name'],
            'program_code': chunk.get('program_code', ''),
            'faculty': chunk['faculty'],
            'campus': chunk['campus'],
            'admission_year': chunk['admission_year'],
            'url': chunk['url'],
        }
        points.append(PointStruct(id=i, vector=vector.tolist(), payload=payload))
    
    client.upsert(collection_name=COLLECTION_NAME, points=points, wait=True)
    print("indexed", len(points))
    
    return client

if __name__ == '__main__':
    index()
