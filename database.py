import sqlite3


def get_connection(db_name="shelfspace.db"):
    conn = sqlite3.connect(
        db_name,
        timeout=10,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database(db_name="shelfspace.db"):

    conn = get_connection(db_name)

    conn.executescript("""

    CREATE TABLE IF NOT EXISTS books (
        isbn TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        author TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS copies (
        copy_id INTEGER PRIMARY KEY,
        isbn TEXT NOT NULL,
        is_available INTEGER DEFAULT 1,
        FOREIGN KEY (isbn) REFERENCES books(isbn)
    );

    CREATE TABLE IF NOT EXISTS loans (
        loan_id INTEGER PRIMARY KEY,
        copy_id INTEGER NOT NULL,
        borrower_name TEXT NOT NULL,
        due_date TEXT NOT NULL,
        returned INTEGER DEFAULT 0,
        FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
    );

    """)

    conn.commit()
    conn.close()