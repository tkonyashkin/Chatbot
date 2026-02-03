import sys

from .config import QDRANT_PATH
from .retriever import get_client, search
from .generator import answer

def main():
    args = sys.argv[1:]
    search_only = '--search' in args
    if search_only:
        args = [a for a in args if a != '--search']

    query = ' '.join(args).strip()
    if not query:
        query = sys.stdin.read().strip()
    if not query:
        print("usage: python -m rag.run [--search] <query>")
        sys.exit(1)

    if search_only:
        client = get_client(QDRANT_PATH)
        points = search(client, query, top_k=5)
        for i, p in enumerate(points, 1):
            text = p.payload['text'][:100]
            print(i, p.score, p.payload['program_name'], p.payload['chunk_type'], text)
        return

    print(answer(query))

if __name__ == '__main__':
    main()
