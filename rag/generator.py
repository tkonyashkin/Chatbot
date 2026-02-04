import ollama

from .config import LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS, DEFAULT_TOP_K, QDRANT_PATH
from .prompts import SYSTEM_PROMPTS, USER_TEMPLATE
from .retriever import get_client, search

_client = None

def get_qdrant():
    global _client
    if _client is None:
        _client = get_client(QDRANT_PATH)
    return _client

def build_context(results):
    parts = []
    for hit in results:
        p = hit.payload
        header = f"[{p['program_name']} | {p['faculty']} | {p['chunk_type']}]"
        source = p.get('url', '')
        year = p.get('admission_year', '')
        meta = []
        if year:
            meta.append(f"год приёма: {year}")
        if source:
            meta.append(f"источник: {source}")
        meta_line = f" ({'; '.join(meta)})" if meta else ""
        parts.append(f"{header}{meta_line}\n{p['text']}")
    return "\n\n---\n\n".join(parts)

def generate(query, context, prompt_key='baseline', model=LLM_MODEL, temperature=LLM_TEMPERATURE):
    system = SYSTEM_PROMPTS.get(prompt_key, SYSTEM_PROMPTS['baseline'])
    user = USER_TEMPLATE.format(context=context, query=query)
    try:
        resp = ollama.chat(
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
        return resp['message']['content']
    except ollama.ResponseError as e:
        return f"[LLM error: {e}]"
    except Exception as e:
        return f"[error: {e}]"

def answer(query, top_k=DEFAULT_TOP_K, filters=None, prompt_key='baseline', model=LLM_MODEL, temperature=LLM_TEMPERATURE):
    try:
        client = get_qdrant()
        results = search(client, query, top_k=top_k, filters=filters)
    except Exception as e:
        return f"[retrieval error: {e}]"
    if not results:
        return "[empty]"
    context = build_context(results)
    return generate(query, context, prompt_key=prompt_key, model=model, temperature=temperature)
