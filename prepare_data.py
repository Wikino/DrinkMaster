#!/usr/bin/env python3
"""
prepare_data.py - Skrypt do przygotowania bazy danych DrinkMaster

Użycie:
    python prepare_data.py [--input CSV_PATH] [--output DB_PATH]

Domyślnie:
    - Input: final_cocktails.csv (lub pobierany z Google Drive)
    - Output: cocktails.db
"""

import pandas as pd
import sqlite3
from textblob import TextBlob
import spacy
import ast
import argparse
import sys
from pathlib import Path

# Sprawdzenie dostępności spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("⚠️  Model spaCy 'en_core_web_sm' nie jest zainstalowany!")
    print("Uruchom: python -m spacy download en_core_web_sm")
    sys.exit(1)


def get_sentiment(text):
    """Oblicza sentyment tekstu używając TextBlob.
    
    Args:
        text: Tekst do analizy
        
    Returns:
        float: Wartość sentymentu od -1 (negatywny) do 1 (pozytywny)
    """
    try:
        return TextBlob(str(text)).sentiment.polarity
    except Exception as e:
        print(f"Błąd analizy sentymentu: {e}")
        return 0.0


def get_difficulty(ingredients):
    """Określa trudność koktajlu na podstawie liczby składników.
    
    Args:
        ingredients: String reprezentujący listę składników lub lista
        
    Returns:
        str: "Easy", "Medium", lub "Hard"
    """
    try:
        if isinstance(ingredients, str):
            ing_list = ast.literal_eval(ingredients)
        else:
            ing_list = ingredients
            
        count = len(ing_list) if isinstance(ing_list, list) else 0
        
        if count < 4:
            return "Easy"
        elif count < 7:
            return "Medium"
        else:
            return "Hard"
    except Exception as e:
        print(f"Błąd określania trudności: {e}")
        return "Medium"


def get_main_spirit(ing_str):
    """Pobiera pierwszy składnik jako główny alkohol.
    
    Args:
        ing_str: String reprezentujący listę składników lub lista
        
    Returns:
        str or None: Nazwa głównego alkoholu lub None
    """
    try:
        if isinstance(ing_str, str):
            ing_list = ast.literal_eval(ing_str)
        else:
            ing_list = ing_str
            
        return ing_list[0] if ing_list and isinstance(ing_list, list) else None
    except Exception as e:
        print(f"Błąd pobierania głównego alkoholu: {e}")
        return None


def load_csv(filepath):
    """Ładuje dane z pliku CSV lub URL.
    
    Args:
        filepath: Ścieżka do pliku CSV lub URL
        
    Returns:
        pandas.DataFrame: Załadowane dane
    """
    print(f"📥 Ładowanie danych z: {filepath}")
    
    try:
        df = pd.read_csv(filepath)
        print(f"✓ Załadowano {len(df)} rekordów")
        return df
    except Exception as e:
        print(f"✗ Błąd ładowania danych: {e}")
        sys.exit(1)


def process_dataframe(df):
    """Przetwarza DataFrame, dodając nowe cechy.
    
    Args:
        df: Surowy DataFrame z danymi koktajli
        
    Returns:
        pandas.DataFrame: Przetworzony DataFrame
    """
    print("\n🔧 Przetwarzanie danych...")
    
    # Sprawdzenie wymaganych kolumn
    required_columns = ['instructions', 'ingredients']
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        print(f"✗ Brakujące kolumny: {missing}")
        print(f"Dostępne kolumny: {df.columns.tolist()}")
        sys.exit(1)
    
    # 1. Sentyment instrukcji
    print("  → Obliczanie sentymentu...")
    df['sentiment'] = df['instructions'].apply(get_sentiment)
    
    # 2. Liczba składników
    print("  → Liczenie składników...")
    df['num_ingredients'] = df['ingredients'].apply(
        lambda x: len(ast.literal_eval(x)) if isinstance(x, str) else 0
    )
    
    # 3. Trudność wykonania
    print("  → Określanie trudności...")
    df['difficulty'] = df['ingredients'].apply(get_difficulty)
    
    # 4. Główny alkohol
    print("  → Wydobywanie głównego alkoholu...")
    df['main_spirit'] = df['ingredients'].apply(get_main_spirit)
    
    print(f"✓ Przetwarzanie zakończone")
    print(f"  Nowe cechy: sentiment, num_ingredients, difficulty, main_spirit")
    
    return df


def save_to_sqlite(df, db_path):
    """Zapisuje DataFrame do bazy SQLite.
    
    Args:
        df: DataFrame do zapisania
        db_path: Ścieżka do pliku bazy danych
    """
    print(f"\n💾 Zapisywanie do bazy danych: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        df.to_sql('drinks', conn, if_exists='replace', index=False)
        conn.close()
        print("✓ Baza danych zapisana pomyślnie")
    except Exception as e:
        print(f"✗ Błąd zapisu do bazy danych: {e}")
        sys.exit(1)


def verify_database(db_path):
    """Weryfikuje poprawność utworzonej bazy danych.
    
    Args:
        db_path: Ścieżka do pliku bazy danych
    """
    print(f"\n🔍 Weryfikacja bazy danych...")
    
    try:
        conn = sqlite3.connect(db_path)
        
        # Sprawdzenie liczby rekordów
        count_df = pd.read_sql('SELECT COUNT(*) as count FROM drinks', conn)
        count = count_df['count'][0]
        print(f"  → Liczba rekordów: {count}")
        
        # Sprawdzenie kolumn
        columns_df = pd.read_sql('PRAGMA table_info(drinks)', conn)
        columns = columns_df['name'].tolist()
        print(f"  → Liczba kolumn: {len(columns)}")
        
        # Sprawdzenie nowych cech
        new_features = ['sentiment', 'num_ingredients', 'difficulty', 'main_spirit']
        missing_features = [f for f in new_features if f not in columns]
        
        if missing_features:
            print(f"  ⚠️  Brakujące cechy: {missing_features}")
        else:
            print(f"  ✓ Wszystkie nowe cechy obecne")
        
        # Przykładowy rekord
        sample_df = pd.read_sql('SELECT * FROM drinks LIMIT 1', conn)
        print(f"\n📋 Przykładowy rekord:")
        print(sample_df.T)
        
        conn.close()
        print("\n✓ Weryfikacja zakończona pomyślnie")
        
    except Exception as e:
        print(f"✗ Błąd weryfikacji: {e}")
        sys.exit(1)


def main():
    """Główna funkcja skryptu."""
    parser = argparse.ArgumentParser(
        description='Przygotowanie bazy danych DrinkMaster'
    )
    parser.add_argument(
        '--input',
        default='https://drive.google.com/uc?export=download&id=16i1npmqzKvLZwwuuYKDP6AdyOlRI8NSI',
        help='Ścieżka do pliku CSV lub URL (domyślnie: Google Drive)'
    )
    parser.add_argument(
        '--output',
        default='cocktails.db',
        help='Ścieżka do pliku bazy danych (domyślnie: cocktails.db)'
    )
    parser.add_argument(
        '--no-verify',
        action='store_true',
        help='Pomiń weryfikację bazy danych'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🍹 DrinkMaster - Przygotowanie Bazy Danych")
    print("=" * 60)
    
    # 1. Załaduj dane
    df = load_csv(args.input)
    
    # 2. Przetwórz dane
    df_processed = process_dataframe(df)
    
    # 3. Zapisz do SQLite
    save_to_sqlite(df_processed, args.output)
    
    # 4. Weryfikuj (opcjonalnie)
    if not args.no_verify:
        verify_database(args.output)
    
    print("\n" + "=" * 60)
    print("✨ Proces zakończony pomyślnie!")
    print(f"📍 Baza danych: {Path(args.output).absolute()}")
    print(f"📊 Rekordów: {len(df_processed)}")
    print(f"📋 Kolumn: {len(df_processed.columns)}")
    print("=" * 60)
    print("\n💡 Teraz możesz uruchomić aplikację:")
    print("   streamlit run app.py")
    print()


if __name__ == '__main__':
    main()
