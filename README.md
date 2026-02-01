# 🍹 DrinkMaster - Inteligentna Wyszukiwarka Koktajli

**Projekt zaliczeniowy z przedmiotu: Systemy Wyszukiwawcze**

## 📋 Opis Projektu
[cite_start]DrinkMaster to zaawansowana, interaktywna wyszukiwarka koktajli stworzona w celu uproszczenia odkrywania nowych przepisów[cite: 1]. [cite_start]Aplikacja wykorzystuje techniki NLP i Information Retrieval do inteligentnego wyszukiwania na podstawie nazw, składników oraz instrukcji przygotowania[cite: 1].

### Główne Funkcjonalności
* **Zaawansowane Wyszukiwanie i Filtrowanie**: Filtrowanie według typu alkoholu, kategorii, rodzaju szkła oraz trudności wykonania.
* [cite_start]**Wsparcie Wielojęzyczne**: Automatyczne wykrywanie języka polskiego w zapytaniu i tłumaczenie go na angielski w celu przeszukania bazy[cite: 1].
* [cite_start]**Ranking TF-IDF**: System oblicza podobieństwo cosinusowe między zapytaniem a bazą przepisów, aby wyświetlić najbardziej trafne wyniki[cite: 1].
* **Analiza Sentymentu**: Ocena "vibe'u" koktajlu (pozytywny/neutralny) na podstawie analizy tekstu instrukcji za pomocą TextBlob.
* **Korekcja Pisowni**: Wykorzystanie algorytmu Levenshteina do sugerowania poprawnych nazw koktajli przy wykryciu literówek.

## 🔧 Technologie
### Backend & Core
* [cite_start]**Python 3.8+** [cite: 1]
* **Streamlit**: Interaktywny interfejs użytkownika.
* **SQLite**: Lokalna baza danych przepisów.
* **pandas**: Analiza i manipulacja danymi.

### NLP & Machine Learning
* **scikit-learn**: Wektoryzacja TF-IDF i podobieństwo cosinusowe.
* **spaCy**: Przetwarzanie języka naturalnego (model `en_core_web_sm`).
* **TextBlob**: Analiza sentymentu instrukcji.
* **python-Levenshtein**: Obliczanie odległości edycyjnej.

### Tłumaczenia i Wizualizacja
* **deep-translator**: Stabilna integracja z Google Translate API.
* **Plotly**: Interaktywne statystyki i metryki w aplikacji.

## 📊 Architektura Systemu
### 1. Warstwa Danych (`prepare_data.py`)
Skrypt pobiera dane z zewnętrznego źródła (CSV), a następnie wzbogaca je o nowe cechy:
* **Sentiment**: Polarity wyliczone z instrukcji za pomocą TextBlob.
* **Difficulty**: Kategoryzacja na podstawie liczby składników (Easy < 4, Medium < 7, Hard >= 7).
* **Main Spirit**: Identyfikacja głównego alkoholu na podstawie pierwszego składnika na liście.

### 2. Warstwa Logiki (`app.py`)
Aplikacja przetwarza zapytanie użytkownika w czasie rzeczywistym, wykorzystując buforowanie (`@st.cache_data`) oraz mechanizmy *Rate Limiting* dla API tłumacza, aby zapewnić stabilność działania.

## 🚀 Instalacja i Uruchomienie

### Opcja 1: Google Colab (Rekomendowana)
1. Otwórz plik `DrinkMaster.ipynb` w środowisku Colab.
2. W sekcji "Secrets" (ikona 🔑) dodaj klucz `NGROK_AUTH_TOKEN` ze swoim tokenem z panelu ngrok.
3. Uruchom wszystkie komórki po kolei – otrzymasz publiczny adres URL do aplikacji.

### Opcja 2: Lokalne Uruchomienie
1. **Zainstaluj zależności**:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   [cite_start]``` [cite: 1]
2. **Przygotuj bazę danych**:
   ```bash
   python prepare_data.py
   [cite_start]``` [cite: 1]
3. **Uruchom aplikację**:
   ```bash
   streamlit run app.py
   [cite_start]``` [cite: 1]

## 📁 Struktura Projektu
* [cite_start]`app.py`: Główna logika wyszukiwarki i interfejs Streamlit[cite: 1].
* `prepare_data.py`: Skrypt ETL do przetwarzania danych i tworzenia bazy SQLite.
* `requirements.txt`: Lista wymaganych bibliotek.
* `DrinkMaster.ipynb`: Notebook przygotowany pod środowisko Google Colab.

---
**Miłego miksowania! 🍹**
