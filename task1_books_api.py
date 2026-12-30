import sqlite3
import requests

# Step 1: Define the external REST API URL and database filename
API_URL = "https://openlibrary.org/search.json?q=artificial+intelligence&limit=10"
DB_NAME = "books.db"


def fetch_books_from_api(url):
    """Fetches book data in JSON format from the external REST API."""
    print(f"Fetching books from API: {url} ...")
    response = requests.get(url, timeout=15)
    response.raise_for_status()  # Raises an error if the request failed

    data = response.json()
    books = []

    for item in data.get("docs", []):
        title = item.get("title", "Unknown Title")
        # author_name is returned as a list, so we join multiple authors with a comma
        authors = item.get("author_name", ["Unknown Author"])
        author = ", ".join(authors)
        pub_year = item.get("first_publish_year", None)

        books.append((title, author, pub_year))

    print(f"Successfully fetched {len(books)} books from the API.\n")
    return books


def store_books_in_db(db_name, books):
    """Creates a local SQLite database and stores the fetched books."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    # Create the books table if it does not already exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER
        )
    """)

    # Clear existing records so re-running the script does not create duplicates
    cursor.execute("DELETE FROM books")

    # Insert all fetched books using parameterized queries (prevents SQL injection)
    cursor.executemany(
        "INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?)",
        books
    )

    conn.commit()
    conn.close()
    print(f"Successfully stored {len(books)} books in '{db_name}'.\n")


def display_books_from_db(db_name):
    """Reads and displays all books stored in the SQLite database."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, author, publication_year FROM books")
    rows = cursor.fetchall()
    conn.close()

    print("=" * 90)
    print(f"{'ID':<4} | {'Title':<40} | {'Author':<28} | {'Year':<6}")
    print("=" * 90)

    for row in rows:
        book_id, title, author, year = row
        # Trim long text so the table stays neatly aligned
        short_title = (title[:37] + "...") if len(title) > 40 else title
        short_author = (author[:25] + "...") if len(author) > 28 else author
        year_display = str(year) if year is not None else "N/A"
        print(f"{book_id:<4} | {short_title:<40} | {short_author:<28} | {year_display:<6}")

    print("=" * 90)


if __name__ == "__main__":
    try:
        book_list = fetch_books_from_api(API_URL)
        store_books_in_db(DB_NAME, book_list)
        display_books_from_db(DB_NAME)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}")
    except sqlite3.Error as e:
        print(f"Database error: {e}")