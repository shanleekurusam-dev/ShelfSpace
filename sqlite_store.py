import sqlite3
from datetime import date
from models import Book, Copy, Loan


class SqliteBookRepository:

    def __init__(self, db_name="shelfspace.db"):
        self.db_name = db_name

    def add(self, book):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                INSERT INTO books (isbn, title, author)
                VALUES (?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author
            """, (book.isbn, book.title, book.author))

    def add_copy(self, copy):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("""
                INSERT OR IGNORE INTO copies
                (copy_id, isbn, is_available)
                VALUES (?, ?, ?)
            """, (copy.copy_id, copy.book.isbn, int(copy.is_available)))

    def get(self, isbn):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM books WHERE isbn = ?", (isbn,)
            ).fetchone()

        if row is None:
            return None

        return Book(
            title=row["title"],
            author=row["author"],
            isbn=row["isbn"]
        )

    def list(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM books").fetchall()

        return [
            Book(row["title"], row["author"], row["isbn"])
            for row in rows
        ]

    def list_copies(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT copies.copy_id, copies.isbn,
                       copies.is_available, books.title, books.author
                FROM copies
                JOIN books ON copies.isbn = books.isbn
            """).fetchall()

        return [
            Copy(
                copy_id=row["copy_id"],
                book=Book(row["title"], row["author"], row["isbn"]),
                is_available=bool(row["is_available"])
            )
            for row in rows
        ]


class SqliteLoanRepository:

    def __init__(self, db_name="shelfspace.db"):
        self.db_name = db_name

    def add(self, loan):
        conn = sqlite3.connect(self.db_name, timeout=10)

        try:
            conn.execute("BEGIN IMMEDIATE")

            result = conn.execute("""
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ? AND is_available = 1
            """, (loan.copy.copy_id,))

            if result.rowcount != 1:
                raise ValueError("No copies available")

            conn.execute("""
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, ?)
            """, (
                loan.loan_id,
                loan.copy.copy_id,
                loan.borrower_name,
                loan.due_date.isoformat(),
                int(loan.returned)
            ))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    def get(self, loan_id):
        with sqlite3.connect(self.db_name) as conn:
            conn.row_factory = sqlite3.Row

            row = conn.execute("""
                SELECT loans.loan_id, loans.copy_id,
                       loans.borrower_name, loans.due_date,
                       loans.returned, copies.is_available,
                       books.title, books.author, books.isbn
                FROM loans
                JOIN copies ON loans.copy_id = copies.copy_id
                JOIN books ON copies.isbn = books.isbn
                WHERE loans.loan_id = ?
            """, (loan_id,)).fetchone()

        if row is None:
            return None

        book = Book(row["title"], row["author"], row["isbn"])

        copy = Copy(
            row["copy_id"],
            book,
            bool(row["is_available"])
        )

        return Loan(
            loan_id=row["loan_id"],
            copy=copy,
            borrower_name=row["borrower_name"],
            due_date=date.fromisoformat(row["due_date"]),
            returned=bool(row["returned"])
        )

    def list(self):
        with sqlite3.connect(self.db_name) as conn:
            rows = conn.execute(
                "SELECT loan_id FROM loans"
            ).fetchall()

        return [self.get(row[0]) for row in rows]

    def return_loan(self, loan_id):
        conn = sqlite3.connect(self.db_name, timeout=10)

        try:
            conn.execute("BEGIN IMMEDIATE")

            row = conn.execute("""
                SELECT copy_id, returned
                FROM loans
                WHERE loan_id = ?
            """, (loan_id,)).fetchone()

            if row is None:
                conn.rollback()
                return "not_found"

            if row[1]:
                conn.rollback()
                return "already_returned"

            conn.execute("""
                UPDATE loans SET returned = 1
                WHERE loan_id = ?
            """, (loan_id,))

            conn.execute("""
                UPDATE copies SET is_available = 1
                WHERE copy_id = ?
            """, (row[0],))

            conn.commit()
            return "success"

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()