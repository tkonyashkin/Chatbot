import json
from pathlib import Path
from datetime import datetime

from .config import VERSION, EVAL_REPORT_PATH
from .retriever import get_client, search, get_model
from .golden_set import GOLDEN_SET, CATEGORIES

def is_relevant(slug, relevant):
    for r in relevant:
        if slug == r or slug.startswith(r + '-'):
            return True
    return False

def hit_rate(results, relevant, k=5):
    for hit in results[:k]:
        if is_relevant(hit.payload['program_slug'], relevant):
            return 1
    return 0

def precision(results, relevant, k=5):
    found = sum(1 for hit in results[:k] if is_relevant(hit.payload['program_slug'], relevant))
    return found / k

def mrr(results, relevant, k=10):
    for i, hit in enumerate(results[:k], 1):
        if is_relevant(hit.payload['program_slug'], relevant):
            return 1.0 / i
    return 0.0

def evaluate(client, queries=None, top_k=10, verbose=True):
    if queries is None:
        queries = GOLDEN_SET
    
    if verbose:
        print(f"evaluator v{VERSION} queries={len(queries)}")
    get_model()
    
    data = []
    totals = {'hit': 0, 'prec': 0, 'mrr': 0}
    by_cat = {}
    
    for q in queries:
        results = search(client, q['query'], top_k=top_k)
        rel = q['relevant']
        cat = q.get('category', 'other')
        
        h = hit_rate(results, rel)
        p = precision(results, rel)
        m = mrr(results, rel)
        
        totals['hit'] += h
        totals['prec'] += p
        totals['mrr'] += m
        
        if cat not in by_cat:
            by_cat[cat] = {'hit': 0, 'prec': 0, 'mrr': 0, 'n': 0}
        by_cat[cat]['hit'] += h
        by_cat[cat]['prec'] += p
        by_cat[cat]['mrr'] += m
        by_cat[cat]['n'] += 1
        
        slugs = [r.payload['program_slug'] for r in results[:3]]
        
        if verbose:
            print(q['id'], '+' if h else '-', q['query'][:50], rel[:3], slugs)
        
        data.append({
            'id': q['id'],
            'query': q['query'],
            'category': cat,
            'expected': rel,
            'retrieved': slugs,
            'hit': h,
            'prec': p,
            'mrr': m,
        })
    
    n = len(queries)
    metrics = {
        'hit_rate@5': round(totals['hit'] / n, 4),
        'precision@5': round(totals['prec'] / n, 4),
        'mrr@10': round(totals['mrr'] / n, 4),
    }
    
    cat_metrics = {}
    for cat, s in by_cat.items():
        cat_metrics[cat] = {
            'n': s['n'],
            'hit': round(s['hit'] / s['n'], 4),
            'prec': round(s['prec'] / s['n'], 4),
            'mrr': round(s['mrr'] / s['n'], 4),
        }
    
    print("hit@5", metrics['hit_rate@5'], "prec@5", metrics['precision@5'], "mrr@10", metrics['mrr@10'])
    for cat, m in sorted(cat_metrics.items()):
        print(cat, m['hit'], m['prec'], m['mrr'], m['n'])
    
    failed = [d for d in data if d['hit'] == 0]
    
    report = {
        'version': VERSION,
        'timestamp': datetime.now().isoformat(),
        'n': n,
        'metrics': metrics,
        'by_category': cat_metrics,
        'failed': failed,
    }
    
    path = Path(EVAL_REPORT_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"report: {path}")
    
    return metrics

if __name__ == '__main__':
    evaluate(get_client())
