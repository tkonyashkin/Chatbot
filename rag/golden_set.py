GOLDEN_SET = [
    {"id": 1, "query": "сколько бюджетных мест на ПМИ", "relevant": ["ami"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["195"]},
    {"id": 2, "query": "минимальный балл по математике на ПМИ", "relevant": ["ami"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["75"]},
    {"id": 3, "query": "стоимость обучения на МИЭФ", "relevant": ["icef"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["900"]},
    {"id": 4, "query": "сколько лет учиться на программной инженерии", "relevant": ["se"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["4"]},
    {"id": 5, "query": "проходной балл на юриспруденцию 2025", "relevant": ["law"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["282"]},
    {"id": 6, "query": "сколько бюджетных мест на программной инженерии", "relevant": ["se"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["160"]},
    {"id": 7, "query": "минимальный балл информатики на программную инженерию", "relevant": ["se"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["70"]},
    {"id": 8, "query": "стоимость обучения на ПМИ", "relevant": ["ami"], "category": "factual", "expected_chunk_type": "overview", "expected_facts": ["850"]},
    
    {"id": 10, "query": "расскажи про программу Прикладная математика и информатика", "relevant": ["ami"], "category": "program_info", "expected_chunk_type": "overview", "expected_facts": ["Факультет компьютерных наук", "01.03.02"]},
    {"id": 11, "query": "что такое программная инженерия в вышке", "relevant": ["se"], "category": "program_info", "expected_chunk_type": "overview", "expected_facts": ["09.03.04", "разработка программного обеспечения"]},
    {"id": 12, "query": "программа МИЭФ это что", "relevant": ["icef"], "category": "program_info", "expected_chunk_type": "overview", "expected_facts": ["экономика", "финансы", "Лондон"]},
    {"id": 13, "query": "чем занимаются на бизнес-информатике", "relevant": ["bi"], "category": "program_info", "expected_chunk_type": "overview"},
    {"id": 14, "query": "что изучают на юриспруденции", "relevant": ["law", "dlawyer", "doplaw"], "category": "program_info", "expected_chunk_type": "overview"},
    {"id": 15, "query": "совместная программа с РЭШ", "relevant": ["nes"], "category": "program_info", "expected_chunk_type": "overview"},
    {"id": 16, "query": "программа компьютерные науки и анализ данных", "relevant": ["compds", "data"], "category": "program_info", "expected_chunk_type": "overview"},
    {"id": 17, "query": "программы факультета востоковедения", "relevant": ["oriental", "chinese", "japanese", "arabic", "asia"], "category": "program_info", "expected_chunk_type": "overview"},
    
    {"id": 20, "query": "какие экзамены нужны на прикладную математику и информатику", "relevant": ["ami"], "category": "exams", "expected_chunk_type": "overview", "expected_facts": ["математика", "информатика", "русский"]},
    {"id": 21, "query": "какие предметы сдавать на экономику", "relevant": ["economics", "ea", "eda", "icef", "nes"], "category": "exams", "expected_chunk_type": "overview"},
    {"id": 22, "query": "нужна ли физика на программную инженерию", "relevant": ["se"], "category": "exams", "expected_chunk_type": "overview", "expected_facts": ["математика", "информатика"]},
    {"id": 23, "query": "минимальные баллы на журналистику", "relevant": ["journ"], "category": "exams", "expected_chunk_type": "overview"},
    {"id": 24, "query": "экзамены на психологию вышка", "relevant": ["psy"], "category": "exams", "expected_chunk_type": "overview"},
    {"id": 25, "query": "что сдавать на международные отношения", "relevant": ["ia", "ir"], "category": "exams", "expected_chunk_type": "overview"},
    {"id": 26, "query": "какие ЕГЭ на дизайн", "relevant": ["design", "drip"], "category": "exams", "expected_chunk_type": "overview"},
    {"id": 27, "query": "можно ли поступить на юрфак с обществознанием", "relevant": ["law", "dlawyer", "doplaw"], "category": "exams", "expected_chunk_type": "overview", "expected_facts": ["обществознание"]},
    
    {"id": 30, "query": "что изучают на ПМИ", "relevant": ["ami"], "category": "curriculum", "expected_chunk_type": "curriculum", "expected_facts": ["математика", "программирование"]},
    {"id": 31, "query": "какие дисциплины на программной инженерии", "relevant": ["se"], "category": "curriculum", "expected_chunk_type": "curriculum", "expected_facts": ["алгоритмы", "базы данных"]},
    {"id": 32, "query": "учебный план бизнес-информатики", "relevant": ["bi"], "category": "curriculum", "expected_chunk_type": "curriculum"},
    {"id": 33, "query": "что преподают на экономике", "relevant": ["economics"], "category": "curriculum", "expected_chunk_type": "curriculum"},
    {"id": 34, "query": "предметы на МИЭФ", "relevant": ["icef"], "category": "curriculum", "expected_chunk_type": "curriculum", "expected_facts": ["микроэкономика", "макроэкономика"]},
    {"id": 35, "query": "что изучают на медиакоммуникациях", "relevant": ["media", "digitalcomm", "journ"], "category": "curriculum", "expected_chunk_type": "curriculum"},
    
    {"id": 40, "query": "кем работают выпускники прикладной математики и информатики", "relevant": ["ami"], "category": "career", "expected_chunk_type": "career", "expected_facts": ["IT", "данных", "разработ"]},
    {"id": 41, "query": "карьера после программной инженерии", "relevant": ["se"], "category": "career", "expected_chunk_type": "career", "expected_facts": ["разработчик", "архитектор"]},
    {"id": 42, "query": "куда устраиваются выпускники юрфака", "relevant": ["law", "dlawyer", "doplaw"], "category": "career", "expected_chunk_type": "career"},
    {"id": 43, "query": "трудоустройство после МИЭФ", "relevant": ["icef"], "category": "career", "expected_chunk_type": "career", "expected_facts": ["банк", "консалтинг"]},
    {"id": 44, "query": "работа после востоковедения", "relevant": ["oriental", "chinese", "japanese"], "category": "career", "expected_chunk_type": "career"},
    {"id": 45, "query": "перспективы работы после социологии", "relevant": ["soc", "compsocsci"], "category": "career", "expected_chunk_type": "career"},
    {"id": 46, "query": "кем работать после журналистики", "relevant": ["journ", "media"], "category": "career", "expected_chunk_type": "career"},
    
    {"id": 50, "query": "преимущества программы прикладная математика и информатика", "relevant": ["ami"], "category": "advantages", "expected_chunk_type": "advantages", "expected_facts": ["Яндекс", "партнер"]},
    {"id": 51, "query": "почему стоит поступать на программную инженерию", "relevant": ["se"], "category": "advantages", "expected_chunk_type": "advantages"},
    {"id": 52, "query": "чем хороша программа МИЭФ", "relevant": ["icef"], "category": "advantages", "expected_chunk_type": "advantages", "expected_facts": ["Лондон", "диплом"]},
    {"id": 53, "query": "плюсы обучения на экономике в вышке", "relevant": ["economics"], "category": "advantages", "expected_chunk_type": "advantages"},
    {"id": 54, "query": "достоинства юридического факультета", "relevant": ["law"], "category": "advantages", "expected_chunk_type": "advantages"},
    
    {"id": 60, "query": "как поступить на ПМИ", "relevant": ["ami"], "category": "admission", "expected_chunk_type": "admission", "expected_facts": ["олимпиад", "ЕГЭ"]},
    {"id": 61, "query": "олимпиады для поступления на программную инженерию", "relevant": ["se"], "category": "admission", "expected_chunk_type": "admission"},
    {"id": 62, "query": "индивидуальные достижения при поступлении на экономику", "relevant": ["economics"], "category": "admission", "expected_chunk_type": "admission"},
    {"id": 63, "query": "особая квота на юриспруденцию", "relevant": ["law"], "category": "admission", "expected_chunk_type": "admission"},
    {"id": 64, "query": "правила приема на МИЭФ", "relevant": ["icef"], "category": "admission", "expected_chunk_type": "admission"},
    
    {"id": 70, "query": "какие специализации есть на ПМИ", "relevant": ["ami"], "category": "specializations", "expected_chunk_type": "overview", "expected_facts": ["Машинное обучение", "Распределённые системы"]},
    {"id": 71, "query": "специализации на МИЭФ", "relevant": ["icef"], "category": "specializations", "expected_chunk_type": "overview"},
    {"id": 72, "query": "направления на бизнес-информатике", "relevant": ["bi"], "category": "specializations", "expected_chunk_type": "overview"},
    {"id": 73, "query": "треки на программной инженерии", "relevant": ["se"], "category": "specializations", "expected_chunk_type": "overview"},
    
    {"id": 80, "query": "чем отличается ПМИ от программной инженерии", "relevant": ["ami", "se"], "category": "compare", "expected_chunk_type": "overview"},
    {"id": 81, "query": "разница между экономикой и МИЭФ", "relevant": ["economics", "icef"], "category": "compare", "expected_chunk_type": "overview"},
    {"id": 82, "query": "бизнес-информатика или менеджмент что лучше", "relevant": ["bi", "bba"], "category": "compare", "expected_chunk_type": "overview"},
    {"id": 83, "query": "юриспруденция или цифровой юрист", "relevant": ["law", "dlawyer"], "category": "compare", "expected_chunk_type": "overview"},
    {"id": 84, "query": "прикладная математика или чистая математика", "relevant": ["am", "math"], "category": "compare", "expected_chunk_type": "overview"},
    
    {"id": 90, "query": "хочу заниматься программированием какие программы", "relevant": ["ami", "se", "compds", "isct", "bi"], "category": "choice", "expected_chunk_type": "overview"},
    {"id": 91, "query": "интересует экономика и финансы", "relevant": ["economics", "icef", "nes", "ea", "eda"], "category": "choice", "expected_chunk_type": "overview"},
    {"id": 92, "query": "куда пойти если люблю математику", "relevant": ["math", "ami", "am", "compds", "stat"], "category": "choice", "expected_chunk_type": "overview"},
    {"id": 93, "query": "хочу работать в IT но не программистом", "relevant": ["bi", "digital", "it", "dat", "is"], "category": "choice", "expected_chunk_type": "overview"},
    {"id": 94, "query": "интересует анализ данных", "relevant": ["data", "compds", "eda", "dat", "stat", "bi"], "category": "choice", "expected_chunk_type": "overview"},
    
    {"id": 100, "query": "расскажи про ПМИ", "relevant": ["ami"], "category": "abbreviations", "expected_chunk_type": "overview", "expected_facts": ["Прикладная математика и информатика"]},
    {"id": 101, "query": "экзамены на ПИ", "relevant": ["se"], "category": "abbreviations", "expected_chunk_type": "overview", "expected_facts": ["Программная инженерия"]},
    {"id": 102, "query": "что такое БИ в вышке", "relevant": ["bi"], "category": "abbreviations", "expected_chunk_type": "overview", "expected_facts": ["Бизнес-информатика"]},
    {"id": 103, "query": "ФКН какие программы", "relevant": ["ami", "se", "compds", "data"], "category": "abbreviations", "expected_chunk_type": "overview", "expected_facts": ["Факультет компьютерных наук"]},
    {"id": 104, "query": "бюджет на КНАД", "relevant": ["compds"], "category": "abbreviations", "expected_chunk_type": "overview"},
]

CATEGORIES = {
    "factual": "Проверка конкретных фактов",
    "program_info": "Информация о программе",
    "exams": "Экзамены и баллы",
    "curriculum": "Учебный план",
    "career": "Карьера",
    "advantages": "Преимущества",
    "admission": "Поступление",
    "specializations": "Специализации",
    "compare": "Сравнение программ",
    "choice": "Выбор направления",
    "abbreviations": "Аббревиатуры",
}

def get_stats():
    from collections import Counter
    cats = Counter(q['category'] for q in GOLDEN_SET)
    print(f"Total: {len(GOLDEN_SET)}")
    for cat, count in sorted(cats.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")

if __name__ == '__main__':
    get_stats()
