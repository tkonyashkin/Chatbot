import json
import re
from pathlib import Path
from datetime import datetime

from .config import (
    VERSION, CAMPUS_NAMES, CHUNK_TYPES, LANG_MAP,
    NOISE_PATTERNS, MIN_CHUNK_LENGTH, CHUNKS_PATH,
    STATS_PATH, PARSER_OUTPUT_DIR
)

def clean_text(text):
    if not text:
        return ''
    for pattern in NOISE_PATTERNS:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def get_header(program):
    campus = CAMPUS_NAMES.get(program['campus'], program['campus'])
    codes = program.get('codes', [])
    code_str = codes[0] if codes else ''
    header = f"Программа «{program['name']}»"
    if code_str:
        header += f" ({code_str})"
    header += f". {program['faculty']}, НИУ ВШЭ {campus}."
    return header

def create_overview(program):
    lines = [get_header(program), '']
    
    if program.get('duration'):
        lines.append(f"Срок обучения: {program['duration']}.")
    if program.get('form'):
        lines.append(f"Форма обучения: {program['form']}.")
    if program.get('language'):
        lines.append(f"Язык обучения: {LANG_MAP.get(program['language'], program['language'])}.")
    if program.get('budget_places'):
        lines.append(f"Бюджетных мест: {program['budget_places']}.")
    if program.get('tuition_fee'):
        lines.append(f"Стоимость обучения: {program['tuition_fee']} тыс. руб./год.")
    if program.get('exams'):
        exams_str = ', '.join([f"{e['subject']} (мин. {e['min_score']})" for e in program['exams']])
        lines.append(f"Вступительные экзамены: {exams_str}.")
    if program.get('passing_scores'):
        years = sorted(program['passing_scores'].keys(), reverse=True)
        if years:
            latest = years[0]
            scores = program['passing_scores'][latest]
            if scores.get('budget'):
                lines.append(f"Проходной балл {latest} (бюджет): {scores['budget']}.")
            if scores.get('paid'):
                lines.append(f"Проходной балл {latest} (платное): {scores['paid']}.")
    if program.get('specializations'):
        lines.append(f"Специализации: {', '.join(program['specializations'])}.")
    
    if program.get('description'):
        lines.append('')
        lines.append(clean_text(program['description']))
    
    return '\n'.join(lines)

def create_content_chunk(program, field_name, section_title):
    header = get_header(program)
    content = clean_text(program.get(field_name, ''))
    return f"{header}\n\n{section_title}:\n{content}"

def create_chunks(program):
    chunks = []
    campus = CAMPUS_NAMES.get(program['campus'], program['campus'])
    codes = program.get('codes', [])
    
    base_meta = {
        'program_slug': program['slug'],
        'program_name': program['name'],
        'program_code': codes[0] if codes else '',
        'faculty': program['faculty'],
        'campus': campus,
        'admission_year': program['admission_year'],
        'url': program['url'],
    }
    
    chunks.append({
        'chunk_id': f"{program['slug']}_overview",
        'chunk_type': 'overview',
        'text': create_overview(program),
        **base_meta
    })
    
    for chunk_type, (field_name, section_title) in CHUNK_TYPES.items():
        text = program.get(field_name, '')
        if text and len(text) > MIN_CHUNK_LENGTH:
            chunks.append({
                'chunk_id': f"{program['slug']}_{chunk_type}",
                'chunk_type': chunk_type,
                'text': create_content_chunk(program, field_name, section_title),
                **base_meta
            })
    
    return chunks

def load_programs(input_dir):
    input_dir = Path(input_dir)
    programs = []
    for json_file in sorted(input_dir.glob("*.json")):
        with open(json_file, encoding='utf-8') as f:
            program = json.load(f)
            if program.get('status') != 'failed':
                programs.append(program)
    return programs

def process(input_dir=PARSER_OUTPUT_DIR, output_path=CHUNKS_PATH):
    input_dir = Path(input_dir)
    output_path = Path(output_path)
    
    programs = load_programs(input_dir)
    
    all_chunks = []
    stats = {'overview': 0, **{k: 0 for k in CHUNK_TYPES}}
    
    for program in programs:
        chunks = create_chunks(program)
        all_chunks.extend(chunks)
        for chunk in chunks:
            stats[chunk['chunk_type']] += 1
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    stats_data = {
        'version': VERSION,
        'created_at': datetime.now().isoformat(),
        'input_dir': str(input_dir),
        'output_file': str(output_path),
        'total_programs': len(programs),
        'total_chunks': len(all_chunks),
        'chunks_by_type': stats,
    }
    
    stats_path = Path(STATS_PATH)
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump(stats_data, f, ensure_ascii=False, indent=2)
    
    print(f"chunker v{VERSION}")
    print(f"programs: {len(programs)}")
    print(f"chunks: {len(all_chunks)}")
    for t, count in stats.items():
        print(f"  {t}: {count}")
    
    return stats

if __name__ == '__main__':
    process()
