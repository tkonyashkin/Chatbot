import json
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from .fetch import download

VERSION = "1.0.0"

REQUIRED = ['name', 'faculty', 'url', 'duration', 'form', 'language']
IMPORTANT = ['budget_places', 'exams', 'description', 'tuition_fee']

_cache = None

def load_common(config_path):
    global _cache
    if _cache:
        return _cache
    
    path = Path(config_path).parent / 'common_pages.json'
    if not path.exists():
        _cache = {'minkrit': {}, 'price': {}, 'kolmest': {}, 'results': {}}
        return _cache
    
    with open(path, encoding='utf-8') as f:
        urls = json.load(f)
    
    results_urls = urls.get('results', {})
    if isinstance(results_urls, str):
        results_urls = {'2025': results_urls}
    
    all_results = {}
    for year, url in results_urls.items():
        for name, scores in parse_results(url).items():
            if name not in all_results:
                all_results[name] = {}
            all_results[name][year] = scores
    
    _cache = {
        'minkrit': parse_minkrit(urls.get('minkrit', '')),
        'price': parse_price(urls.get('price', '')),
        'kolmest': parse_kolmest(urls.get('kolmest', '')),
        'results': all_results
    }
    
    print(f"Loaded: exams={len(_cache['minkrit'])}, prices={len(_cache['price'])}, places={len(_cache['kolmest'])}, results={len(_cache['results'])}")
    return _cache

def parse_minkrit(url):
    if not url:
        return {}
    html = download(url)
    if not html:
        return {}
    
    soup = BeautifulSoup(html, 'html.parser')
    tables = soup.find_all('table')
    if len(tables) < 2:
        return {}
    
    data = {}
    current = None
    
    for row in tables[1].find_all('tr')[2:]:
        cells = [c.get_text(strip=True) for c in row.find_all(['td', 'th'])]
        if len(cells) == 5:
            name = clean_name(cells[1])
            current = name
            try:
                data[name] = [{'subject': cells[2], 'min_score': int(cells[4])}]
            except ValueError:
                pass
        elif len(cells) == 3 and current:
            try:
                data[current].append({'subject': cells[0], 'min_score': int(cells[2])})
            except ValueError:
                pass
    
    return data

def parse_price(url):
    if not url:
        return {}
    html = download(url)
    if not html:
        return {}
    
    soup = BeautifulSoup(html, 'html.parser')
    data = {}
    
    for table in soup.find_all('table'):
        for row in table.find_all('tr'):
            cells = row.find_all(['td', 'th'])
            if len(cells) >= 2:
                name = clean_name(cells[0].get_text(strip=True))
                for c in cells[1:]:
                    text = c.get_text(strip=True)
                    if text.isdigit() and 100 < int(text) < 2000:
                        data[name] = int(text)
                        break
    
    return data

def parse_kolmest(url):
    if not url:
        return {}
    html = download(url)
    if not html:
        return {}
    
    soup = BeautifulSoup(html, 'html.parser')
    data = {}
    
    for table in soup.find_all('table'):
        for row in table.find_all('tr'):
            cells = [c.get_text(strip=True) for c in row.find_all(['td', 'th'])]
            if len(cells) >= 6:
                name = clean_name(cells[0])
                try:
                    budget = int(cells[1]) if cells[1].isdigit() else None
                    if budget and budget > 0:
                        data[name] = {
                            'budget': budget,
                            'special_quota': int(cells[2]) if cells[2].isdigit() else 0,
                            'target_quota': int(cells[3]) if cells[3].isdigit() else 0,
                            'separate_quota': int(cells[4]) if cells[4].isdigit() else 0,
                        }
                except (ValueError, IndexError):
                    pass
    
    return data

def parse_results(url):
    if not url:
        return {}
    html = download(url)
    if not html:
        return {}
    
    soup = BeautifulSoup(html, 'html.parser')
    data = {}
    
    for table in soup.find_all('table'):
        for row in table.find_all('tr'):
            cells = [c.get_text(strip=True) for c in row.find_all(['td', 'th'])]
            if len(cells) >= 2:
                name = clean_name(cells[0])
                try:
                    budget_text = cells[1].replace('-*', '').replace('-', '').strip()
                    budget = int(budget_text) if budget_text.isdigit() else None
                    paid = None
                    if len(cells) >= 3:
                        paid_text = cells[2].replace('-*', '').replace('-', '').strip()
                        paid = int(paid_text) if paid_text.isdigit() else None
                    if budget and 100 < budget < 500:
                        data[name] = {'budget': budget, 'paid': paid}
                except (ValueError, IndexError):
                    pass
    
    return data

def clean_name(name):
    return name.replace('(онлайн)', '').replace('(реализуется на английском языке)', '').strip()

def norm(s):
    return re.sub(r'[^а-яёa-z0-9]', '', s.lower())

def match(name, data, strict=False):
    n = norm(name)
    
    for key, val in data.items():
        if norm(key) == n:
            return val
    
    if strict:
        return None
    
    best = None
    best_len = 0
    for key, val in data.items():
        k = norm(key)
        if k in n and len(k) >= len(n) * 0.85:
            if len(k) > best_len:
                best = val
                best_len = len(k)
        elif n in k and len(n) >= len(k) * 0.85:
            if len(k) > best_len:
                best = val
                best_len = len(k)
    
    return best

@dataclass
class Program:
    slug: str = ""
    name: str = ""
    faculty: str = ""
    codes: list = field(default_factory=list)
    url: str = ""
    campus: str = ""
    admission_year: int = 2025
    retrieved_at: str = ""
    budget_places: int = None
    special_quota: int = None
    target_quota: int = None
    separate_quota: int = None
    duration: str = ""
    form: str = ""
    language: str = ""
    exams: list = field(default_factory=list)
    tuition_fee: int = None
    passing_scores: dict = field(default_factory=dict)
    description: str = ""
    what_to_study: str = ""
    advantages: str = ""
    career: str = ""
    admission_info: str = ""
    specializations: list = field(default_factory=list)
    status: str = "success"
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

def validate(p):
    errors = []
    warnings = []
    
    for f in REQUIRED:
        if not getattr(p, f):
            errors.append(f"missing:{f}")
    
    for f in IMPORTANT:
        if not getattr(p, f):
            warnings.append(f"missing:{f}")
    
    if errors:
        p.status = "failed"
    elif warnings:
        p.status = "partial"
    else:
        p.status = "success"
    
    p.errors = errors
    p.warnings = warnings
    return p

SECTIONS = {
    'what_to_study': ['что я буду изучать', 'изучать', 'о программе', 'во время обучения', 'учебный план'],
    'advantages': ['преимущества', 'особенности', 'почему стоит'],
    'career': ['перспективы', 'карьер', 'после обучения', 'трудоустройство'],
    'admission_info': ['поступлен', 'нужно знать', 'как поступить', 'вступительн'],
}

def parse_page(html, cfg, common, campus="moscow", year=2025):
    if isinstance(html, bytes):
        html = html.decode('utf-8', errors='replace')
    
    soup = BeautifulSoup(html, 'html.parser')
    for tag in soup(['script', 'style', 'noscript', 'nav', 'footer', 'header']):
        tag.decompose()
    
    p = Program(**{k: cfg.get(k, '' if k != 'codes' else []) for k in ['slug', 'name', 'faculty', 'codes', 'url']})
    p.campus = campus
    p.admission_year = year
    p.retrieved_at = datetime.now().isoformat()
    
    text = soup.get_text(' ', strip=True)
    text_lower = text.lower()
    
    places = match(p.name, common['kolmest'], strict=True)
    if places:
        p.budget_places = places.get('budget')
        p.special_quota = places.get('special_quota')
        p.target_quota = places.get('target_quota')
        p.separate_quota = places.get('separate_quota')
    else:
        m = re.search(r'(\d+)\s*бюджетн', text)
        if m:
            p.budget_places = int(m.group(1))
    
    m = re.search(r'(\d+)\s*(года?|лет)', text)
    if m:
        y = int(m.group(1))
        p.duration = f"{y} {'год' if y == 1 else 'года' if 2 <= y <= 4 else 'лет'}"
    
    for form in ['очно-заочная', 'заочная', 'очная']:
        if form in text_lower:
            p.form = form
            break
    
    if 'RUS+ENG' in text or ('русском' in text_lower and 'английском' in text_lower):
        p.language = 'RUS+ENG'
    elif 'ENG' in text or 'полностью на английском' in text_lower:
        p.language = 'ENG'
    else:
        p.language = 'RUS'
    
    h1 = soup.find('h1')
    if h1:
        for s in h1.find_next_siblings():
            if s.name in ['p', 'div']:
                t = s.get_text(' ', strip=True)
                if len(t) > 100:
                    p.description = re.sub(r'\s+', ' ', t).strip()
                    break
    
    for h2 in soup.find_all('h2'):
        title = h2.get_text(' ', strip=True).lower()
        if 'новости' in title or 'партнер' in title or 'каталог' in title:
            continue
        
        parts = []
        for s in h2.find_next_siblings():
            if s.name in ['h1', 'h2']:
                break
            t = s.get_text(' ', strip=True)
            if t:
                parts.append(t)
        content = re.sub(r'\s+', ' ', '\n'.join(parts)).strip()
        
        if len(content) < 50:
            continue
        
        for field, patterns in SECTIONS.items():
            if not getattr(p, field) and any(pat in title for pat in patterns):
                setattr(p, field, content)
                break
    
    exams = match(p.name, common['minkrit'])
    if exams:
        p.exams = exams
    
    price = match(p.name, common['price'])
    if price:
        p.tuition_fee = price
    
    scores = match(p.name, common['results'], strict=True)
    if scores:
        p.passing_scores = scores
    
    for a in soup.find_all('a', href=True):
        if '/spec_' in a['href'] or '/spec/' in a['href']:
            t = a.get_text(strip=True).strip('«»"\'')
            if 5 < len(t) < 100 and t.lower() not in ['о специализациях', 'общая информация']:
                if t not in p.specializations:
                    p.specializations.append(t)
    
    return validate(p)

def make_stats(results, campus, year, started):
    success = [r for r in results if r.status == "success"]
    partial = [r for r in results if r.status == "partial"]
    failed = [r for r in results if r.status == "failed"]
    
    return {
        "version": VERSION,
        "created_at": datetime.now().isoformat(),
        "started_at": started,
        "campus": campus,
        "admission_year": year,
        "total": len(results),
        "success": len(success),
        "partial": len(partial),
        "failed": len(failed),
        "failed_programs": [r.slug for r in failed],
        "partial_programs": [r.slug for r in partial]
    }

def parse_all(config_path, output_dir, limit=None, year=2025):
    started = datetime.now().isoformat()
    
    with open(config_path, encoding='utf-8') as f:
        config = json.load(f)
    
    campus = config.get('campus', 'moscow')
    programs = config.get('programs', [])
    
    if limit:
        programs = programs[:limit]
    
    common = load_common(config_path)
    
    out = Path(output_dir)
    (out / 'parsed').mkdir(parents=True, exist_ok=True)
    
    results = []
    failed = []
    
    for i, cfg in enumerate(programs):
        slug = cfg.get('slug', f'p{i}')
        print(f"[{i+1}/{len(programs)}] {slug}")
        
        html = download(cfg.get('url', ''))
        if not html:
            print(f"  download failed")
            failed.append(slug)
            continue
        
        p = parse_page(html, cfg, common, campus, year)
        results.append(p)
        
        (out / 'parsed' / f'{slug}.json').write_text(
            json.dumps(asdict(p), ensure_ascii=False, indent=2), encoding='utf-8')
        
        print(f"  {p.status}")
    
    (out / 'all_programs.json').write_text(
        json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2), encoding='utf-8')
    
    stats = make_stats(results, campus, year, started)
    stats["download_failed"] = failed
    
    (out / 'stats.json').write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')
    
    print(f"\nParser v{VERSION}")
    print(f"Total: {stats['total']}, Success: {stats['success']}, Partial: {stats['partial']}, Failed: {stats['failed']}")
    if failed:
        print(f"Download failed: {len(failed)}")
    
    return results

if __name__ == '__main__':
    parse_all('config/programs_moscow.json', 'data/moscow')
