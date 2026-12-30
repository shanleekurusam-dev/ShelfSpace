import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from models import Book, Copy
from database import initialize_database
from sqlite_store import SqliteBookRepository, SqliteLoanRepository

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)

app = FastAPI(
    title="ShelfSpace Library API",
    description="Library Lending Service REST API",
    version="3.0"
)

# Database configuration
DB_NAME = os.getenv("SHELFSPACE_DB", "shelfspace.db")

# Create database tables
initialize_database(DB_NAME)

# Initialize SQLite repositories
book_repository = SqliteBookRepository(DB_NAME)
loan_repository = SqliteLoanRepository(DB_NAME)

library_service = LibraryService(
    book_repository,
    loan_repository
)


class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


# Add 20 sample books without creating duplicate copies
def seed_books():
    books = [
        ("Python Programming", "John Smith", "ISBN001"),
        ("Advanced Python", "David Miller", "ISBN002"),
        ("Python Basics", "Alice Brown", "ISBN003"),
        ("Java Programming", "James Wilson", "ISBN004"),
        ("Learning Java", "Robert Green", "ISBN005"),
        ("Data Science", "Emily Davis", "ISBN006"),
        ("Machine Learning", "Andrew Ng", "ISBN007"),
        ("Deep Learning", "Ian Goodfellow", "ISBN008"),
        ("Artificial Intelligence", "John McCarthy", "ISBN009"),
        ("Web Development", "Mark Taylor", "ISBN010"),
        ("HTML and CSS", "Sarah Johnson", "ISBN011"),
        ("JavaScript Guide", "David Miller", "ISBN012"),
        ("Database Management", "Raghu Ramakrishnan", "ISBN013"),
        ("Computer Networks", "James Wilson", "ISBN014"),
        ("Operating Systems", "Abraham Silberschatz", "ISBN015"),
        ("Software Engineering", "Roger Pressman", "ISBN016"),
        ("Python for Data Science", "Jake VanderPlas", "ISBN017"),
        ("Introduction to Algorithms", "Thomas Cormen", "ISBN018"),
        ("Cloud Computing", "Rajkumar Buyya", "ISBN019"),
        ("Programming Fundamentals", "Alice Brown", "ISBN020")
    ]

    for title, author, isbn in books:
        book = Book(
            title=title,
            author=author,
            isbn=isbn
        )

        book_repository.add(book)

        copy = Copy(
            copy_id=int(isbn.replace("ISBN", "")),
            book=book
        )

        book_repository.add_copy(copy)


seed_books()


def book_response(book):
    return {
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn
    }


def loan_response(loan):
    return {
        "loan_id": loan.loan_id,
        "book_title": loan.copy.book.title,
        "isbn": loan.copy.book.isbn,
        "borrower_name": loan.borrower_name,
        "due_date": str(loan.due_date),
        "returned": loan.returned
    }


@app.get("/books")
def get_books(page: int = 1, page_size: int = 10):
    if page < 1 or page_size < 1:
        raise HTTPException(
            status_code=400,
            detail="Page and page_size must be greater than 0"
        )

    books = book_repository.list()

    start = (page - 1) * page_size
    end = start + page_size

    return [
        book_response(book)
        for book in books[start:end]
    ]


@app.get("/books/search")
def search_books(q: str):
    if not q.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )

    results = library_service.search_books(q)

    return [
        book_response(book)
        for book in results
    ]


@app.post("/checkout")
def checkout_book(request: CheckoutRequest):
    try:
        loan = library_service.checkout(
            request.isbn,
            request.borrower_name
        )

        return loan_response(loan)

    except NoCopyAvailableError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@app.post("/return/{loan_id}")
def return_book(loan_id: int):
    try:
        loan = library_service.return_copy(loan_id)

        return {
            "message": "Book returned successfully",
            "loan": loan_response(loan)
        }

    except LoanNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except LoanAlreadyReturnedError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@app.get("/loans/{loan_id}")
def get_loan(loan_id: int):
    loan = loan_repository.get(loan_id)

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    return loan_response(loan)