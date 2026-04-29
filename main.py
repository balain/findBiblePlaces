"""
Bible Place Name Extractor
=========================

This script extracts potential place names from Bible text by analyzing
prepositions (in, at, to, from, through) followed by capitalized words.

Functionality:
-------------
1. Connects to a SQLite database containing Bible text in read-only mode
2. Searches for verses containing specific prepositions
3. Extracts capitalized words (and multi-word phrases) that follow these prepositions
4. Cleans the extracted words by removing punctuation and special characters
5. Filters out common stopwords and personal names
6. Counts occurrences of each potential place name
7. Displays the results in a formatted table
8. Generates SQL statements to create a table of place names

Configuration:
-------------
- Database connection details are stored in a .env file
- Stopwords and personal names are defined as sets for filtering

Usage:
-----
Run the script directly: python main.py

The script will output:
- A table of potential place names with occurrence counts
- SQL statements to create and populate a placenames table
"""

import re
import sqlite3
import os
from dotenv import load_dotenv

stopwords = {
    '18000', 'By', 'He', 'His', 'Him', 'Me', 'My', 'Heaven',
    'Hebrew', 'Scripture', 'I', 'In', 'Our', 'Which', 'From',
    'Us', 'You', 'Your', 'And', 'Or', 'Jews', 'Isaiah', 'To', 'TO',
    'Himself', 'King', 'Yourself', 'Until', 'Lord', 'Spirit', 'Word',
    'At', 'Through', 'But', 'For', 'Not', 'So', 'Now', 'Then', 'When',
    'Also', 'Even', 'They', 'She', 'It', 'We', 'Them', 'Their', 'That',
    'This', 'These', 'Those', 'Who', 'Whom', 'Whose', 'What', 'Where',
    'There', 'Here', 'Thus', 'Therefore', 'However', 'Yet', 'Still',
    'Indeed', 'All', 'Many', 'Some', 'One', 'Two', 'Three', 'First',
    'Second', 'Third', 'New', 'Old', 'Great', 'High', 'Holy', 'Most',
}

personal_names = {
    'Moses', 'Jesus', 'Christ', 'God', 'GOD', 'Aaron', 'Abraham',
    'Isaac', 'Jacob', 'Joseph', 'David', 'Solomon', 'Elijah', 'Elisha',
    'Isaiah', 'Jeremiah', 'Ezekiel', 'Daniel', 'Peter', 'Paul', 'John',
    'James', 'Matthew', 'Mark', 'Luke', 'Timothy', 'Titus', 'Barnabas',
    'Saul', 'Samuel', 'Joshua', 'Caleb', 'Gideon', 'Samson', 'Ruth',
    'Esther', 'Nehemiah', 'Ezra',
}

_ARTICLES = {'the', 'a', 'an'}
_PHRASE_BREAK_RE = re.compile(r'[,;:.]')


def clean_string(word):
    """Remove possessives and punctuation/special characters from word."""
    word = re.sub(r"['’]s", "", word)
    return re.sub(r"['’\"\[\]?.,:;!()\s-]", "", word)


def extract_places(text, preposition):
    """Yield place name candidates (possibly multi-word) following a preposition."""
    search = f" {preposition} "
    pos = 0
    while True:
        pos = text.find(search, pos)
        if pos == -1:
            break

        raw_words = text[pos + len(search):].split()
        pos += 1

        if not raw_words:
            continue

        # Skip articles between preposition and place name
        idx = 0
        while idx < len(raw_words) and clean_string(raw_words[idx]).lower() in _ARTICLES:
            idx += 1

        if idx >= len(raw_words):
            continue

        first_raw = raw_words[idx]
        if first_raw.startswith('['):  # translator-inserted word
            continue

        first_clean = clean_string(first_raw)
        if not first_clean or not first_clean[0].isupper() or not first_clean[0].isalpha():
            continue

        # Collect consecutive capitalized words into a phrase (up to 3 words total)
        phrase = [first_clean]
        for w in raw_words[idx + 1: idx + 3]:
            # Stop if the last collected word ended the phrase with punctuation
            if _PHRASE_BREAK_RE.search(raw_words[idx + len(phrase) - 1]):
                break
            w_clean = clean_string(w)
            if w_clean and w_clean[0].isupper() and w_clean[0].isalpha() and w_clean not in stopwords:
                phrase.append(w_clean)
            else:
                break

        yield " ".join(phrase)


dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)


def main():
    db_filename = os.getenv('DB_FILENAME')
    table_name = os.getenv('TABLE_NAME')

    if not db_filename or not table_name:
        print("Error: DB_FILENAME and TABLE_NAME must be set in .env")
        return

    # Validate table name to prevent SQL injection (only alphanumeric + underscore)
    if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', table_name):
        print(f"Error: Invalid TABLE_NAME '{table_name}'")
        return

    placenames = {}

    try:
        conn = sqlite3.connect(db_filename + '?mode=ro', uri=True)
    except sqlite3.OperationalError as e:
        print(f"Error connecting to database: {e}")
        return

    try:
        cursor = conn.cursor()
        for word in ['in', 'at', 'to', 'from', 'through']:
            try:
                cursor.execute(
                    f"SELECT Book, Chapter, Verse, VerseNum, Content"
                    f" FROM {table_name}"
                    f" WHERE content LIKE ?;",
                    (f"% {word} %",)
                )
                verses = cursor.fetchall()
            except sqlite3.Error as e:
                print(f"Error querying for preposition '{word}': {e}")
                continue

            for v in verses:
                for place in extract_places(v[4], word):
                    if place not in stopwords and place not in personal_names and len(place) > 1:
                        placenames[place] = placenames.get(place, 0) + 1
    finally:
        conn.close()

    sorted_placenames = dict(sorted(placenames.items()))

    if sorted_placenames:
        print("\nPlace Names Found (sorted alphabetically):")
        print("=" * 40)
        print(f"{'Place Name':<25} {'Occurrences':<10}")
        print("-" * 40)
        for place, count in sorted_placenames.items():
            print(f"{place:<25} {count:<10}")
        print("-" * 40)
        print(f"Total unique place names: {len(sorted_placenames)}")

        print("\nCREATE TABLE IF NOT EXISTS placenames (placename text, PRIMARY KEY('placename'));")
        print("DELETE FROM placenames;")
        placename_list = "'),('".join(sorted_placenames.keys())
        print(f"INSERT INTO placenames(placename) VALUES ('{placename_list}')")


if __name__ == "__main__":
    main()
