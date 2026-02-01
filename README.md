# 🍹 DrinkMaster - Inteligentna Wyszukiwarka Koktajli

**Projekt zaliczeniowy z przedmiotu: Systemy Wyszukiwawcze**

## 📋 Opis Projektu

DrinkMaster to zaawansowana, interaktywna wyszukiwarka koktajli stworzona w celu uproszczenia i uprzyjemnienia odkrywania nowych drinków. Aplikacja wykorzystuje techniki NLP (Natural Language Processing) i Information Retrieval do inteligentnego wyszukiwania przepisów na koktajle.

### Główne Funkcjonalności

1. **Zaawansowane Wyszukiwanie i Filtrowanie**
   - Filtrowanie według typu alkoholu, kategorii, rodzaju szkła, trudności wykonania
   - Inteligentne wyszukiwanie tekstowe z wykorzystaniem TF-IDF
   - Wyszukiwanie po składnikach, nazwach, instrukcjach

2. **Wsparcie Wielojęzyczne**
   - Automatyczne wykrywanie języka zapytania
   - Tłumaczenie zapytań na język angielski
   - Wyświetlanie wyników w języku polskim

3. **Inteligentne Podpowiedzi**
   - Korekcja literówek (algorytm Levenshteina)
   - Sugestie podobnych nazw koktajli
   - Wykrywanie i obsługa błędów pisowni

4. **Analiza Sentymentu**
   - Ocena "vibe" koktajlu na podstawie opisu
   - Filtrowanie według pozytywności/neutralności

5. **Szczegółowe Informacje**
   - Lista składników z tłumaczeniem
   - Instrukcje przygotowania
   - Miniaturki obrazków
   - Poziom trudności (łatwy/średni/trudny)

## 🔧 Technologie

### Backend & Core
- **Python 3.8+**
- **Streamlit** - framework do tworzenia interaktywnych aplikacji webowych
- **SQLite** - baza danych z przepisami
- **pandas** - analiza i manipulacja danymi

### NLP & Machine Learning
- **scikit-learn** - TF-IDF vectorization, cosine similarity
- **spaCy** - zaawansowane przetwarzanie języka naturalnego
- **TextBlob** - analiza sentymentu
- **python-Levenshtein** - obliczanie odległości edycyjnej

### Tłumaczenia i Wizualizacja
- **googletrans (4.0.0rc1)** - tłumaczenie wielojęzyczne
- **plotly** - interaktywne wykresy i wizualizacje

### Deployment
- **pyngrok** - publiczne udostępnianie aplikacji przez tunel
- **psutil** - zarządzanie procesami

## 📊 Architektura Systemu

### 1. Warstwa Danych
```
final_cocktails.csv → Przetwarzanie → cocktails.db (SQLite)
                         ↓
                   Dodanie cech:
                   - sentiment (TextBlob)
                   - num_ingredients
                   - difficulty
                   - main_spirit
```

### 2. Warstwa Przetwarzania
```
Zapytanie użytkownika
    ↓
Wykrywanie języka (googletrans)
    ↓
Tłumaczenie na EN (jeśli potrzebne)
    ↓
TF-IDF Vectorization
    ↓
Cosine Similarity
    ↓
Ranking wyników
    ↓
Tłumaczenie na PL
    ↓
Wyświetlenie
```

### 3. Warstwa Prezentacji
```
Streamlit UI
    ├── Sidebar (Filtry)
    ├── Search Input
    ├── Statistics Display
    └── Results Cards (HTML/CSS)
```

## 🚀 Instalacja i Uruchomienie

### Opcja 1: Google Colab (Zalecana)

1. Otwórz notebook w Google Colab
2. Dodaj `NGROK_AUTH_TOKEN` do Colab Secrets:
   - Kliknij ikonę 🔑 po lewej stronie
   - Dodaj secret: `NGROK_AUTH_TOKEN` = `<twój_token>`
   - Token pobierz z: https://dashboard.ngrok.com/get-started/your-authtoken

3. Uruchom wszystkie komórki po kolei:
   ```python
   # Sekcja 1: Instalacja bibliotek
   # Sekcja 2: Import
   # Sekcja 3: Przygotowanie danych
   # Sekcja 4: Utworzenie app.py
   # Sekcja 5: Uruchomienie z ngrok
   ```

4. Otrzymasz publiczny URL do aplikacji

### Opcja 2: Lokalne Uruchomienie

1. Sklonuj repozytorium:
   ```bash
   git clone <repo-url>
   cd drinkmaster
   ```

2. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

3. Przygotuj bazę danych:
   ```bash
   python prepare_data.py
   ```

4. Uruchom aplikację:
   ```bash
   streamlit run app.py
   ```

5. Aplikacja otworzy się w przeglądarce pod adresem `http://localhost:8501`

## 📁 Struktura Projektu

```
drinkmaster/
├── app.py                      # Główna aplikacja Streamlit
├── requirements.txt            # Zależności Python
├── DrinkMaster_Notebook.md     # Notebook dla Colab
├── README.md                   # Dokumentacja
├── cocktails.db                # Baza danych (generowana)
└── prepare_data.py             # Skrypt przygotowania danych (opcjonalny)
```

## 🔍 Jak Działa Wyszukiwanie?

### 1. Preprocessing Zapytania
```python
query = "pomarańcza"  # Zapytanie użytkownika
↓
detected_lang = detect(query)  # Wykrycie: 'pl'
↓
processed_query = translate(query, dest='en')  # "orange"
```

### 2. TF-IDF Vectorization
```python
corpus = [
    "instructions + name + main_spirit + ingredients",
    "instructions + name + main_spirit + ingredients",
    ...
]
↓
vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = vectorizer.fit_transform(corpus)
query_vec = vectorizer.transform([processed_query])
```

### 3. Similarity Scoring
```python
cosine_sim = cosine_similarity(query_vec, tfidf_matrix)
↓
results = df[cosine_sim > 0].sort_values(by='score', ascending=False)
```

### 4. Spell Correction (Levenshtein)
```python
suggestions = [
    name for name in cocktail_names 
    if levenshtein_distance(query, name) < 3
]
```

## 🎯 Metryki i Optymalizacja

### Mechanizmy Cachingu
- `@st.cache_data` - buforowanie DataFrames, TF-IDF
- `@st.cache_resource` - buforowanie Translator
- `translation_cache` - słownik z przetłumaczonymi frazami

### Rate Limiting
```python
@rate_limit(max_per_second=5)
def cached_translate(text):
    # Maksymalnie 5 wywołań API/sekundę
```

### Retry Logic
```python
for attempt in range(max_retries=3):
    try:
        translated = translator.translate(text)
        break
    except Exception:
        time.sleep(1)
```

## 📈 Przykładowe Statystyki

Po załadowaniu danych (~550 koktajli):
- **Liczba przepisów**: 550+
- **Kategorie**: 11 (Cocktail, Shot, Coffee/Tea, etc.)
- **Średni sentyment**: 0.15 (lekko pozytywny)
- **Typy szkła**: 30+ (Martini, Highball, etc.)

## 🐛 Znane Problemy i Rozwiązania

### Problem: "googletrans stopped working"
**Przyczyna:** Niestabilne API w nowszych wersjach  
**Rozwiązanie:** Użyj `googletrans==4.0.0rc1`

### Problem: "Port 8501 already in use"
**Przyczyna:** Poprzednia instancja Streamlit nadal działa  
**Rozwiązanie:** Uruchom `cleanup()` lub zrestartuj notebook

### Problem: Wolne tłumaczenia
**Przyczyna:** Rate limiting Google Translate API  
**Rozwiązanie:** Zaimplementowany cache + retry logic

### Problem: Błędy TF-IDF przy pustych wynikach
**Przyczyna:** Brak contentu po filtrowaniu  
**Rozwiązanie:** Dodano sprawdzanie `if vectorizer is not None`

## 🔐 Bezpieczeństwo

- Tokeny ngrok przechowywane w Colab Secrets (nie w kodzie)
- Bezpieczna ewaluacja stringów (`ast.literal_eval` zamiast `eval`)
- Sanityzacja inputów użytkownika
- Rate limiting dla API calls

## 📊 Możliwe Rozszerzenia

### Funkcjonalności do dodania:
1. **Rekomendacje personalizowane** - ML model uczący się preferencji
2. **Tworzenie własnych przepisów** - CRUD operations
3. **Sharing & Social** - udostępnianie ulubionych koktajli
4. **AR Preview** - wizualizacja koktajlu w AR
5. **Kalorie & Nutrition** - wartości odżywcze
6. **Batch preparation** - przygotowanie dla wielu osób

### Usprawnienia techniczne:
1. **PostgreSQL** zamiast SQLite dla lepszej skalowalności
2. **Redis** dla distributed caching
3. **Elasticsearch** dla zaawansowanego wyszukiwania
4. **Docker** containerization
5. **CI/CD** pipeline

## 📝 Licencja

Projekt edukacyjny - Systemy Wyszukiwawcze  
Dane źródłowe: TheCocktailDB API

## 👥 Autorzy

Projekt stworzony na potrzeby kursu Systemy Wyszukiwawcze.

## 🙏 Podziękowania

- **TheCocktailDB** - za API z danymi o koktajlach
- **Streamlit** - za prosty framework do tworzenia UI
- **Google Translate** - za API tłumaczeń
- **scikit-learn** - za narzędzia ML/NLP

---

**Miłego wyszukiwania koktajli! 🍹**
