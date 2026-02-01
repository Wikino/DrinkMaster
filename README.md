🍹 DrinkMaster - Inteligentna Wyszukiwarka Koktajli
Projekt zaliczeniowy z przedmiotu: Systemy Wyszukiwawcze

📋 Opis Projektu
DrinkMaster to interaktywna wyszukiwarka koktajli stworzona w celu uproszczenia i uprzyjemnienia odkrywania nowych przepisów. Aplikacja wykorzystuje techniki NLP (Natural Language Processing) oraz Information Retrieval (TF-IDF, podobieństwo cosinusowe) do inteligentnego dopasowywania drinków do zapytań użytkownika.

Główne Funkcjonalności
Zaawansowane Wyszukiwanie i Filtrowanie

Filtrowanie według typu alkoholu, kategorii, rodzaju szkła oraz trudności wykonania.

Wyszukiwanie tekstowe oparte na TF-IDF (przeszukuje nazwy, składniki i instrukcje).

Dynamiczny suwak minimalnego sentymentu (poziom "pozytywnego vibe'u" drinka).

Wsparcie Wielojęzyczne

Automatyczne wykrywanie języka polskiego w zapytaniu (na podstawie znaków diakrytycznych).

Tłumaczenie zapytań na język angielski (silnik wyszukiwarki pracuje na danych EN).

Wyświetlanie wyników, składników i instrukcji w języku polskim.

Podpowiedzi

Korekcja literówek i błędów pisowni (algorytm Levenshteina, próba wprowadzenia).

Analiza Sentymentu i Cechy Dodatkowe

Ocena "vibe" koktajlu na podstawie instrukcji przygotowania.

Automatyczna kategoryzacja trudności (Easy/Medium/Hard) na podstawie liczby składników.

Identyfikacja głównego alkoholu (Main Spirit).

🔧 Technologie
Backend & Core
Python 3.8+

Streamlit – framework do interfejsu webowego.

SQLite – baza danych przechowująca przetworzone przepisy.

pandas – manipulacja i analiza danych.

NLP & Machine Learning
scikit-learn – wektoryzacja TF-IDF i podobieństwo cosinusowe.

spaCy – zaawansowane przetwarzanie tekstu (model en_core_web_sm).

TextBlob – analiza sentymentu instrukcji.

python-Levenshtein – obliczanie odległości edycyjnej dla sugestii.

Tłumaczenia i Wizualizacja
deep-translator – stabilne tłumaczenia z wykorzystaniem Google Translate API.

📊 Architektura Systemu
1. Warstwa Danych (prepare_data.py)
Plaintext

Dane CSV (URL/Dysk) → Przetwarzanie NLP → cocktails.db (SQLite)
                         ↓
                   Dodanie cech:
                   - sentiment (polarity)
                   - num_ingredients
                   - difficulty (Easy/Medium/Hard)
                   - main_spirit (pierwszy składnik)
2. Warstwa Logiki (app.py)

Zapytanie użytkownika
    ↓
Wykrywanie PL (char check) → Tłumaczenie na EN
    ↓
Transformacja TF-IDF → Podobieństwo cosinusowe
    ↓
Ranking i Filtrowanie (Alkohol, Szkło, Sentyment)
    ↓
Tłumaczenie wyników na PL → Prezentacja (Karty HTML)
🚀 Instalacja i Uruchomienie
Opcja 1: Google Colab (Najszybsza)
Otwórz plik DrinkMaster.ipynb w Google Colab.

Dodaj swój NGROK_AUTH_TOKEN do "Secrets" (ikona klucza) pod nazwą NGROK_AUTH_TOKEN.

Uruchom wszystkie komórki. Aplikacja zostanie udostępniona przez publiczny URL ngrok.

Opcja 2: Lokalne Uruchomienie
Sklonuj repozytorium i zainstaluj zależności:

Bash

pip install -r requirements.txt
python -m spacy download en_core_web_sm
Przygotuj bazę danych:

Bash

python prepare_data.py
Uruchom aplikację:

Bash

streamlit run app.py
📁 Struktura Projektu
Plaintext

drinkmaster/
├── app.py              # Główny kod aplikacji Streamlit
├── prepare_data.py     # Skrypt przetwarzający dane i tworzący bazę SQLite
├── requirements.txt    # Lista bibliotek
├── DrinkMaster.ipynb   # Notebook do uruchomienia w Google Colab
├── cocktails.db        # Wygenerowana baza danych (SQLite)
└── README.md           # Dokumentacja projektu
🎯 Optymalizacja i Stabilność
Caching: Wykorzystanie @st.cache_data i @st.cache_resource dla przyspieszenia ładowania bazy i translatora (Niestety i tak długo to trwa).

Rate Limiting: Zastosowano dekorator ograniczający liczbę zapytań do API tłumacza (uniknięcie blokad IP).

Retry Logic: System automatycznych powtórek w przypadku błędów sieciowych podczas tłumaczenia.

Bezpieczeństwo: Użycie ast.literal_eval do bezpiecznego parsowania list składników z formatu tekstowego.

👥 Autorzy
Wiktoria Nowwak
Projekt stworzony na potrzeby zajęć z  Systemów Wyszukiwawczych.

Miłego wyszukiwania koktajli! 🍹
