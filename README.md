# 🍹 DrinkMaster - Inteligentna Wyszukiwarka Koktajli

**Projekt zaliczeniowy z przedmiotu: Systemy Wyszukiwawcze**

---

## 📋 Opis Projektu

DrinkMaster to interaktywna wyszukiwarka koktajli stworzona w celu uproszczenia odkrywania nowych przepisów. Aplikacja wykorzystuje techniki NLP do inteligentnego wyszukiwania na podstawie nazw, składników oraz instrukcji przygotowania.

### Główne Funkcjonalności

* **Zaawansowane Wyszukiwanie**: Wykorzystanie wektoryzacji TF-IDF i podobieństwa cosinusowego do rankingu wyników.
* **Wsparcie Wielojęzyczne**: Automatyczne wykrywanie języka polskiego i tłumaczenie zapytań na angielski.
* **Analiza Sentymentu**: Ocena "vibe'u" koktajlu na podstawie instrukcji (pozytywny, neutralny, negatywny).
* **Korekcja Pisowni**: Sugerowanie poprawnych nazw za pomocą algorytmu Levenshteina.

---

## 🚀 Instalacja i Uruchomienie

### Opcja 1: Lokalnie (Twój Komputer)

#### 1. Przygotowanie środowiska

* Upewnij się, że masz zainstalowanego Pythona (wersja 3.10+).
* Pobierz pliki projektu do jednego folderu.

#### 2. Instalacja bibliotek

Otwórz terminal w folderze projektu i wpisz:

```bash
pip install -r requirements.txt
```

#### 3. Baza danych

* Upewnij się, że w głównym folderze znajduje się plik `cocktails.db`. 
* Jeśli go nie ma, musisz najpierw uruchomić skrypt przetwarzający dane z notebooka (`DrinkMaster.ipynb`), aby wygenerować bazę.

#### 4. Uruchomienie

Wpisz w terminalu:

```bash
streamlit run app.py
```

Aplikacja otworzy się w przeglądarce pod adresem: `http://localhost:8501`

---

### Opcja 2: Google Colab (Chmura)

#### 1. Otwórz plik

Wgraj plik `DrinkMaster.ipynb` do środowiska Google Colab.

#### 2. Dodaj Token Ngrok

* Zarejestruj się na stronie [ngrok.com](https://ngrok.com) i skopiuj swój Authtoken.
* W Colabie kliknij ikonę klucza (Secrets) po lewej stronie panelu.
* Dodaj nowy klucz o nazwie `NGROK_AUTH_TOKEN` i wklej swój token w pole wartości.

#### 3. Uruchom wszystko

Wybierz z górnego menu `Runtime` → `Run all` (Środowisko wykonawcze → Uruchom wszystko).

#### 4. Link publiczny

Po zakończeniu wykonywania komórek, na samym dole pojawi się link z końcówką `.ngrok-free.dev`. Kliknij go, aby przejść do gotowej aplikacji.

---

## 📁 Struktura Projektu

```
DrinkMaster/
├── app.py                 # Główna aplikacja Streamlit
├── DrinkMaster.ipynb      # Notebook z przetwarzaniem danych
├── cocktails.db           # Baza danych SQLite z koktajlami
├── requirements.txt       # Lista wymaganych bibliotek
└── README.md             # Ten plik
```

---

## 🛠️ Technologie

* **Python 3.10+**
* **Streamlit** - interfejs webowy
* **scikit-learn** - TF-IDF i podobieństwo cosinusowe
* **SQLite** - baza danych
* **langdetect** - wykrywanie języka
* **googletrans** - tłumaczenie zapytań
* **TextBlob** - analiza sentymentu

---

## 📝 Wymagania Systemowe

* Python 3.10 lub nowszy
* 2 GB RAM (minimum)
* Połączenie internetowe (dla tłumaczenia i Colab)

---

## 🤝 Autor

inż. Wiktoria Nowak
