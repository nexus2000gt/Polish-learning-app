# -*- coding: utf-8 -*-

import io
import json
import random
import re
import hashlib
import tempfile
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import html

try:
    from gtts import gTTS
    GTTS_OK = True
except Exception:
    GTTS_OK = False

try:
    import speech_recognition as sr
    SR_OK = True
except Exception:
    SR_OK = False


POINTS_FILE = Path("polish_learning_points.json")
LEVELS = ["A1", "A2", "B1", "B2", "C1"]

LANGS = {
    "en": "English",
    "es": "Español",
    "ru": "Русский",
}

UI = {
    "en": {
        "title": "Polish Learning App (A1-C1)",
        "subtitle": "Vocabulary, phrases, grammar, declensions, prepositions, flashcards, quiz, listening, speaking and games",
        "language": "UI language",
        "profile": "Profile",
        "points": "Points",
        "level": "Level",
        "topic": "Topic",
        "module": "Module",
        "save": "Save profile",
        "saved": "Saved.",
        "load_profile": "Load profile",
        "show": "Show answer",
        "next": "Next",
        "prev": "Previous",
        "shuffle": "Shuffle",
        "check": "Check",
        "new_quiz": "Generate new quiz",
        "correct": "Correct!",
        "wrong": "Try again.",
        "score": "Score",
        "meaning": "Meaning",
        "listen": "Listen",
        "target_phrase": "Target phrase",
        "recognized": "Recognized speech",
        "record": "Record pronunciation",
        "analyze": "Analyze pronunciation",
        "no_audio": "Please record audio first.",
        "speech_missing": "SpeechRecognition is not installed. Run: py -m pip install SpeechRecognition",
        "speech_failed": "I could not recognize the audio. Try again in a quiet place.",
        "audio_input_missing": "Your Streamlit version does not support audio recording. Run: py -m pip install --upgrade streamlit",
        "pronunciation_score": "Pronunciation score",
        "excellent": "Excellent pronunciation.",
        "good": "Good. Try to make the endings clearer.",
        "practice_more": "Keep practicing. Listen again and repeat slowly.",
        "grammar_focus": "Grammar focus",
        "quick_practice": "Quick practice",
        "cases": "Cases",
        "declension_note": "Simplified learning model. Polish has many irregular forms, so learn common phrases together with the case.",
        "choose_word": "Choose a word",
        "choose_case": "Choose a case",
        "write_form": "Write the case form",
        "expected": "Expected form",
        "memory": "Memory",
        "word_order": "Word order",
        "missing_word": "Missing word",
        "new_round": "New round",
        "your_answer": "Your answer",
        "modules": {
            "vocab": "Vocabulary",
            "phrases": "Phrases",
            "grammar": "Grammar",
            "declensions": "Declensions",
            "prepositions": "Prepositions",
            "flashcards": "Flashcards",
            "quiz": "Quiz",
            "listening": "Listening",
            "speaking": "Speaking",
            "games": "Games",
        },
    },
    "es": {
        "title": "App de aprendizaje de polaco (A1-C1)",
        "subtitle": "Vocabulario, frases, gramática, declinaciones, preposiciones, tarjetas, cuestionario, escucha, práctica oral y juegos",
        "language": "Idioma de la interfaz",
        "profile": "Perfil",
        "points": "Puntos",
        "level": "Nivel",
        "topic": "Tema",
        "module": "Módulo",
        "save": "Guardar perfil",
        "saved": "Guardado.",
        "load_profile": "Cargar perfil",
        "show": "Mostrar respuesta",
        "next": "Siguiente",
        "prev": "Anterior",
        "shuffle": "Mezclar",
        "check": "Comprobar",
        "new_quiz": "Generar nuevo cuestionario",
        "correct": "¡Correcto!",
        "wrong": "Inténtalo de nuevo.",
        "score": "Puntuación",
        "meaning": "Significado",
        "listen": "Escuchar",
        "target_phrase": "Frase objetivo",
        "recognized": "Texto reconocido",
        "record": "Grabar pronunciación",
        "analyze": "Analizar pronunciación",
        "no_audio": "Primero graba un audio.",
        "speech_missing": "SpeechRecognition no está instalado. Ejecuta: py -m pip install SpeechRecognition",
        "speech_failed": "No pude reconocer el audio. Intenta otra vez en un lugar tranquilo.",
        "audio_input_missing": "Tu versión de Streamlit no soporta grabación de audio. Ejecuta: py -m pip install --upgrade streamlit",
        "pronunciation_score": "Puntuación de pronunciación",
        "excellent": "Pronunciación excelente.",
        "good": "Bien. Intenta pronunciar las terminaciones con más claridad.",
        "practice_more": "Sigue practicando. Escucha de nuevo y repite lentamente.",
        "grammar_focus": "Enfoque gramatical",
        "quick_practice": "Práctica rápida",
        "cases": "Casos",
        "declension_note": "Modelo simplificado de aprendizaje. El polaco tiene muchas formas irregulares, por eso conviene aprender frases comunes junto con el caso.",
        "choose_word": "Elige una palabra",
        "choose_case": "Elige un caso",
        "write_form": "Escribe la forma del caso",
        "expected": "Forma esperada",
        "memory": "Memoria",
        "word_order": "Orden de palabras",
        "missing_word": "Palabra faltante",
        "new_round": "Nueva ronda",
        "your_answer": "Tu respuesta",
        "modules": {
            "vocab": "Vocabulario",
            "phrases": "Frases",
            "grammar": "Gramática",
            "declensions": "Declinaciones",
            "prepositions": "Preposiciones",
            "flashcards": "Tarjetas",
            "quiz": "Cuestionario",
            "listening": "Escucha",
            "speaking": "Práctica oral",
            "games": "Juegos",
        },
    },
    "ru": {
        "title": "Польский язык (A1-C1)",
        "subtitle": "Лексика, фразы, грамматика, склонения, предлоги, карточки, викторина, аудирование, произношение и игры",
        "language": "Язык интерфейса",
        "profile": "Профиль",
        "points": "Очки",
        "level": "Уровень",
        "topic": "Тема",
        "module": "Раздел",
        "save": "Сохранить профиль",
        "saved": "Сохранено.",
        "load_profile": "Загрузить профиль",
        "show": "Показать ответ",
        "next": "Следующий",
        "prev": "Предыдущий",
        "shuffle": "Перемешать",
        "check": "Проверить",
        "new_quiz": "Создать новую викторину",
        "correct": "Верно!",
        "wrong": "Попробуйте снова.",
        "score": "Счет",
        "meaning": "Значение",
        "listen": "Слушать",
        "target_phrase": "Целевая фраза",
        "recognized": "Распознанный текст",
        "record": "Записать произношение",
        "analyze": "Проанализировать произношение",
        "no_audio": "Сначала запишите аудио.",
        "speech_missing": "SpeechRecognition не установлен. Выполните: py -m pip install SpeechRecognition",
        "speech_failed": "Не удалось распознать аудио. Попробуйте снова в тихом месте.",
        "audio_input_missing": "Ваша версия Streamlit не поддерживает запись аудио. Выполните: py -m pip install --upgrade streamlit",
        "pronunciation_score": "Оценка произношения",
        "excellent": "Отличное произношение.",
        "good": "Хорошо. Постарайтесь четче произносить окончания.",
        "practice_more": "Продолжайте практиковаться. Прослушайте снова и повторите медленно.",
        "grammar_focus": "Грамматический фокус",
        "quick_practice": "Быстрая практика",
        "cases": "Падежи",
        "declension_note": "Упрощенная учебная модель. В польском много неправильных форм, поэтому лучше учить частые фразы вместе с падежом.",
        "choose_word": "Выберите слово",
        "choose_case": "Выберите падеж",
        "write_form": "Напишите форму падежа",
        "expected": "Ожидаемая форма",
        "memory": "Память",
        "word_order": "Порядок слов",
        "missing_word": "Пропущенное слово",
        "new_round": "Новая раунд",
        "your_answer": "Ваш ответ",
        "modules": {
            "vocab": "Лексика",
            "phrases": "Фразы",
            "grammar": "Грамматика",
            "declensions": "Склонения",
            "prepositions": "Предлоги",
            "flashcards": "Карточки",
            "quiz": "Викторина",
            "listening": "Аудирование",
            "speaking": "Произношение",
            "games": "Игры",
        },
    },
}


TOPIC_LABELS = {
    "introductions": {"en": "Introductions", "es": "Presentaciones", "ru": "Знакомство"},
    "family": {"en": "Family", "es": "Familia", "ru": "Семья"},
    "food": {"en": "Food", "es": "Comida", "ru": "Еда"},
    "travel": {"en": "Travel", "es": "Viajes", "ru": "Путешествия"},
    "shopping": {"en": "Shopping", "es": "Compras", "ru": "Покупки"},
    "health": {"en": "Health", "es": "Salud", "ru": "Здоровье"},
    "work": {"en": "Work", "es": "Trabajo", "ru": "Работа"},
    "education": {"en": "Education", "es": "Educación", "ru": "Образование"},
    "technology": {"en": "Technology", "es": "Tecnología", "ru": "Технологии"},
    "culture": {"en": "Culture", "es": "Cultura", "ru": "Культура"},
}


LEVEL_GRAMMAR = {
    "A1": {
        "en": "Present tense basics, gender and simple SVO word order.",
        "es": "Presente básico, género y orden simple SVO.",
        "ru": "Основы настоящего времени, род и простой порядок слов SVO.",
    },
    "A2": {
        "en": "Aspect basics, negation, accusative and genitive in frequent patterns.",
        "es": "Aspecto básico, negación, acusativo y genitivo en patrones frecuentes.",
        "ru": "Основы вида глагола, отрицание, винительный и родительный падежи в частых моделях.",
    },
    "B1": {
        "en": "Past and future detail, motion verbs, conjunctions and subordinate clauses.",
        "es": "Pasado y futuro con más detalle, verbos de movimiento, conjunciones y subordinadas.",
        "ru": "Прошедшее и будущее время подробнее, глаголы движения, союзы и придаточные предложения.",
    },
    "B2": {
        "en": "Advanced case usage, register control, participles and formal arguments.",
        "es": "Uso avanzado de casos, control de registro, participios y argumentación formal.",
        "ru": "Продвинутое употребление падежей, контроль регистра, причастия и формальная аргументация.",
    },
    "C1": {
        "en": "Nuanced style, idioms, passive constructions, precision and rhetorical flow.",
        "es": "Estilo matizado, modismos, pasiva, precisión y fluidez retórica.",
        "ru": "Стилистические нюансы, идиомы, пассивные конструкции, точность и риторическая связность.",
    },
}


BASE_TOPIC_DATA = {
    "introductions": {
        "vocab": [
            ("cześć", "hi", "hola", "привет", "👋"),
            ("nazywam się", "my name is", "me llamo", "меня зовут", "🪪"),
            ("miło mi", "nice to meet you", "encantado/a", "приятно познакомиться", "😊"),
        ],
        "phrases": [
            ("Mam na imię Anna.", "My name is Anna.", "Me llamo Anna.", "Меня зовут Анна."),
            ("Skąd jesteś?", "Where are you from?", "¿De dónde eres?", "Откуда ты?"),
        ],
        "prepositions": [
            ("z + Genitive", "Jestem z Polski.", "I am from Poland.", "Soy de Polonia.", "Я из Польши."),
            ("w + Locative", "Mieszkam w Warszawie.", "I live in Warsaw.", "Vivo en Varsovia.", "Я живу в Варшаве."),
        ],
    },
    "family": {
        "vocab": [
            ("rodzina", "family", "familia", "семья", "👨‍👩‍👧‍👦"),
            ("brat", "brother", "hermano", "брат", "👦"),
            ("siostra", "sister", "hermana", "сестра", "👧"),
        ],
        "phrases": [
            ("Mam dużą rodzinę.", "I have a big family.", "Tengo una familia grande.", "У меня большая семья."),
            ("To jest mój brat.", "This is my brother.", "Este es mi hermano.", "Это мой брат."),
        ],
        "prepositions": [
            ("u + Genitive", "Jestem u babci.", "I am at grandma's place.", "Estoy en casa de mi abuela.", "Я у бабушки."),
            ("z + Instrumental", "Idę z siostrą.", "I am going with my sister.", "Voy con mi hermana.", "Я иду с сестрой."),
        ],
    },
    "food": {
        "vocab": [
            ("chleb", "bread", "pan", "хлеб", "🍞"),
            ("jabłko", "apple", "manzana", "яблоко", "🍎"),
            ("woda", "water", "agua", "вода", "💧"),
        ],
        "phrases": [
            ("Poproszę wodę.", "Water, please.", "Agua, por favor.", "Воду, пожалуйста."),
            ("Lubię polskie jedzenie.", "I like Polish food.", "Me gusta la comida polaca.", "Мне нравится польская еда."),
        ],
        "prepositions": [
            ("na + Accusative", "Idziemy na obiad.", "We are going for lunch.", "Vamos a comer.", "Мы идем на обед."),
            ("do + Genitive", "Idę do restauracji.", "I am going to a restaurant.", "Voy al restaurante.", "Я иду в ресторан."),
        ],
    },
    "travel": {
        "vocab": [
            ("pociąg", "train", "tren", "поезд", "🚆"),
            ("lotnisko", "airport", "aeropuerto", "аэропорт", "✈️"),
            ("bilet", "ticket", "billete", "билет", "🎫"),
        ],
        "phrases": [
            ("Gdzie jest dworzec?", "Where is the station?", "¿Dónde está la estación?", "Где вокзал?"),
            ("Kupuję bilet do Krakowa.", "I am buying a ticket to Kraków.", "Compro un billete a Cracovia.", "Я покупаю билет до Кракова."),
        ],
        "prepositions": [
            ("do + Genitive", "Jadę do Gdańska.", "I am going to Gdańsk.", "Voy a Gdansk.", "Я еду в Гданьск."),
            ("z + Genitive", "Wracam z pracy.", "I return from work.", "Vuelvo del trabajo.", "Я возвращаюсь с работы."),
        ],
    },
    "shopping": {
        "vocab": [
            ("sklep", "shop", "tienda", "магазин", "🛒"),
            ("cena", "price", "precio", "цена", "💲"),
            ("paragon", "receipt", "recibo", "чек", "🧾"),
        ],
        "phrases": [
            ("Ile to kosztuje?", "How much is it?", "¿Cuánto cuesta?", "Сколько это стоит?"),
            ("Poproszę paragon.", "Receipt, please.", "El recibo, por favor.", "Чек, пожалуйста."),
        ],
        "prepositions": [
            ("w + Locative", "Jestem w sklepie.", "I am in the shop.", "Estoy en la tienda.", "Я в магазине."),
            ("za + Accusative", "Płacę za zakupy.", "I pay for shopping.", "Pago por las compras.", "Я плачу за покупки."),
        ],
    },
    "health": {
        "vocab": [
            ("lekarz", "doctor", "médico", "врач", "🩺"),
            ("apteka", "pharmacy", "farmacia", "аптека", "💊"),
            ("ból", "pain", "dolor", "боль", "🤕"),
        ],
        "phrases": [
            ("Boli mnie głowa.", "My head hurts.", "Me duele la cabeza.", "У меня болит голова."),
            ("Potrzebuję lekarza.", "I need a doctor.", "Necesito un médico.", "Мне нужен врач."),
        ],
        "prepositions": [
            ("do + Genitive", "Idę do lekarza.", "I am going to the doctor.", "Voy al médico.", "Я иду к врачу."),
            ("na + Accusative", "Idę na badanie.", "I am going for an examination.", "Voy a una revisión.", "Я иду на обследование."),
        ],
    },
    "work": {
        "vocab": [
            ("praca", "work", "trabajo", "работа", "💼"),
            ("biuro", "office", "oficina", "офис", "🏢"),
            ("spotkanie", "meeting", "reunión", "встреча", "📅"),
        ],
        "phrases": [
            ("Mam dziś spotkanie.", "I have a meeting today.", "Tengo una reunión hoy.", "У меня сегодня встреча."),
            ("Pracuję w biurze.", "I work in an office.", "Trabajo en una oficina.", "Я работаю в офисе."),
        ],
        "prepositions": [
            ("od...do...", "Pracuję od 9 do 17.", "I work from 9 to 5.", "Trabajo de 9 a 17.", "Я работаю с 9 до 17."),
            ("w + Locative", "Spotkanie jest w sali A.", "The meeting is in room A.", "La reunión es en la sala A.", "Встреча в комнате A."),
        ],
    },
    "education": {
        "vocab": [
            ("szkoła", "school", "escuela", "школа", "🏫"),
            ("nauczyciel", "teacher", "profesor/a", "учитель", "👩‍🏫"),
            ("egzamin", "exam", "examen", "экзамен", "📝"),
        ],
        "phrases": [
            ("Uczę się polskiego.", "I study Polish.", "Estudio polaco.", "Я учу польский."),
            ("Jutro mam egzamin.", "I have an exam tomorrow.", "Mañana tengo examen.", "Завтра у меня экзамен."),
        ],
        "prepositions": [
            ("na + Accusative", "Idę na lekcję.", "I am going to class.", "Voy a clase.", "Я иду на урок."),
            ("po + Locative", "Po lekcji idę do domu.", "After class I go home.", "Después de clase voy a casa.", "После урока я иду домой."),
        ],
    },
    "technology": {
        "vocab": [
            ("komputer", "computer", "ordenador", "компьютер", "💻"),
            ("telefon", "phone", "teléfono", "телефон", "📱"),
            ("internet", "internet", "internet", "интернет", "🌐"),
        ],
        "phrases": [
            ("Nie działa internet.", "The internet is not working.", "No funciona internet.", "Интернет не работает."),
            ("Wyślę ci wiadomość.", "I will send you a message.", "Te enviaré un mensaje.", "Я отправлю тебе сообщение."),
        ],
        "prepositions": [
            ("na + Locative", "Pracuję na komputerze.", "I work on a computer.", "Trabajo en el ordenador.", "Я работаю на компьютере."),
            ("przez + Accusative", "Rozmawiam przez telefon.", "I talk on the phone.", "Hablo por teléfono.", "Я говорю по телефону."),
        ],
    },
    "culture": {
        "vocab": [
            ("muzeum", "museum", "museo", "музей", "🏛️"),
            ("film", "film", "película", "фильм", "🎬"),
            ("muzyka", "music", "música", "музыка", "🎵"),
        ],
        "phrases": [
            ("Lubię polską muzykę.", "I like Polish music.", "Me gusta la música polaca.", "Мне нравится польская музыка."),
            ("Idziemy do muzeum.", "We are going to the museum.", "Vamos al museo.", "Мы идем в музей."),
        ],
        "prepositions": [
            ("do + Genitive", "Idę do kina.", "I am going to the cinema.", "Voy al cine.", "Я иду в кино."),
            ("o + Locative", "Czytamy o historii.", "We read about history.", "Leemos sobre historia.", "Мы читаем об истории."),
        ],
    },
}


CASE_DATA = [
    {
        "case": "Nominative",
        "pl": "Mianownik",
        "questions": "kto? co?",
        "en": "Subject or dictionary form",
        "es": "Sujeto o forma de diccionario",
        "ru": "Подлежащее или словарная форма",
        "example": "To jest dom.",
    },
    {
        "case": "Genitive",
        "pl": "Dopełniacz",
        "questions": "kogo? czego?",
        "en": "Possession, absence, quantity, after do, bez, od, dla",
        "es": "Posesión, ausencia, cantidad, después de do, bez, od, dla",
        "ru": "Принадлежность, отсутствие, количество, после do, bez, od, dla",
        "example": "Nie mam chleba. Idę do domu.",
    },
    {
        "case": "Dative",
        "pl": "Celownik",
        "questions": "komu? czemu?",
        "en": "Indirect object, giving, helping",
        "es": "Objeto indirecto, dar, ayudar",
        "ru": "Косвенное дополнение, давать, помогать",
        "example": "Pomagam mamie.",
    },
    {
        "case": "Accusative",
        "pl": "Biernik",
        "questions": "kogo? co?",
        "en": "Direct object or movement direction",
        "es": "Objeto directo o dirección de movimiento",
        "ru": "Прямое дополнение или направление движения",
        "example": "Lubię kawę. Idę na spotkanie.",
    },
    {
        "case": "Instrumental",
        "pl": "Narzędnik",
        "questions": "z kim? z czym?",
        "en": "With, by means of, identity after jestem",
        "es": "Con, por medio de, identidad después de jestem",
        "ru": "С кем, чем, роль после jestem",
        "example": "Jadę tramwajem. Jestem analitykiem.",
    },
    {
        "case": "Locative",
        "pl": "Miejscownik",
        "questions": "o kim? o czym?",
        "en": "Location or topic after w, na, o, po",
        "es": "Ubicación o tema después de w, na, o, po",
        "ru": "Место или тема после w, na, o, po",
        "example": "Jestem w domu. Mówię o pracy.",
    },
    {
        "case": "Vocative",
        "pl": "Wołacz",
        "questions": "o!",
        "en": "Direct address",
        "es": "Llamada directa",
        "ru": "Обращение",
        "example": "Mamo! Bracie!",
    },
]

CASE_LABELS = {
    "Nominative": {"en": "Nominative", "es": "Nominativo", "ru": "Именительный"},
    "Genitive": {"en": "Genitive", "es": "Genitivo", "ru": "Родительный"},
    "Dative": {"en": "Dative", "es": "Dativo", "ru": "Дательный"},
    "Accusative": {"en": "Accusative", "es": "Acusativo", "ru": "Винительный"},
    "Instrumental": {"en": "Instrumental", "es": "Instrumental", "ru": "Творительный"},
    "Locative": {"en": "Locative", "es": "Locativo", "ru": "Местный"},
    "Vocative": {"en": "Vocative", "es": "Vocativo", "ru": "Звательный"},
}

PREPOSITIONS = [
    ("w", "Locative or Accusative", "in, into", "w domu, w biurze, w stronę miasta"),
    ("na", "Locative or Accusative", "on, at, to", "na spotkaniu, na spotkanie"),
    ("do", "Genitive", "to, into", "do szkoły, do Polski"),
    ("z", "Instrumental or Genitive", "with or from", "z siostrą, z pracy"),
    ("od", "Genitive", "from, since", "od mamy, od poniedziałku"),
    ("o", "Locative or Accusative", "about, at", "o filmie, o ósmej"),
    ("po", "Locative or Accusative", "after, for", "po pracy, po chleb"),
    ("bez", "Genitive", "without", "bez cukru"),
    ("dla", "Genitive", "for", "dla ciebie"),
    ("przez", "Accusative", "through, by, for", "przez telefon"),
]

DECLENSION_OVERRIDES = {
    "mama": ["mama", "mamy", "mamie", "mamę", "mamą", "mamie", "mamo"],
    "brat": ["brat", "brata", "bratu", "brata", "bratem", "bracie", "bracie"],
    "rodzina": ["rodzina", "rodziny", "rodzinie", "rodzinę", "rodziną", "rodzinie", "rodzino"],
    "siostra": ["siostra", "siostry", "siostrze", "siostrę", "siostrą", "siostrze", "siostro"],
    "chleb": ["chleb", "chleba", "chlebowi", "chleb", "chlebem", "chlebie", "chlebie"],
    "jabłko": ["jabłko", "jabłka", "jabłku", "jabłko", "jabłkiem", "jabłku", "jabłko"],
    "woda": ["woda", "wody", "wodzie", "wodę", "wodą", "wodzie", "wodo"],
    "pociąg": ["pociąg", "pociągu", "pociągowi", "pociąg", "pociągiem", "pociągu", "pociągu"],
    "lotnisko": ["lotnisko", "lotniska", "lotnisku", "lotnisko", "lotniskiem", "lotnisku", "lotnisko"],
    "bilet": ["bilet", "biletu", "biletowi", "bilet", "biletem", "bilecie", "bilecie"],
    "sklep": ["sklep", "sklepu", "sklepowi", "sklep", "sklepem", "sklepie", "sklepie"],
    "cena": ["cena", "ceny", "cenie", "cenę", "ceną", "cenie", "ceno"],
    "paragon": ["paragon", "paragonu", "paragonowi", "paragon", "paragonem", "paragonie", "paragonie"],
    "lekarz": ["lekarz", "lekarza", "lekarzowi", "lekarza", "lekarzem", "lekarzu", "lekarzu"],
    "apteka": ["apteka", "apteki", "aptece", "aptekę", "apteką", "aptece", "apteko"],
    "ból": ["ból", "bólu", "bólowi", "ból", "bólem", "bólu", "bólu"],
    "praca": ["praca", "pracy", "pracy", "pracę", "pracą", "pracy", "praco"],
    "biuro": ["biuro", "biura", "biuru", "biuro", "biurem", "biurze", "biuro"],
    "spotkanie": ["spotkanie", "spotkania", "spotkaniu", "spotkanie", "spotkaniem", "spotkaniu", "spotkanie"],
    "szkoła": ["szkoła", "szkoły", "szkole", "szkołę", "szkołą", "szkole", "szkoło"],
    "nauczyciel": ["nauczyciel", "nauczyciela", "nauczycielowi", "nauczyciela", "nauczycielem", "nauczycielu", "nauczycielu"],
    "egzamin": ["egzamin", "egzaminu", "egzaminowi", "egzamin", "egzaminem", "egzaminie", "egzaminie"],
    "komputer": ["komputer", "komputera", "komputerowi", "komputer", "komputerem", "komputerze", "komputerze"],
    "telefon": ["telefon", "telefonu", "telefonowi", "telefon", "telefonem", "telefonie", "telefonie"],
    "internet": ["internet", "internetu", "internetowi", "internet", "internetem", "internecie", "internecie"],
    "muzeum": ["muzeum", "muzeum", "muzeum", "muzeum", "muzeum", "muzeum", "muzeum"],
    "film": ["film", "filmu", "filmowi", "film", "filmem", "filmie", "filmie"],
    "muzyka": ["muzyka", "muzyki", "muzyce", "muzykę", "muzyką", "muzyce", "muzyko"],
}

VERB_PATTERNS = {
    "być": {
        "ja": "jestem",
        "ty": "jesteś",
        "on/ona/ono": "jest",
        "my": "jesteśmy",
        "wy": "jesteście",
        "oni/one": "są",
    },
    "mieć": {
        "ja": "mam",
        "ty": "masz",
        "on/ona/ono": "ma",
        "my": "mamy",
        "wy": "macie",
        "oni/one": "mają",
    },
    "pracować": {
        "ja": "pracuję",
        "ty": "pracujesz",
        "on/ona/ono": "pracuje",
        "my": "pracujemy",
        "wy": "pracujecie",
        "oni/one": "pracują",
    },
    "uczyć się": {
        "ja": "uczę się",
        "ty": "uczysz się",
        "on/ona/ono": "uczy się",
        "my": "uczymy się",
        "wy": "uczycie się",
        "oni/one": "uczą się",
    },
    "lubić": {
        "ja": "lubię",
        "ty": "lubisz",
        "on/ona/ono": "lubi",
        "my": "lubimy",
        "wy": "lubicie",
        "oni/one": "lubią",
    },
    "iść": {
        "ja": "idę",
        "ty": "idziesz",
        "on/ona/ono": "idzie",
        "my": "idziemy",
        "wy": "idziecie",
        "oni/one": "idą",
    },
    "jechać": {
        "ja": "jadę",
        "ty": "jedziesz",
        "on/ona/ono": "jedzie",
        "my": "jedziemy",
        "wy": "jedziecie",
        "oni/one": "jadą",
    },
}


def t(lang, key):
    return UI.get(lang, UI["en"]).get(key, key)


def topic(vocab, phrases, grammar):
    return {
        "vocab": vocab,
        "phrases": phrases,
        "grammar": grammar,
    }


def build_content():
    content = {level: {} for level in LEVELS}

    for level in LEVELS:
        for topic_key, data in BASE_TOPIC_DATA.items():
            grammar = {
                "en": f"[{level}] {LEVEL_GRAMMAR[level]['en']} Topic focus: {TOPIC_LABELS[topic_key]['en']}.",
                "es": f"[{level}] {LEVEL_GRAMMAR[level]['es']} Enfoque: {TOPIC_LABELS[topic_key]['es']}.",
                "ru": f"[{level}] {LEVEL_GRAMMAR[level]['ru']} Фокус: {TOPIC_LABELS[topic_key]['ru']}.",
            }

            item = topic(data["vocab"], data["phrases"], grammar)
            item["prepositions"] = data["prepositions"]
            content[level][topic_key] = item

    return content


CONTENT = build_content()


def normalize(text):
    text = str(text or "").lower().strip()
    text = re.sub(r"[^0-9a-zA-ZąćęłńóśźżĄĆĘŁŃÓŚŹŻа-яА-ЯёЁ\s]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text)


def normalize_profile_name(profile):
    profile = str(profile or "").strip()
    return profile if profile else "guest"


def grammar_text(data, lang):
    grammar = data.get("grammar", "")

    if isinstance(grammar, dict):
        return grammar.get(lang, grammar.get("en", ""))

    return str(grammar)


def ui_trans(row, lang):
    index = {
        "en": 1,
        "es": 2,
        "ru": 3,
    }.get(lang, 1)

    return row[index]


def load_points():
    if not POINTS_FILE.exists():
        return {}

    try:
        data = json.loads(POINTS_FILE.read_text(encoding="utf-8"))
        clean = {}

        for key, value in data.items():
            profile = normalize_profile_name(key)

            if isinstance(value, dict):
                clean[profile] = {
                    "points": int(value.get("points", 0)),
                    "claimed_rewards": list(value.get("claimed_rewards", [])),
                }
            else:
                clean[profile] = {
                    "points": int(value),
                    "claimed_rewards": [],
                }

        return clean

    except Exception:
        return {}


def save_points(data):
    POINTS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def get_profile_data(profile):
    profile = normalize_profile_name(profile)
    database = load_points()

    if profile not in database:
        database[profile] = {
            "points": 0,
            "claimed_rewards": [],
        }
        save_points(database)

    database[profile].setdefault("points", 0)
    database[profile].setdefault("claimed_rewards", [])

    return database[profile]


def award_points_once(profile, reward_id, amount):
    profile = normalize_profile_name(profile)
    database = load_points()

    entry = database.get(
        profile,
        {
            "points": 0,
            "claimed_rewards": [],
        },
    )

    claimed = set(entry.get("claimed_rewards", []))

    if reward_id in claimed:
        return False

    claimed.add(reward_id)
    entry["points"] = int(entry.get("points", 0)) + int(amount)
    entry["claimed_rewards"] = sorted(claimed)[-1000:]

    database[profile] = entry
    save_points(database)

    return True


def ensure_state():
    defaults = {
        "fi": 0,
        "show_ans": False,
        "quiz_sig": "",
        "quiz_payload": [],
        "memory_sig": "",
        "memory_payload": [],
        "cloze_sig": "",
        "cloze_masked": "",
        "cloze_answer": "",
        "cloze_options": [],
        "order_sig": "",
        "order_scrambled": [],
        "order_answer": "",
        "speaking_sig": "",
        "speaking_target": "",
        "speaking_target_type": "",
        "listen_index": 0,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def color_for_index(index):
    return ["blue", "red", "yellow", "green"][index % 4]


def inject_color_css():
    st.markdown(
        """
        <style>
        :root {
            --pl-blue: #22468f;
            --pl-red: #e30b4f;
            --pl-yellow: #ffc400;
            --pl-green: #28b463;
            --pl-ink: #0d2242;
            --pl-bg: #f2f7fb;
            --pl-card: #ffffff;
        }

        html, body, .stApp {
            background: var(--pl-bg) !important;
            color: var(--pl-ink) !important;
        }

        .main .block-container {
            padding-top: 1.2rem;
        }

        section[data-testid="stSidebar"] {
            background: #254487 !important;
        }

        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] .stMarkdown,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: #ffffff !important;
        }

        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea,
        section[data-testid="stSidebar"] select,
        section[data-testid="stSidebar"] option,
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] [data-baseweb="select"] input,
        section[data-testid="stSidebar"] [data-baseweb="input"] input {
            background: #ffffff !important;
            color: #0d2242 !important;
            -webkit-text-fill-color: #0d2242 !important;
        }

        section[data-testid="stSidebar"] [data-baseweb="select"] span,
        section[data-testid="stSidebar"] [data-baseweb="select"] div {
            color: #0d2242 !important;
        }

        div[role="listbox"],
        div[role="listbox"] *,
        ul[role="listbox"],
        ul[role="listbox"] * {
            background: #ffffff !important;
            color: #0d2242 !important;
            -webkit-text-fill-color: #0d2242 !important;
        }

        h1 {
            color: var(--pl-red) !important;
            font-size: 2.4rem !important;
            font-weight: 800 !important;
            letter-spacing: 0 !important;
        }

        h2, h3 {
            color: var(--pl-blue) !important;
            letter-spacing: 0 !important;
        }

        main p, main label, main span, main div,
        [data-testid="stMarkdownContainer"],
        [data-testid="stWidgetLabel"],
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] label p,
        [data-testid="stRadio"] label span {
            color: #0d2242 !important;
        }

        main input,
        main textarea,
        main select,
        main option,
        main [data-baseweb="select"] > div,
        main [data-baseweb="select"] input,
        main [data-baseweb="input"] input {
            background: #ffffff !important;
            color: #0d2242 !important;
            -webkit-text-fill-color: #0d2242 !important;
        }

        button[data-baseweb="tab"] {
            color: #0d2242 !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #e30b4f !important;
            font-weight: 800 !important;
        }

        [data-testid="stTable"] *,
        [data-testid="stDataFrame"] * {
            color: #0d2242 !important;
        }

        .polish-card {
            background: var(--pl-card);
            border-radius: 10px;
            padding: 18px 20px;
            margin: 10px 0;
            border-left: 6px solid var(--accent);
            box-shadow: 0 4px 16px rgba(14, 42, 76, .08);
            overflow-wrap: anywhere;
        }

        .blue { --accent: var(--pl-blue); }
        .red { --accent: var(--pl-red); }
        .yellow { --accent: var(--pl-yellow); }
        .green { --accent: var(--pl-green); }

        .polish-term {
            font-size: 1.15rem;
            font-weight: 800;
            color: var(--pl-blue) !important;
        }

        .polish-translation {
            font-style: italic;
            color: #3b4a60 !important;
            margin-top: 4px;
        }

        .mini-tag {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 999px;
            background: #eef3fb;
            color: var(--pl-blue) !important;
            font-size: .78rem;
            font-weight: 700;
            margin-right: 6px;
            margin-top: 5px;
        }

        .case-pill {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 999px;
            font-weight: 800;
            background: #eef3fb;
            color: #22468f !important;
            margin: 3px 4px 3px 0;
        }

        .stButton > button {
            border-radius: 8px;
            border: 1px solid #d8e3f3;
            font-weight: 700;
            white-space: normal;
            min-height: 40px;
            background: #ffffff !important;
            color: #0d2242 !important;
        }

        .stButton > button:hover {
            border-color: var(--pl-red);
            color: var(--pl-red) !important;
        }

        section[data-testid="stSidebar"] .stButton > button {
            background: var(--pl-yellow) !important;
            border-color: var(--pl-yellow) !important;
            color: #0d2242 !important;
        }

        div[data-testid="stDataFrame"],
        div[data-testid="stTable"] {
            overflow-x: auto;
        }

        div[data-testid="stHorizontalBlock"] {
            gap: 0.75rem;
        }

        @media screen and (max-width: 768px) {
            .main .block-container {
                padding-left: 0.8rem !important;
                padding-right: 0.8rem !important;
                padding-top: 1rem !important;
            }

            h1 {
                font-size: 1.7rem !important;
                line-height: 1.15 !important;
            }

            h2 {
                font-size: 1.35rem !important;
            }

            h3 {
                font-size: 1.15rem !important;
            }

            .polish-card {
                padding: 14px 14px;
                margin: 8px 0;
                border-left-width: 5px;
            }

            .polish-term {
                font-size: 1rem;
            }

            .mini-tag {
                display: block;
                width: fit-content;
                margin-top: 6px;
            }

            div[data-testid="column"] {
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }

            div[role="radiogroup"] {
                gap: 0.25rem !important;
                flex-wrap: wrap !important;
            }

            .stButton > button {
                width: 100%;
                font-size: 0.9rem;
            }

            section[data-testid="stSidebar"] input,
            section[data-testid="stSidebar"] textarea,
            section[data-testid="stSidebar"] [data-baseweb="select"] > div,
            section[data-testid="stSidebar"] [data-baseweb="input"] input {
                background: #ffffff !important;
                color: #0d2242 !important;
                -webkit-text-fill-color: #0d2242 !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_card(title, body, color="blue"):
    st.markdown(
        f"""
        <div class="polish-card {color}">
            <div class="polish-term">{title}</div>
            <div class="polish-translation">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def speak_button(text, lang):
    safe_text = json.dumps(text)
    button_label = t(lang, "listen")

    html(
        f"""
        <button onclick='let u = new SpeechSynthesisUtterance({safe_text});
                         u.lang = "pl-PL";
                         speechSynthesis.cancel();
                         speechSynthesis.speak(u);'
                style="border:1px solid #d8e3f3;border-radius:8px;padding:8px 12px;
                       background:white;color:#22468f;font-weight:700;cursor:pointer;width:100%;">
            {button_label}
        </button>
        """,
        height=45,
    )


def audio_bytes(text):
    if not GTTS_OK:
        return None

    try:
        folder = Path(".polish_audio")
        folder.mkdir(exist_ok=True)
        audio_path = folder / f"{hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]}.mp3"

        if not audio_path.exists():
            gTTS(text=text, lang="pl").save(str(audio_path))

        return audio_path.read_bytes()

    except Exception:
        return None


def case_rows(lang):
    headers = {
        "en": {
            "case": "Case",
            "polish": "Polish",
            "questions": "Questions",
            "function": "Function",
            "example": "Example",
        },
        "es": {
            "case": "Caso",
            "polish": "Polaco",
            "questions": "Preguntas",
            "function": "Función",
            "example": "Ejemplo",
        },
        "ru": {
            "case": "Падеж",
            "polish": "Польский",
            "questions": "Вопросы",
            "function": "Функция",
            "example": "Пример",
        },
    }.get(lang, {})

    rows = []

    for row in CASE_DATA:
        rows.append(
            {
                headers["case"]: CASE_LABELS.get(row["case"], {}).get(lang, row["case"]),
                headers["polish"]: row["pl"],
                headers["questions"]: row["questions"],
                headers["function"]: row.get(lang, row["en"]),
                headers["example"]: row["example"],
            }
        )

    return rows


def localized_case_name(case_name, lang):
    return CASE_LABELS.get(case_name, {}).get(lang, case_name)


def infer_gender(word):
    word = normalize(word)

    if word.endswith("a") or word.endswith("ść") or word.endswith("ź"):
        return "feminine"

    if word.endswith("o") or word.endswith("e") or word.endswith("um"):
        return "neuter"

    if word.endswith("i") or word.endswith("y") or word.endswith("e"):
        return "plural or irregular"

    return "masculine"


def is_probable_verb(word):
    word = normalize(word)
    return word.endswith("ć") or word.endswith("ać") or word.endswith("ować") or word.endswith("ić")


def basic_declension(word):
    original = word
    word = normalize(word)

    if is_probable_verb(word):
        return None

    if word in DECLENSION_OVERRIDES:
        forms = DECLENSION_OVERRIDES[word]
        return {
            "Word": original,
            "Gender": infer_gender(word),
            "Nominative": forms[0],
            "Genitive": forms[1],
            "Dative": forms[2],
            "Accusative": forms[3],
            "Instrumental": forms[4],
            "Locative": forms[5],
            "Vocative": forms[6],
            "Note": "Stored common form.",
        }

    gender = infer_gender(word)

    if gender == "feminine":
        stem = word[:-1] if word.endswith("a") else word

        return {
            "Word": original,
            "Gender": gender,
            "Nominative": word,
            "Genitive": stem + "y",
            "Dative": stem + "ie",
            "Accusative": stem + "ę" if word.endswith("a") else word,
            "Instrumental": stem + "ą",
            "Locative": stem + "ie",
            "Vocative": stem + "o",
            "Note": "Simplified feminine pattern.",
        }

    if gender == "neuter":
        stem = word[:-1] if word.endswith(("o", "e")) else word

        return {
            "Word": original,
            "Gender": gender,
            "Nominative": word,
            "Genitive": stem + "a",
            "Dative": stem + "u",
            "Accusative": word,
            "Instrumental": stem + "em",
            "Locative": stem + "u",
            "Vocative": word,
            "Note": "Simplified neuter pattern.",
        }

    if gender == "masculine":
        return {
            "Word": original,
            "Gender": gender,
            "Nominative": word,
            "Genitive": word + "a",
            "Dative": word + "owi",
            "Accusative": word,
            "Instrumental": word + "em",
            "Locative": word + "ie",
            "Vocative": word + "u",
            "Note": "Simplified masculine pattern. Animate nouns often change accusative.",
        }

    return {
        "Word": original,
        "Gender": gender,
        "Nominative": word,
        "Genitive": "irregular or plural",
        "Dative": "irregular or plural",
        "Accusative": "irregular or plural",
        "Instrumental": "irregular or plural",
        "Locative": "irregular or plural",
        "Vocative": "irregular or plural",
        "Note": "Plural or irregular form.",
    }


def localized_declension_row(decl, lang):
    headers = {
        "en": {
            "Word": "Word",
            "Gender": "Gender",
            "Nominative": "Nominative",
            "Genitive": "Genitive",
            "Dative": "Dative",
            "Accusative": "Accusative",
            "Instrumental": "Instrumental",
            "Locative": "Locative",
            "Vocative": "Vocative",
            "Note": "Note",
        },
        "es": {
            "Word": "Palabra",
            "Gender": "Género",
            "Nominative": "Nominativo",
            "Genitive": "Genitivo",
            "Dative": "Dativo",
            "Accusative": "Acusativo",
            "Instrumental": "Instrumental",
            "Locative": "Locativo",
            "Vocative": "Vocativo",
            "Note": "Nota",
        },
        "ru": {
            "Word": "Слово",
            "Gender": "Род",
            "Nominative": "Именительный",
            "Genitive": "Родительный",
            "Dative": "Дательный",
            "Accusative": "Винительный",
            "Instrumental": "Творительный",
            "Locative": "Местный",
            "Vocative": "Звательный",
            "Note": "Примечание",
        },
    }.get(lang, {})

    return {
        headers.get(key, key): value
        for key, value in decl.items()
    }


def extract_topic_verbs(data):
    verbs = []

    for row in data["vocab"]:
        word = row[0]

        if is_probable_verb(word):
            verbs.append(word)

    phrase_text = " ".join(row[0] for row in data["phrases"]).lower()

    for verb in VERB_PATTERNS:
        if verb in phrase_text or any(normalize(row[0]) == verb for row in data["vocab"]):
            verbs.append(verb)

    return sorted(set(verbs))


def levenshtein_distance(a, b):
    a = normalize(a)
    b = normalize(b)

    if a == b:
        return 0

    if not a:
        return len(b)

    if not b:
        return len(a)

    previous = list(range(len(b) + 1))

    for i, char_a in enumerate(a, start=1):
        current = [i]

        for j, char_b in enumerate(b, start=1):
            insert_cost = current[j - 1] + 1
            delete_cost = previous[j] + 1
            replace_cost = previous[j - 1] + (char_a != char_b)
            current.append(min(insert_cost, delete_cost, replace_cost))

        previous = current

    return previous[-1]


def similarity_score(expected, recognized):
    expected_norm = normalize(expected)
    recognized_norm = normalize(recognized)

    if not expected_norm and not recognized_norm:
        return 100

    max_len = max(len(expected_norm), len(recognized_norm))

    if max_len == 0:
        return 0

    distance = levenshtein_distance(expected_norm, recognized_norm)
    score = int(round((1 - distance / max_len) * 100))

    return max(0, min(100, score))


def transcribe_polish_audio(audio_file):
    if not SR_OK:
        return None, "not_installed"

    tmp_path = None

    try:
        recognizer = sr.Recognizer()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(audio_file.getvalue())
            tmp_path = tmp.name

        with sr.AudioFile(tmp_path) as source:
            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(audio_data, language="pl-PL")
        return text, None

    except Exception:
        return None, "failed"

    finally:
        if tmp_path:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except Exception:
                pass


def module_vocab(lang, data):
    cols = st.columns(2)

    for i, row in enumerate(data["vocab"]):
        pl, en, es, ru, emoji = row

        body = (
            f"{ui_trans(row, lang)}<br>"
            f"<span class='mini-tag'>EN {en}</span>"
            f"<span class='mini-tag'>ES {es}</span>"
            f"<span class='mini-tag'>RU {ru}</span>"
        )

        with cols[i % 2]:
            render_card(f"{emoji} {pl}", body, color_for_index(i))


def module_phrases(lang, data):
    for i, phrase in enumerate(data["phrases"]):
        render_card(f"💬 {phrase[0]}", ui_trans(phrase, lang), color_for_index(i + 2))


def module_grammar(lang, data):
    render_card(t(lang, "grammar_focus"), grammar_text(data, lang), "green")

    st.subheader(t(lang, "cases"))
    st.table(case_rows(lang))

    st.subheader(t(lang, "quick_practice"))

    practice = [
        ("Mam doświadczenie ___ tej branży.", ["w", "do", "z", "od"], "w"),
        ("Szukam pracy ___ pełnym wymiarze godzin.", ["w", "na", "do", "bez"], "w"),
        ("Czekam ___ odpowiedź.", ["na", "w", "z", "o"], "na"),
        ("Idę ___ szkoły.", ["do", "w", "na", "od"], "do"),
    ]

    score = 0

    for i, (prompt, options, answer) in enumerate(practice):
        choice = st.selectbox(prompt, options, key=f"grammar_practice_{i}")

        if choice == answer:
            score += 1

    if st.button(t(lang, "check"), key="check_grammar"):
        st.info(f"{t(lang, 'score')}: {score}/{len(practice)}")


def module_declensions(lang, data):
    render_card(
        UI[lang]["modules"]["declensions"],
        t(lang, "declension_note"),
        "red",
    )

    tabs = st.tabs(
        [
            t(lang, "cases"),
            UI[lang]["modules"]["declensions"],
            UI[lang]["modules"]["prepositions"],
            "Verbs",
            t(lang, "quick_practice"),
        ]
    )

    with tabs[0]:
        st.table(case_rows(lang))

    with tabs[1]:
        rows = []

        for row in data["vocab"]:
            decl = basic_declension(row[0])

            if decl:
                rows.append(localized_declension_row(decl, lang))

        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("No noun-like vocabulary detected.")

    with tabs[2]:
        st.table(
            [
                {
                    "Preposition": prep,
                    "Case": case,
                    "Meaning": meaning,
                    "Example": example,
                }
                for prep, case, meaning, example in PREPOSITIONS
            ]
        )

        render_card(
            "w / na",
            """
            <b>w + Locative</b>: location, for example Jestem w domu.<br>
            <b>na + Locative</b>: location, for example Jestem na spotkaniu.<br>
            <b>na + Accusative</b>: movement, for example Idę na spotkanie.
            """,
            "yellow",
        )

        render_card(
            "z",
            """
            <b>z + Instrumental</b>: with, for example z siostrą.<br>
            <b>z + Genitive</b>: from, for example z pracy.
            """,
            "green",
        )

    with tabs[3]:
        verbs = extract_topic_verbs(data)

        if not verbs:
            st.info("No specific verbs detected in this topic. Here are useful examples.")

            verbs = ["być", "mieć", "pracować", "iść"]

        for verb in verbs:
            render_card(verb, "Present tense", color_for_index(len(verb)))

            if verb in VERB_PATTERNS:
                st.table(
                    [
                        {
                            "Person": person,
                            "Form": form,
                        }
                        for person, form in VERB_PATTERNS[verb].items()
                    ]
                )
            else:
                st.info("No stored pattern for this verb yet.")

    with tabs[4]:
        available_words = [
            row[0]
            for row in data["vocab"]
            if basic_declension(row[0]) is not None
        ]

        if not available_words:
            st.info("No noun-like vocabulary detected.")
            return

        selected_word = st.selectbox(
            t(lang, "choose_word"),
            available_words,
            key="declension_practice_word",
        )

        case_options = [
            "Genitive",
            "Dative",
            "Accusative",
            "Instrumental",
            "Locative",
        ]

        case_choice = st.selectbox(
            t(lang, "choose_case"),
            case_options,
            format_func=lambda case_name: localized_case_name(case_name, lang),
            key="declension_practice_case",
        )

        user_answer = st.text_input(
            f"{t(lang, 'write_form')}: {selected_word}",
            key="declension_practice_answer",
        )

        if st.button(t(lang, "check"), key="check_declension"):
            decl = basic_declension(selected_word)
            expected = decl.get(case_choice, "")

            if normalize(user_answer) == normalize(expected):
                st.success(f"{t(lang, 'correct')} {expected}")
            else:
                st.error(f"{t(lang, 'expected')}: {expected}")


def module_prepositions(lang, data):
    render_card(
        UI[lang]["modules"]["prepositions"],
        "Prepositions control case and meaning.",
        "yellow",
    )

    if "prepositions" in data:
        for i, (rule, pl_ex, en_ex, es_ex, ru_ex) in enumerate(data["prepositions"]):
            tr = {
                "en": en_ex,
                "es": es_ex,
                "ru": ru_ex,
            }[lang]

            render_card(
                rule,
                f"<b>{pl_ex}</b><br>{tr}",
                color_for_index(i),
            )

    st.subheader("General preposition table")

    st.table(
        [
            {
                "Preposition": prep,
                "Case": case,
                "Meaning": meaning,
                "Example": example,
            }
            for prep, case, meaning, example in PREPOSITIONS
        ]
    )


def module_flashcards(lang, data):
    cards = []

    for row in data["vocab"]:
        cards.append(
            {
                "front": f"{row[4]} {row[0]}",
                "back": ui_trans(row, lang),
                "speak": row[0],
            }
        )

    for row in data["phrases"]:
        cards.append(
            {
                "front": f"💬 {row[0]}",
                "back": ui_trans(row, lang),
                "speak": row[0],
            }
        )

    if not cards:
        return

    index = st.session_state.fi % len(cards)
    card = cards[index]

    render_card(card["front"], f"{index + 1}/{len(cards)}", color_for_index(index))

    col1, col2, col3, col4 = st.columns(4)

    if col1.button(t(lang, "show"), key="flash_show"):
        st.session_state.show_ans = True

    if col2.button(t(lang, "prev"), key="flash_prev"):
        st.session_state.fi = (index - 1) % len(cards)
        st.session_state.show_ans = False
        st.rerun()

    if col3.button(t(lang, "next"), key="flash_next"):
        st.session_state.fi = (index + 1) % len(cards)
        st.session_state.show_ans = False
        st.rerun()

    if col4.button(t(lang, "shuffle"), key="flash_shuffle"):
        st.session_state.fi = random.randint(0, len(cards) - 1)
        st.session_state.show_ans = False
        st.rerun()

    if st.session_state.show_ans:
        st.success(card["back"])
        speak_button(card["speak"], lang)


def make_quiz(data, lang, count=8):
    questions = []
    vocab = data["vocab"]
    phrases = data["phrases"]

    vocab_answers = [ui_trans(row, lang) for row in vocab]
    phrase_answers = [ui_trans(row, lang) for row in phrases]

    for row in vocab:
        wrong = [
            answer
            for answer in vocab_answers
            if answer != ui_trans(row, lang)
        ]

        options = random.sample(wrong, min(3, len(wrong))) + [ui_trans(row, lang)]
        random.shuffle(options)

        questions.append(
            (
                "Vocabulary",
                f"{row[4]} {row[0]} = ?",
                options,
                ui_trans(row, lang),
            )
        )

    for row in phrases:
        wrong = [
            answer
            for answer in phrase_answers
            if answer != ui_trans(row, lang)
        ]

        options = random.sample(wrong, min(3, len(wrong))) + [ui_trans(row, lang)]
        random.shuffle(options)

        questions.append(
            (
                "Phrase",
                f"💬 {row[0]}",
                options,
                ui_trans(row, lang),
            )
        )

    random.shuffle(questions)

    return questions[:count]


def module_quiz(lang, data, profile, level, topic_name):
    quiz_sig = hashlib.sha1(
        f"{lang}|{level}|{topic_name}".encode("utf-8")
    ).hexdigest()[:12]

    if st.session_state.quiz_sig != quiz_sig or not st.session_state.quiz_payload:
        st.session_state.quiz_payload = make_quiz(data, lang)
        st.session_state.quiz_sig = quiz_sig

    if st.button(t(lang, "new_quiz"), key=f"new_quiz_{quiz_sig}"):
        st.session_state.quiz_payload = make_quiz(data, lang)
        st.rerun()

    answers = {}

    for i, (kind, prompt, options, answer) in enumerate(st.session_state.quiz_payload):
        st.markdown(f"**{i + 1}. {prompt}**")

        answers[i] = st.radio(
            kind,
            options,
            key=f"quiz_{quiz_sig}_{i}",
            label_visibility="collapsed",
        )

    if st.button(t(lang, "check"), key=f"check_quiz_{quiz_sig}"):
        score = sum(
            1
            for i, question in enumerate(st.session_state.quiz_payload)
            if answers[i] == question[3]
        )

        st.success(f"{t(lang, 'score')}: {score}/{len(st.session_state.quiz_payload)}")

        if score == len(st.session_state.quiz_payload):
            reward_id = f"quiz:{lang}:{level}:{topic_name}"

            if award_points_once(profile, reward_id, 10):
                st.success(f"{t(lang, 'correct')} +10 {t(lang, 'points')}")
            else:
                st.info(t(lang, "correct"))

        for i, question in enumerate(st.session_state.quiz_payload):
            if answers[i] != question[3]:
                st.warning(f"{i + 1}. Correct answer: {question[3]}")


def module_listening(lang, data, profile):
    items = data["phrases"] + [
        (row[0], row[1], row[2], row[3])
        for row in data["vocab"]
    ]

    if not items:
        st.info("No listening items for this topic.")
        return

    index = st.session_state.listen_index % len(items)
    item = items[index]

    render_card(
        UI[lang]["modules"]["listening"],
        "Listen, then type the Polish word or sentence.",
        "red",
    )

    audio = audio_bytes(item[0])

    if audio:
        st.audio(audio, format="audio/mp3")
    else:
        speak_button(item[0], lang)

    typed = st.text_input(
        "Polish answer",
        key=f"listen_answer_{index}",
    )

    col1, col2 = st.columns(2)

    if col1.button(t(lang, "check"), key=f"listen_check_{index}"):
        if normalize(typed) == normalize(item[0]):
            reward_id = f"listening:{normalize(item[0])}"

            if award_points_once(profile, reward_id, 2):
                st.success(f"{t(lang, 'correct')} +2 {t(lang, 'points')}")
            else:
                st.info(t(lang, "correct"))
        else:
            st.error(f"Answer: {item[0]}")

    if col2.button(t(lang, "next"), key="listen_next"):
        st.session_state.listen_index = (index + 1) % len(items)
        st.rerun()

    st.caption(f"{t(lang, 'meaning')}: {ui_trans(item, lang)}")


def get_speaking_target(data, target_type):
    if target_type == "word":
        return random.choice(data["vocab"])[0]

    return random.choice(data["phrases"])[0]


def module_speaking(lang, data, profile, level, topic_name):
    render_card(
        UI[lang]["modules"]["speaking"],
        "Listen to the Polish phrase or word, record yourself, then let the app compare your pronunciation.",
        "green",
    )

    target_type_label = st.radio(
        "Practice type",
        ["Word", "Phrase"],
        horizontal=True,
        key="speaking_target_type_radio",
    )

    target_type = "word" if target_type_label == "Word" else "phrase"

    speaking_sig = hashlib.sha1(
        f"{level}|{topic_name}|{target_type}".encode("utf-8")
    ).hexdigest()[:12]

    if (
        st.session_state.speaking_sig != speaking_sig
        or not st.session_state.speaking_target
        or st.session_state.speaking_target_type != target_type
    ):
        st.session_state.speaking_target = get_speaking_target(data, target_type)
        st.session_state.speaking_sig = speaking_sig
        st.session_state.speaking_target_type = target_type

    target = st.session_state.speaking_target

    render_card("🇵🇱", target, "blue")
    speak_button(target, lang)

    if st.button("New target", key="new_speaking_target"):
        st.session_state.speaking_target = get_speaking_target(data, target_type)
        st.rerun()

    if not hasattr(st, "audio_input"):
        st.warning(t(lang, "audio_input_missing"))
        return

    audio_file = st.audio_input(
        t(lang, "record"),
        key=f"speaking_audio_{speaking_sig}_{hashlib.sha1(target.encode('utf-8')).hexdigest()[:8]}",
    )

    if st.button(t(lang, "analyze"), key="analyze_pronunciation"):
        if audio_file is None:
            st.warning(t(lang, "no_audio"))
            return

        if not SR_OK:
            st.warning(t(lang, "speech_missing"))
            return

        recognized, error = transcribe_polish_audio(audio_file)

        if error or not recognized:
            st.error(t(lang, "speech_failed"))
            return

        score = similarity_score(target, recognized)

        st.write(f"**{t(lang, 'recognized')}:** {recognized}")
        st.write(f"**{t(lang, 'pronunciation_score')}:** {score}/100")

        if score >= 85:
            st.success(t(lang, "excellent"))
            reward_id = f"speaking:{normalize(target)}"
            award_points_once(profile, reward_id, 3)
        elif score >= 65:
            st.info(t(lang, "good"))
        else:
            st.warning(t(lang, "practice_more"))


def reset_memory(data, lang, game_sig):
    pairs = random.sample(data["vocab"], min(4, len(data["vocab"])))
    cards = []

    for pair_id, row in enumerate(pairs):
        cards.append(
            {
                "id": pair_id,
                "text": row[0],
            }
        )
        cards.append(
            {
                "id": pair_id,
                "text": ui_trans(row, lang),
            }
        )

    random.shuffle(cards)

    st.session_state.memory_payload = cards
    st.session_state.memory_sig = game_sig


def game_memory(lang, data, profile, game_sig):
    round_key = f"memory_round_{game_sig}"

    if round_key not in st.session_state:
        st.session_state[round_key] = 0

    if st.session_state.memory_sig != game_sig or not st.session_state.memory_payload:
        reset_memory(data, lang, game_sig)

    st.subheader(t(lang, "memory"))
    st.caption("Match Polish words with their translations.")

    picked_key = f"memory_pick_{game_sig}"
    done_key = f"memory_done_{game_sig}"

    st.session_state.setdefault(picked_key, [])
    st.session_state.setdefault(done_key, [])

    cols = st.columns(4)

    for i, card_data in enumerate(st.session_state.memory_payload):
        done = card_data["id"] in st.session_state[done_key]

        with cols[i % 4]:
            if st.button(
                "✓" if done else card_data["text"],
                key=f"memory_{game_sig}_{i}",
                disabled=done,
            ):
                picks = st.session_state[picked_key] + [i]

                if len(picks) == 2:
                    a, b = picks

                    if (
                        a != b
                        and st.session_state.memory_payload[a]["id"]
                        == st.session_state.memory_payload[b]["id"]
                    ):
                        st.session_state[done_key].append(
                            st.session_state.memory_payload[a]["id"]
                        )
                        st.success(t(lang, "correct"))
                    else:
                        st.warning(t(lang, "wrong"))

                    st.session_state[picked_key] = []
                else:
                    st.session_state[picked_key] = picks

                st.rerun()

    total_pairs = min(4, len(data["vocab"]))

    if len(st.session_state[done_key]) == total_pairs:
        reward_id = f"memory:{game_sig}:{st.session_state[round_key]}"

        if award_points_once(profile, reward_id, 5):
            st.success(f"{t(lang, 'correct')} +5 {t(lang, 'points')}")
        else:
            st.info(t(lang, "correct"))

        if st.button(t(lang, "new_round"), key=f"new_memory_round_{game_sig}"):
            st.session_state[round_key] += 1
            st.session_state[done_key] = []
            st.session_state[picked_key] = []
            reset_memory(data, lang, game_sig)
            st.rerun()


def game_word_order(lang, data, profile, game_sig):
    selected_key = f"order_selected_indices_{game_sig}"
    st.session_state.setdefault(selected_key, [])

    if st.session_state.order_sig != game_sig or not st.session_state.order_scrambled:
        phrase = random.choice(data["phrases"])[0].rstrip(".?!")
        words = phrase.split()
        random.shuffle(words)

        st.session_state.order_scrambled = words
        st.session_state.order_answer = phrase
        st.session_state.order_sig = game_sig
        st.session_state[selected_key] = []

    st.subheader(t(lang, "word_order"))
    st.caption("Click the words in the correct order.")

    selected_words = [
        st.session_state.order_scrambled[i]
        for i in st.session_state[selected_key]
    ]

    st.info(" ".join(selected_words) if selected_words else "Choose words below")

    cols = st.columns(4)

    for i, word in enumerate(st.session_state.order_scrambled):
        with cols[i % 4]:
            if st.button(
                word,
                key=f"order_word_{game_sig}_{i}",
                disabled=i in st.session_state[selected_key],
            ):
                st.session_state[selected_key].append(i)
                st.rerun()

    col1, col2, col3 = st.columns(3)

    if col1.button(t(lang, "check"), key=f"check_order_{game_sig}"):
        answer = " ".join(selected_words)

        if normalize(answer) == normalize(st.session_state.order_answer):
            answer_hash = hashlib.sha1(
                st.session_state.order_answer.encode("utf-8")
            ).hexdigest()[:12]

            reward_id = f"word_order:{game_sig}:{answer_hash}"

            if award_points_once(profile, reward_id, 4):
                st.success(f"{t(lang, 'correct')} +4 {t(lang, 'points')}")
            else:
                st.info(t(lang, "correct"))
        else:
            st.error(f"Answer: {st.session_state.order_answer}")

    if col2.button("Clear", key=f"clear_order_{game_sig}"):
        st.session_state[selected_key] = []
        st.rerun()

    if col3.button(t(lang, "new_round"), key=f"new_order_{game_sig}"):
        st.session_state.order_sig = ""
        st.session_state.order_scrambled = []
        st.session_state[selected_key] = []
        st.rerun()


def game_cloze(lang, data, profile, game_sig):
    options_key = f"cloze_options_{game_sig}"

    if st.session_state.cloze_sig != game_sig or not st.session_state.cloze_answer:
        phrase = random.choice(data["phrases"])[0]
        answer = random.choice(phrase.rstrip(".?!").split())

        word_bank = []

        for phrase_row in data["phrases"]:
            word_bank.extend(phrase_row[0].rstrip(".?!").split())

        word_bank.extend(row[0] for row in data["vocab"])

        distractors = [
            word
            for word in word_bank
            if normalize(word) != normalize(answer)
        ]

        options = random.sample(distractors, min(5, len(distractors))) + [answer]
        random.shuffle(options)

        st.session_state.cloze_answer = answer
        st.session_state.cloze_masked = phrase.replace(answer, "_____", 1)
        st.session_state.cloze_sig = game_sig
        st.session_state[options_key] = options

    st.subheader(t(lang, "missing_word"))
    st.info(st.session_state.cloze_masked)

    choice = st.radio(
        "Choose the missing word",
        st.session_state.get(options_key, [st.session_state.cloze_answer]),
        key=f"cloze_choice_{game_sig}_{st.session_state.cloze_masked}",
        horizontal=True,
    )

    if st.button(t(lang, "check"), key=f"check_cloze_{game_sig}"):
        if normalize(choice) == normalize(st.session_state.cloze_answer):
            cloze_hash = hashlib.sha1(
                f"{st.session_state.cloze_masked}|{st.session_state.cloze_answer}".encode("utf-8")
            ).hexdigest()[:12]

            reward_id = f"cloze:{game_sig}:{cloze_hash}"

            if award_points_once(profile, reward_id, 3):
                st.success(f"{t(lang, 'correct')} +3 {t(lang, 'points')}")
            else:
                st.info(t(lang, "correct"))
        else:
            st.error(f"Answer: {st.session_state.cloze_answer}")

    if st.button(t(lang, "new_round"), key=f"new_cloze_{game_sig}"):
        st.session_state.cloze_sig = ""
        st.session_state.cloze_answer = ""
        st.session_state[options_key] = []
        st.rerun()


def module_games(lang, data, profile, level, topic_name):
    game_sig = hashlib.sha1(
        f"{lang}|{level}|{topic_name}".encode("utf-8")
    ).hexdigest()[:12]

    tabs = st.tabs(
        [
            t(lang, "memory"),
            t(lang, "word_order"),
            t(lang, "missing_word"),
        ]
    )

    with tabs[0]:
        game_memory(lang, data, profile, game_sig)

    with tabs[1]:
        game_word_order(lang, data, profile, game_sig)

    with tabs[2]:
        game_cloze(lang, data, profile, game_sig)


def main():
    st.set_page_config(
        page_title="Polish Learning",
        page_icon="🇵🇱",
        layout="wide",
    )

    ensure_state()
    inject_color_css()

    with st.sidebar:
        lang = st.selectbox(
            t("en", "language"),
            list(LANGS.keys()),
            format_func=lambda key: LANGS[key],
            key="ui_language_selector",
        )

        profile = normalize_profile_name(
            st.text_input(t(lang, "profile"), "guest", key="profile_input")
        )

        profile_data = get_profile_data(profile)

        st.metric(t(lang, "points"), profile_data["points"])

        if st.button(t(lang, "save"), key="save_profile"):
            get_profile_data(profile)
            st.success(t(lang, "saved"))

    st.title(t(lang, "title"))
    st.caption(t(lang, "subtitle"))

    level = st.selectbox(
        t(lang, "level"),
        list(CONTENT.keys()),
        key="level_selector",
    )

    topic_keys = list(CONTENT[level].keys())

    topic_name = st.selectbox(
        t(lang, "topic"),
        topic_keys,
        format_func=lambda key: TOPIC_LABELS.get(key, {}).get(lang, key),
        key=f"topic_selector_{level}",
    )

    data = CONTENT[level][topic_name]

    module_ids = [
        "vocab",
        "phrases",
        "grammar",
        "declensions",
        "prepositions",
        "flashcards",
        "quiz",
        "listening",
        "speaking",
        "games",
    ]

    selected_module = st.radio(
        t(lang, "module"),
        module_ids,
        horizontal=True,
        format_func=lambda module_id: UI[lang]["modules"][module_id],
        key=f"module_selector_{level}_{topic_name}",
    )

    st.subheader(f"{TOPIC_LABELS[topic_name][lang]} · {level}")

    if selected_module == "vocab":
        module_vocab(lang, data)

    elif selected_module == "phrases":
        module_phrases(lang, data)

    elif selected_module == "grammar":
        module_grammar(lang, data)

    elif selected_module == "declensions":
        module_declensions(lang, data)

    elif selected_module == "prepositions":
        module_prepositions(lang, data)

    elif selected_module == "flashcards":
        module_flashcards(lang, data)

    elif selected_module == "quiz":
        module_quiz(lang, data, profile, level, topic_name)

    elif selected_module == "listening":
        module_listening(lang, data, profile)

    elif selected_module == "speaking":
        module_speaking(lang, data, profile, level, topic_name)

    elif selected_module == "games":
        module_games(lang, data, profile, level, topic_name)


if __name__ == "__main__":
    main()