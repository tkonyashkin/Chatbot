import json
import re
from pathlib import Path
from datetime import datetime

from .config import (
    VERSION, CAMPUS_NAMES, CHUNK_TYPES, LANG_MAP,
    NOISE_PATTERNS, MIN_CHUNK_LENGTH, CHUNKS_PATH,
    STATS_PATH, PARSER_OUTPUT_DIR
)

def clean(text):
    if not text:
        return ''
    for p in NOISE_PATTERNS:
        text = re.sub(p, '', text, flags=re.IGNORECASE)
    return re.sub(r'\s+', ' ', text).strip()

def header(prog):
    campus = CAMPUS_NAMES.get(prog['campus'], prog['campus'])
    codes = prog.get('codes', [])
    code = codes[0] if codes else ''
    h = f"Программа «{prog['name']}»"
    if code:
        h += f" ({code})"
    return h + f". {prog['faculty']}, НИУ ВШЭ {campus}."

def overview(prog):
    lines = [header(prog), '']
    
    if prog.get('duration'):
        lines.append(f"Срок обучения: {prog['duration']}.")
    if prog.get('form'):
        lines.append(f"Форма обучения: {prog['form']}.")
    if prog.get('language'):
        lines.append(f"Язык обучения: {LANG_MAP.get(prog['language'], prog['language'])}.")
    if prog.get('budget_places'):
        lines.append(f"Бюджетных мест: {prog['budget_places']}.")
    if prog.get('tuition_fee'):
        lines.append(f"Стоимость обучения: {prog['tuition_fee']} тыс. руб./год.")
    if prog.get('exams'):
        exams = ', '.join([f"{e['subject']} (мин. {e['min_score']})" for e in prog['exams']])
        lines.append(f"Вступительные экзамены: {exams}.")
    if prog.get('passing_scores'):
        years = sorted(prog['passing_scores'].keys(), reverse=True)
        if years:
            y = years[0]
            s = prog['passing_scores'][y]
            if s.get('budget'):
                lines.append(f"Проходной балл {y} (бюджет): {s['budget']}.")
            if s.get('paid'):
                lines.append(f"Проходной балл {y} (платное): {s['paid']}.")
    if prog.get('specializations'):
        lines.append(f"Специализации: {', '.join(prog['specializations'])}.")
    
    if prog.get('description'):
        lines.append('')
        lines.append(clean(prog['description']))
    
    return '\n'.join(lines)

def content_chunk(prog, field, title):
    return f"{header(prog)}\n\n{title}:\n{clean(prog.get(field, ''))}"

def make_chunks(prog):
    chunks = []
    campus = CAMPUS_NAMES.get(prog['campus'], prog['campus'])
    codes = prog.get('codes', [])
    
    meta = {
        'program_slug': prog['slug'],
        'program_name': prog['name'],
        'program_code': codes[0] if codes else '',
        'faculty': prog['faculty'],
        'campus': campus,
        'admission_year': prog['admission_year'],
        'url': prog['url'],
    }
    
    chunks.append({
        'chunk_id': f"{prog['slug']}_overview",
        'chunk_type': 'overview',
        'text': overview(prog),
        **meta
    })
    
    for ctype, (field, title) in CHUNK_TYPES.items():
        text = prog.get(field, '')
        if text and len(text) > MIN_CHUNK_LENGTH:
            chunks.append({
                'chunk_id': f"{prog['slug']}_{ctype}",
                'chunk_type': ctype,
                'text': content_chunk(prog, field, title),
                **meta
            })
    
    return chunks

def load_programs(dir_path):
    programs = []
    for f in sorted(Path(dir_path).glob("*.json")):
        with open(f, encoding='utf-8') as fp:
            p = json.load(fp)
            if p.get('status') != 'failed':
                programs.append(p)
    return programs

def process(input_dir=PARSER_OUTPUT_DIR, output_path=CHUNKS_PATH):
    programs = load_programs(input_dir)
    
    all_chunks = []
    stats = {'overview': 0, **{k: 0 for k in CHUNK_TYPES}}
    
    for prog in programs:
        chunks = make_chunks(prog)
        all_chunks.extend(chunks)
        for c in chunks:
            stats[c['chunk_type']] += 1
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    
    stats_data = {
        'version': VERSION,
        'timestamp': datetime.now().isoformat(),
        'programs': len(programs),
        'chunks': len(all_chunks),
        'by_type': stats,
    }
    
    with open(STATS_PATH, 'w', encoding='utf-8') as f:
        json.dump(stats_data, f, ensure_ascii=False, indent=2)
    
    print("chunker", VERSION, "programs", len(programs), "chunks", len(all_chunks), stats)
    
    return stats

if __name__ == '__main__':
    process()
