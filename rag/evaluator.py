import json
import math
from pathlib import Path
from datetime import datetime
from collections import defaultdict

from .config import VERSION, QDRANT_PATH, EVAL_REPORT_PATH
from .retriever import get_client, search, get_model
from .golden_set import GOLDEN_SET

def is_relevant(slug, expected):
    return any(slug == e or slug.startswith(e + '-') for e in expected)

def dedup_by_program(results):
    seen = set()
    uniq = []
    for r in results:
        slug = r.payload.get('program_slug')
        if slug in seen:
            continue
        seen.add(slug)
        uniq.append(r)
    return uniq

def hit_at_k(results, expected, k=5):
    results = dedup_by_program(results)[:k]
    return int(any(is_relevant(r.payload['program_slug'], expected) for r in results))

def precision_at_k(results, expected, k=5):
    results = dedup_by_program(results)[:k]
    return sum(is_relevant(r.payload['program_slug'], expected) for r in results) / k

def recall_at_k(results, expected, k=5):
    if not expected:
        return 0.0
    results = dedup_by_program(results)[:k]
    found = {e for r in results for e in expected
             if r.payload['program_slug'] == e or r.payload['program_slug'].startswith(e + '-')}
    return len(found) / len(expected)

def mrr_at_k(results, expected, k=10):
    results = dedup_by_program(results)[:k]
    for i, r in enumerate(results, 1):
        if is_relevant(r.payload['program_slug'], expected):
            return 1.0 / i
    return 0.0

def ndcg_at_k(results, expected, k=5):
    results = dedup_by_program(results)[:k]
    dcg = sum(1.0 / math.log2(i + 1) for i, r in enumerate(results, 1)
              if is_relevant(r.payload['program_slug'], expected))
    ideal = min(len(expected), k)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal + 1))
    return dcg / idcg if idcg > 0 else 0.0

def chunk_type_hit(results, expected_type, k=3):
    if not expected_type:
        return None
    results = dedup_by_program(results)[:k]
    return int(any(r.payload.get('chunk_type') == expected_type for r in results))

def evaluate(queries=GOLDEN_SET, top_k=10, verbose=True):
    client = get_client(QDRANT_PATH)
    get_model()
    
    if verbose:
        print(f"Evaluating {len(queries)} queries (top_k={top_k})\n")
    
    totals = defaultdict(float)
    by_cat = defaultdict(lambda: defaultdict(float))
    cat_counts = defaultdict(int)
    details, failed = [], []
    
    for q in queries:
        results = search(client, q['query'], top_k=top_k)
        expected = q['relevant']
        cat = q.get('category', 'other')
        exp_type = q.get('expected_chunk_type')
        
        metrics = {
            'hit': hit_at_k(results, expected),
            'prec': precision_at_k(results, expected),
            'recall': recall_at_k(results, expected),
            'mrr': mrr_at_k(results, expected),
            'ndcg': ndcg_at_k(results, expected),
            'ct': chunk_type_hit(results, exp_type),
        }
        
        for key, val in metrics.items():
            if val is not None:
                totals[key] += val
                by_cat[cat][key] += val
        if metrics['ct'] is not None:
            totals['ct_n'] += 1
            by_cat[cat]['ct_n'] += 1
        cat_counts[cat] += 1
        
        slugs = [r.payload['program_slug'] for r in results[:5]]
        entry = {'id': q['id'], 'query': q['query'], 'category': cat,
                 'expected': expected, 'retrieved': slugs, **metrics}
        details.append(entry)
        
        if not metrics['hit']:
            failed.append(entry)
        
        if verbose:
            mark = '+' if metrics['hit'] else '-'
            print(f"{q['id']:3} {mark} {q['query'][:45]:45} -> {slugs[:2]}")
    
    n = len(queries)
    ct_n = totals['ct_n'] or 1
    
    overall = {
        'hit@5': totals['hit'] / n,
        'precision@5': totals['prec'] / n,
        'recall@5': totals['recall'] / n,
        'mrr@10': totals['mrr'] / n,
        'ndcg@5': totals['ndcg'] / n,
        'chunk_type': totals['ct'] / ct_n,
    }
    
    by_category = {}
    for cat in sorted(by_cat):
        nc = cat_counts[cat]
        ct_nc = by_cat[cat].get('ct_n') or 1
        by_category[cat] = {
            'n': nc,
            'hit': by_cat[cat]['hit'] / nc,
            'prec': by_cat[cat]['prec'] / nc,
            'recall': by_cat[cat]['recall'] / nc,
            'mrr': by_cat[cat]['mrr'] / nc,
            'ndcg': by_cat[cat]['ndcg'] / nc,
            'ct': by_cat[cat]['ct'] / ct_nc,
        }
    
    if verbose:
        print(f"\n{'='*50}")
        print(f"Hit@5: {overall['hit@5']:.3f}  Prec: {overall['precision@5']:.3f}  "
              f"Recall: {overall['recall@5']:.3f}  MRR: {overall['mrr@10']:.3f}  "
              f"nDCG@5: {overall['ndcg@5']:.3f}  ChunkType@3: {overall['chunk_type']:.3f}")
        print(f"\nBy category:")
        for cat, m in by_category.items():
            print(f"  {cat}: hit={m['hit']:.2f} recall={m['recall']:.2f} (n={m['n']})")
        print(f"\nFailed: {len(failed)}")
    
    report = {
        'version': VERSION,
        'timestamp': datetime.now().isoformat(),
        'n': n,
        'metrics': overall,
        'by_category': by_category,
        'failed': failed,
        'details': details,
    }
    
    Path(EVAL_REPORT_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(EVAL_REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    if verbose:
        print(f"Saved: {EVAL_REPORT_PATH}")
    
    return overall, report

if __name__ == '__main__':
    evaluate()
