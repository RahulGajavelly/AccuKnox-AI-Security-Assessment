import csv
import sqlite3
import os

CSV_FILE = "users.csv"
DB_NAME = "users.db"


def create_database(db_name):
    """Creates the SQLite database and the 'users' table if they don't exist."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)

    conn.commit()
    conn.close()


def import_csv_to_db(csv_file, db_name):
    """Reads user records from a CSV file and inserts them into SQLite."""
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"CSV file '{csv_file}' not found.")

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    inserted_count = 0
    skipped_count = 0

    with open(csv_file, mode="r", encoding="utf-8") as file:
        # DictReader automatically uses the first row (name,email) as column keys
        reader = csv.DictReader(file)

        for row in reader:
            name = row["name"].strip()
            email = row["email"].strip()

            try:
                cursor.execute(
                    "INSERT INTO users (name, email) VALUES (?, ?)",
                    (name, email)
                )
                inserted_count += 1
            except sqlite3.IntegrityError:
                # Skips duplicate emails if the script is run more than once
                skipped_count += 1

    conn.commit()
    conn.close()
    print(f"Import complete: {inserted_count} inserted, {skipped_count} skipped (duplicates).\n")


def display_users(db_name):
    """Fetches and displays all user records from the SQLite database."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, email FROM users")
    rows = cursor.fetchall()
    conn.close()

    print("=" * 60)
    print(f"{'ID':<5} | {'Name':<20} | {'Email':<30}")
    print("=" * 60)
    for user_id, name, email in rows:
        print(f"{user_id:<5} | {name:<20} | {email:<30}")
    print("=" * 60)


if __name__ == "__main__":
    try:
        create_database(DB_NAME)
        import_csv_to_db(CSV_FILE, DB_NAME)
        display_users(DB_NAME)
    except FileNotFoundError as e:
        print(f"File error: {e}")
    except sqlite3.Error as e:
        print(f"Database error: {e}")