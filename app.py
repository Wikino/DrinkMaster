import streamlit as st
import pandas as pd
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import Levenshtein
import plotly.express as px
from deep_translator import GoogleTranslator
import ast
import time
from functools import wraps
import hashlib

# --- Konfiguracja Strony Streamlit ---
st.set_page_config(page_title="DrinkMaster", layout="wide", page_icon="🍹")

# --- Niestandardowy CSS ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stCard {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .drink-title { color: #2e4053; font-size: 24px; font-weight: bold; }
    .ingredient-tag {
        background-color: #e8f4f8;
        padding: 4px 10px;
        border-radius: 10px;
        margin-right: 5px;
        font-size: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Rate Limiting Decorator ---
def rate_limit(max_per_second=10):
    """Decorator do ograniczania liczby wywołań funkcji na sekundę."""
    min_interval = 1.0 / max_per_second
    last_called = [0.0]
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            wait = min_interval - elapsed
            if wait > 0:
                time.sleep(wait)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator

# --- Buforowanie Danych ---
@st.cache_data
def load_data():
    """Ładuje dane koktajli z SQLite."""
    try:
        conn = sqlite3.connect('cocktails.db', check_same_thread=False)
        df_loaded = pd.read_sql('SELECT * FROM drinks', conn)
        conn.close()
        
        if df_loaded.empty:
            st.error("Baza danych jest pusta!")
            st.stop()
            
        print(f"DEBUG: Wstępny DataFrame załadowany. Kształt: {df_loaded.shape}")
    except Exception as e:
        st.error(f"Błąd ładowania danych: {e}")
        st.stop()

    def safe_literal_eval(x):
        if isinstance(x, str):
            try:
                return ast.literal_eval(x)
            except (ValueError, SyntaxError):
                return []
        return x if isinstance(x, list) else []

    df_loaded['ingredients_list'] = df_loaded['ingredients'].apply(safe_literal_eval)
    
    return df_loaded

df = load_data()

# --- Konfiguracja Tłumaczenia ---
translation_cache = {}

@rate_limit(max_per_second=10)
def cached_translate(text, dest='pl', src='en', max_retries=3):
    """Tłumaczy tekst za pomocą deep-translator."""
    if pd.isna(text) or text == '':
        return text
    
    cache_key = (text, dest, src)
    if cache_key in translation_cache:
        return translation_cache[cache_key]
    
    if len(text) > 500:
        return text
    
    for attempt in range(max_retries):
        try:
            translator = GoogleTranslator(source=src, target=dest)
            translated = translator.translate(text)
            translation_cache[cache_key] = translated
            return translated
        except Exception as e:
            if attempt == max_retries - 1:
                return text
            time.sleep(0.5)
    
    return text

def detect_language(text):
    """Wykrywa język tekstu."""
    polish_chars = set('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ')
    if any(char in polish_chars for char in text):
        return 'pl'
    return 'en'

# --- Wstępne tłumaczenie opcji filtrów ---
@st.cache_data
def get_translated_filter_options(df_param):
    """Wstępnie tłumaczy unikalne opcje filtrów."""
    alcoholic_types_en = df_param['alcoholic'].unique()
    alcoholic_types_pl = {a: cached_translate(a) for a in alcoholic_types_en}
    alcoholic_options_display = [cached_translate("Wszystkie")] + list(alcoholic_types_pl.values())
    alcoholic_map_pl_to_en = {v: k for k, v in alcoholic_types_pl.items()}

    category_types_en = df_param['category'].unique()
    category_types_pl = {c: cached_translate(c) for c in category_types_en}
    category_options_display = list(category_types_pl.values())
    category_map_pl_to_en = {v: k for k, v in category_types_pl.items()}

    glass_types_en = df_param['glassType'].unique()
    glass_types_pl = {g: cached_translate(g) for g in glass_types_en}
    glass_options_display = list(glass_types_pl.values())
    glass_map_pl_to_en = {v: k for k, v in glass_types_pl.items()}

    difficulty_types_en = df_param['difficulty'].unique()
    difficulty_types_pl = {d: cached_translate(d) for d in difficulty_types_en}
    difficulty_options_display = [cached_translate("Wszystkie")] + list(difficulty_types_pl.values())
    difficulty_map_pl_to_en = {v: k for k, v in difficulty_types_pl.items()}

    return (alcoholic_options_display, alcoholic_map_pl_to_en,
            category_options_display, category_map_pl_to_en,
            glass_options_display, glass_map_pl_to_en,
            difficulty_options_display, difficulty_map_pl_to_en,
            glass_types_pl, difficulty_types_pl, category_types_pl)

(alcoholic_options_display, alcoholic_map_pl_to_en,
 category_options_display, category_map_pl_to_en,
 glass_options_display, glass_map_pl_to_en,
 difficulty_options_display, difficulty_map_pl_to_en,
 glass_types_pl, difficulty_types_pl, category_types_pl) = get_translated_filter_options(df)

# --- Funkcja TF-IDF (BEZ cache dla problematycznych DataFrame) ---
def create_tfidf_vectorizer_and_search(df_subset, query):
    """
    Tworzy TF-IDF i wyszukuje - BEZ @st.cache_data aby uniknąć problemów z hashowaniem.
    Cache jest tylko dla load_data() i get_translated_filter_options().
    """
    # Tworzenie korpusu tekstowego
    tfidf_corpus = (
        df_subset['instructions'].fillna('') + " " +
        df_subset['name'].fillna('') + " " +
        df_subset['main_spirit'].fillna('') + " " +
        df_subset['ingredients_list'].apply(lambda x: ' '.join(x) if isinstance(x, list) else '').fillna('')
    ).tolist()
    
    if not any(s.strip() for s in tfidf_corpus):
        return None
    
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform(tfidf_corpus)
        query_vec = vectorizer.transform([query])
        cosine_sim = cosine_similarity(query_vec, tfidf_matrix).flatten()
        
        return cosine_sim
    except Exception as e:
        print(f"Błąd TF-IDF: {e}")
        return None

# --- Nagłówek Aplikacji ---
st.title("🍹DrinkMaster")
st.markdown("---")

# --- Statystyki ---
col_s1, col_s2, col_s3, col_s4 = st.columns(4)
col_s1.metric(cached_translate("Liczba przepisów"), len(df))
col_s2.metric(cached_translate("Kategorie"), len(df['category'].unique()))
col_s3.metric(cached_translate("Średni sentyment"), f"{round(df['sentiment'].mean(), 2)}")
col_s4.metric(cached_translate("Typy szkła"), len(df['glassType'].unique()))

# --- Sidebar ---
st.sidebar.header(cached_translate("🔍 Filtry i Ustawienia"))

f_alcoholic_selected_pl = st.sidebar.selectbox(cached_translate("Typ alkoholu"), alcoholic_options_display)
f_category_selected_pl = st.sidebar.multiselect(cached_translate("Kategoria"), category_options_display)
f_glass_selected_pl = st.sidebar.multiselect(cached_translate("Szkło"), glass_options_display)
f_difficulty_selected_pl = st.sidebar.select_slider(cached_translate("Trudność"), options=difficulty_options_display)
f_sentiment = st.sidebar.slider(cached_translate("Minimalny sentyment"), -1.0, 1.0, 0.0)

# --- Wyszukiwanie ---
query = st.text_input(cached_translate("Wpisz składnik"), placeholder=cached_translate("np. pomarańcza"))

# --- Logika Filtrowania ---
filtered_df = df.copy()

if f_alcoholic_selected_pl != cached_translate("Wszystkie"):
    selected_en = alcoholic_map_pl_to_en.get(f_alcoholic_selected_pl)
    if selected_en:
        filtered_df = filtered_df[filtered_df['alcoholic'] == selected_en]

if f_category_selected_pl:
    selected_en_categories = [category_map_pl_to_en.get(pl_cat) for pl_cat in f_category_selected_pl]
    selected_en_categories = [cat for cat in selected_en_categories if cat is not None]
    if selected_en_categories:
        filtered_df = filtered_df[filtered_df['category'].isin(selected_en_categories)]

if f_glass_selected_pl:
    selected_en_glasses = [glass_map_pl_to_en.get(pl_glass) for pl_glass in f_glass_selected_pl]
    selected_en_glasses = [glass for glass in selected_en_glasses if glass is not None]
    if selected_en_glasses:
        filtered_df = filtered_df[filtered_df['glassType'].isin(selected_en_glasses)]

if f_difficulty_selected_pl != cached_translate("Wszystkie"):
    selected_en_difficulty = difficulty_map_pl_to_en.get(f_difficulty_selected_pl)
    if selected_en_difficulty:
        filtered_df = filtered_df[filtered_df['difficulty'] == selected_en_difficulty]

filtered_df = filtered_df[filtered_df['sentiment'] >= f_sentiment]

print(f"DEBUG: Kształt filtered_df: {filtered_df.shape}")

results_to_display = pd.DataFrame()

# --- Logika Wyszukiwania ---
if filtered_df.empty:
    st.warning(cached_translate("Brak drinków spełniających wybrane kryteria filtrów"))
elif query:
    processed_query = query
    detected_lang = detect_language(query)
    
    if detected_lang == 'pl':
        try:
            processed_query = cached_translate(query, dest='en', src='pl')
            st.info(f"{cached_translate('Wykryto język polski')}. {cached_translate('Tłumaczenie na angielski')}: '{processed_query}'")
        except Exception:
            st.warning(cached_translate('Nie udało się przetłumaczyć zapytania. Używam oryginalnego tekstu.'))

    # Sugestie pisowni
    names = filtered_df['name'].tolist()
    suggestions = [n for n in names if Levenshtein.distance(processed_query.lower(), n.lower()) < 3]
    
    if suggestions and processed_query.lower() not in [s.lower() for s in suggestions]:
        st.warning(f"💡 {cached_translate('Czy chodziło Ci o')}: **{', '.join(suggestions[:3])}**?")

    # TF-IDF wyszukiwanie (BEZ cache)
    cosine_sim = create_tfidf_vectorizer_and_search(filtered_df, processed_query)
    
    if cosine_sim is not None:
        temp_df = filtered_df.copy()
        temp_df['score'] = cosine_sim
        
        potential_results = temp_df[temp_df['score'] > 0.0].sort_values(by='score', ascending=False)
        
        if not potential_results.empty:
            results_to_display = potential_results.head(12)
        else:
            st.info(cached_translate("Brak pasujących koktajli. Wyświetlam popularne."))
            results_to_display = filtered_df.head(12)
    else:
        st.info(cached_translate("Problem z wyszukiwaniem. Wyświetlam domyślne wyniki."))
        results_to_display = filtered_df.head(12)
else:
    results_to_display = filtered_df.head(12)

# --- Wyświetlanie Wyników ---
if not results_to_display.empty:
    st.subheader(cached_translate("Proponowane koktajle"))
    
    for i, (idx, row) in enumerate(results_to_display.iterrows()):
        translated_glass_type = glass_types_pl.get(row['glassType'], row['glassType'])
        translated_difficulty = difficulty_types_pl.get(row['difficulty'], row['difficulty'])
        translated_category = category_types_pl.get(row['category'], row['category'])
        
        ingredients_list = row['ingredients_list'] if isinstance(row['ingredients_list'], list) else []
        translated_ingredients = [cached_translate(ing) for ing in ingredients_list]
        translated_instructions = cached_translate(row['instructions'])
        
        sentiment_text = "😊 " + cached_translate('Pozytywny') if row['sentiment'] > 0 else "😐 " + cached_translate('Neutralny/Mocny')
        
        st.markdown(f"""
            <div class="stCard">
                <div style="display: flex; align-items: center; gap: 20px;">
                    <img src="{row['drinkThumbnail']}" width="100" style="border-radius: 8px;">
                    <div>
                        <div class="drink-title">{row['name']}</div>
                        <p style="margin: 0;"><b>{cached_translate('Szkło')}:</b> {translated_glass_type} | <b>{cached_translate('Vibe')}:</b> {sentiment_text}</p>
                        <p style="margin: 0;">
                            <span class="ingredient-tag">{translated_difficulty}</span>
                            <span class="ingredient-tag">{translated_category}</span>
                        </p>
                    </div>
                </div>
                <p><b>{cached_translate('Składniki')}:</b> {', '.join(translated_ingredients)}</p>
                <p style="font-style: italic; color: #555;">{translated_instructions}</p>
            </div>
        """, unsafe_allow_html=True)
else:
    if not filtered_df.empty:
        st.info(cached_translate("Brak koktajli do wyświetlenia. Spróbuj zmienić filtry."))
    else:
        st.warning(cached_translate("Brak drinków spełniających wybrane kryteria"))
