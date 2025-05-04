# Bible Place Name Extractor

A Python utility for extracting and analyzing place names mentioned in Biblical texts.

## Overview

This project extracts potential place names from Bible text by analyzing prepositions (in, at, to, from, through) followed by capitalized words. It connects to a SQLite database containing Bible verses, processes the text to identify place names, and outputs both a formatted table and SQL statements for further analysis.

## Features

- Extracts place names by identifying capitalized words following prepositions
- Filters out common stopwords and personal names
- Cleans extracted words by removing punctuation and special characters
- Counts occurrences of each potential place name
- Generates SQL statements to create and populate a placenames table
- Configurable through environment variables

## Requirements

- Python 3.6+
- SQLite3
- python-dotenv

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/balain/findBiblePlaces.git
   cd findBiblePlaces
   ```

2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install python-dotenv
   ```

4. Configure the database connection by creating a `.env` file:
   ```
   DB_FILENAME=file:/path/to/your/bible/database.db
   TABLE_NAME=your_verses_table
   ```

## Usage

1. Ensure your virtual environment is activated:
   ```
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. Run the script:
   ```
   python main.py
   ```

3. The script will output:
   - A table of potential place names with occurrence counts
   - SQL statements to create and populate a placenames table

## How It Works

1. The script connects to the specified SQLite database in read-only mode
2. It searches for verses containing specific prepositions (in, at, to, from, through)
3. For each match, it extracts the capitalized word following the preposition
4. It cleans the extracted word by removing punctuation and special characters
5. It filters out common stopwords and personal names
6. It counts occurrences of each potential place name
7. Finally, it displays the results and generates SQL statements

## Configuration

The script uses a `.env` file for configuration:

- `DB_FILENAME`: Path to the SQLite database file
- `TABLE_NAME`: Name of the table containing Bible verses

Additionally, you can modify the stopwords and personal names lists in the script to improve filtering.

## Example Output

```
Place Names Found (sorted alphabetically):
========================================
Place Name                Occurrences
----------------------------------------
Abaddon                   1         
Abel                      2         
...
Zion                      39        
Zoan                      1         
Zoar                      3         
Zorah                     1         
----------------------------------------
Total unique place names: 235
```

## License

[MIT License](LICENSE)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Acknowledgments

- This project uses Bible text data from various translations
- Special thanks to contributors of the SQLite and python-dotenv libraries