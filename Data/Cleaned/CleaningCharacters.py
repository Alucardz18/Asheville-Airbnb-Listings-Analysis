"""Remove characters that MySQL could not import (emojis, accented letters).

MySQL Workbench rejected Listing-Analysis-Clean1.csv with an
"incorrect string value" error because some listing and host names contain
emojis. This script loads the file with pandas, strips every character
outside printable ASCII from the text columns, checks that nothing else
changed, and saves Listing-Analysis-Clean2.csv for the MySQL import.

Usage (from any folder):
    python CleaningCharacters.py
"""

import os

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.join(BASE_DIR, "Listing-Analysis-Clean1.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "Listing-Analysis-Clean2.csv")

# Anything that is not a tab, newline or printable ASCII character
NON_ASCII = r"[^\x09\x0A\x0D\x20-\x7E]"


def clean_text_columns(df):
    """Strip non-ASCII characters from every text column and report changes."""
    cleaned = df.copy()
    for col in cleaned.columns:
        before = cleaned[col]
        after = before.str.replace(NON_ASCII, "", regex=True)
        changed = (before.fillna("") != after.fillna("")).sum()
        if changed:
            print(f"  {col}: cleaned {changed} values")
        cleaned[col] = after
    return cleaned


def main():
    # Read every column as text so numbers, dates and IDs keep their exact format.
    # utf-8-sig removes the byte order mark at the start of the file.
    df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    print(f"Loaded {len(df):,} listings and {len(df.columns)} columns")

    print("Removing non-ASCII characters:")
    cleaned = clean_text_columns(df)

    # Checks: same rows and columns, and no non-ASCII characters left
    assert cleaned.shape == df.shape, "Row or column count changed"
    leftover = cleaned.apply(lambda s: s.str.contains(NON_ASCII, regex=True)).sum().sum()
    assert leftover == 0, f"{leftover} values still contain non-ASCII characters"

    cleaned.to_csv(OUTPUT_FILE, index=False, encoding="ascii")
    print(f"Saved {len(cleaned):,} listings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
