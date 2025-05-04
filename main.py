"""
Bible Place Name Extractor
=========================

This script extracts potential place names from Bible text by analyzing
prepositions (in, at, to, from, through) followed by capitalized words.

Functionality:
-------------
1. Connects to a SQLite database containing Bible text in read-only mode
2. Searches for verses containing specific prepositions
3. Extracts capitalized words that follow these prepositions
4. Cleans the extracted words by removing punctuation and special characters
5. Filters out common stopwords and personal names
6. Counts occurrences of each potential place name
7. Displays the results in a formatted table
8. Generates SQL statements to create a table of place names

Configuration:
-------------
- Database connection details are stored in a .env file
- Stopwords and personal names are defined as lists for filtering

Usage:
-----
Run the script directly: python main.py

The script will output:
- A table of potential place names with occurrence counts
- SQL statements to create and populate a placenames table
"""

import sqlite3
import os
from dotenv import load_dotenv

# Lists of stopwords and personal names to ignore/skip
stopwords = ['18000', 'By', 'He', 'His', 'Him', 'Me', 'My','Heaven',
             'Hebrew', 'Scripture', 'I', 'In', 'Our', 'Which', 'From',
             'Us', 'You', 'Your', 'And', 'Or', 'Jews','Isaiah', 'To', 'TO', 'Himself', 'King',
             'Yourself', 'Until']
personal_names = ['Moses', 'Jesus', 'Christ', 'God', 'GOD']

def cleanString(firstWord):
    """
    Remove any punctuation or special characters from the given string.

    This function is used to "clean" a string before it is used as a key
    in a dictionary. It removes any leading or trailing whitespace, as
    well as any punctuation or special characters that may be present.

    Parameters
    ----------
    firstWord : str
        The string to be cleaned.

    Returns
    -------
    str
        The cleaned string.
    """
    firstWord = firstWord.replace(" ", "")
    firstWord = firstWord.replace("'s", "")
    firstWord = firstWord.replace("'", "")
    firstWord = firstWord.replace("\"", "")
    firstWord = firstWord.replace("]", "")
    firstWord = firstWord.replace("?", "")
    firstWord = firstWord.replace(".", "")
    firstWord = firstWord.replace(",", "")
    firstWord = firstWord.replace("-", "")
    firstWord = firstWord.replace(":", "")
    firstWord = firstWord.replace(";", "")
    firstWord = firstWord.replace("!", "")
    firstWord = firstWord.replace("(", "")
    firstWord = firstWord.replace(")", "")
    return firstWord

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)

def main():
    placenames = {}
    # Connect to the database in readonly mode
    conn = sqlite3.connect( os.getenv('DB_FILENAME') + '?mode=ro', uri=True)

    # Create a cursor object
    cursor = conn.cursor()
    
    # query for phrase, starting with a directional prepositions
    for word in ['in', 'at', 'to', 'from', 'through']:
        cursor.execute(f"SELECT Book, Chapter, Verse, VerseNum, Content FROM {os.getenv('TABLE_NAME')} WHERE content LIKE '% {word} %';")
        in_verses = cursor.fetchall()

        # Print the results of the query
        for v in in_verses:
            hitLoc = -1
            lastLoc = 0
            hitLoc = v[4].find("in ")
            while hitLoc != -1:
                # Possible placename?
                # Assume so if and only if the first letter of the next word is already capitalized
                if v[4][hitLoc+3:hitLoc+4] == v[4][hitLoc+3:hitLoc+4].upper():
                    # Pull the first word from the rest of the string
                    rest = v[4][hitLoc+3:].split(" ")
                    firstWord = rest[0].strip()
                    if firstWord[0] != '[': # Skip if translator-inserted word
                        # Strip any punctuation or unwanted characters
                        firstWord = cleanString(firstWord)
                        if firstWord not in stopwords and firstWord not in personal_names and len(firstWord) > 1:
                            if firstWord not in placenames:
                                placenames[firstWord] = 1
                            else:
                                placenames[firstWord] += 1
                lastLoc = hitLoc
                hitLoc = v[4].find("in ", hitLoc + 3)

    # Close the connection when done
    cursor.close()
    conn.close()

    # Sort placenames by key name and print in a more readable format
    sorted_placenames = dict(sorted(placenames.items()))

    if len(sorted_placenames) > 0:
        print("\nPlace Names Found (sorted alphabetically):")
        print("=" * 40)
        print(f"{'Place Name':<25} {'Occurrences':<10}")
        print("-" * 40)

        for place, count in sorted_placenames.items():
            print(f"{place:<25} {count:<10}")

        print("-" * 40)
        print(f"Total unique place names: {len(sorted_placenames)}")

        print("CREATE TABLE IF NOT EXISTS placenames (placename text, PRIMARY KEY('placename'));")
        print("DELETE FROM placenames;")
        placename_list = "'),('".join(sorted_placenames.keys())
        print(f"INSERT INTO placenames(placename) VALUES ('{placename_list}')")

if __name__ == "__main__":
    main()
