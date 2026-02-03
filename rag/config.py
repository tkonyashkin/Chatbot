VERSION = "1.0.0"

EMBEDDING_MODEL = "intfloat/multilingual-e5-large"
LLM_MODEL = "qwen2.5:7b"
LLM_TEMPERATURE = 0.3

MODEL_NAME = "intfloat/multilingual-e5-large"
EMBEDDING_DIM = 1024
QUERY_PREFIX = "query: "
PASSAGE_PREFIX = "passage: "

COLLECTION_NAME = "hse_programs"
QDRANT_PATH = "rag/data/qdrant"

MIN_CHUNK_LENGTH = 100

DEFAULT_TOP_K = 5

CHUNKS_PATH = "rag/data/chunks.jsonl"
STATS_PATH = "rag/data/stats.json"
EVAL_REPORT_PATH = "rag/data/eval_report.json"

PARSER_OUTPUT_DIR = "parser/data/moscow/parsed"

CAMPUS_NAMES = {
    'moscow': 'Москва',
    'spb': 'Санкт-Петербург',
    'perm': 'Пермь',
    'nn': 'Нижний Новгород',
}

CHUNK_TYPES = {
    'curriculum': ('what_to_study', 'Учебная программа'),
    'advantages': ('advantages', 'Преимущества программы'),
    'career': ('career', 'Карьера выпускников'),
    'admission': ('admission_info', 'Условия поступления'),
}

LANG_MAP = {
    'RUS': 'русский',
    'ENG': 'английский',
    'RUS+ENG': 'русский и английский',
}

NOISE_PATTERNS = [
    r'Задать вопрос о программе.*$',
    r'Телеграм-канал для абитуриентов.*$',
    r'Подробнее на сайте.*$',
    r'Скачать презентацию.*$',
    r'Абитуриенты.*Вконтакте.*$',
    r'Абитуриенты в Telegram.*$',
    r'\s{2,}',
]

LLM_MODEL = "qwen2.5:7b"
LLM_TEMPERATURE = 0.3
LLM_MAX_TOKENS = 1024
