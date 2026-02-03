import ollama

from .config import LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, DEFAULT_TOP_K, QDRANT_PATH
from .prompts import SYSTEM_PROMPTS, USER_TEMPLATE
from .retriever import get_client, search

_qdrant = None

def get_qdrant():
    global _qdrant
    if _qdrant is None:
        _qdrant = get_client(QDRANT_PATH)
    return _qdrant

def build_context(results):
    parts = []
    for hit in results:
        p = hit.payload
        header = f"[{p['program_name']} | {p['faculty']} | {p['chunk_type']}]"
        parts.append(f"{header}\n{p['text']}")
    return "\n\n---\n\n".join(parts)

def generate(query, context, prompt_key='baseline', model=LLM_MODEL, temperature=LLM_TEMPERATURE):
    system = SYSTEM_PROMPTS.get(prompt_key, SYSTEM_PROMPTS['baseline'])
    user = USER_TEMPLATE.format(context=context, query=query)
    try:
        response = ollama.chat(
            model=model,
            messages=[
                {'role': 'system', 'content': system},
                {'role': 'user', 'content': user},
            ],
            options={
                'temperature': temperature,
                'num_predict': LLM_MAX_TOKENS,
            },
        )
        return response['message']['content']
    except ollama.ResponseError as e:
        return f"[LLM error: {e}]"
    except Exception as e:
        return f"[Generation failed: {e}]"

def answer(query, top_k=DEFAULT_TOP_K, filters=None, prompt_key='baseline', model=LLM_MODEL, temperature=LLM_TEMPERATURE):
    try:
        client = get_qdrant()
        results = search(client, query, top_k=top_k, filters=filters)
    except Exception as e:
        return f"[Retrieval failed: {e}]"
    if not results:
        return "[empty results]"
    context = build_context(results)
    return generate(query, context, prompt_key=prompt_key, model=model, temperature=temperature)

if __name__ == '__main__':
    queries = [
        "Какие экзамены нужны для поступления на ПМИ?",
        "Расскажи про программу экономика на английском",
        "Какая средняя зарплата выпускников?",
    ]
    for q in queries:
        print(f"\n{'='*60}")
        print(f"Q: {q}")
        print('='*60)
        resp = answer(q)
        print(f"A: {resp}")
