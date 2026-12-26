from models import Loan
from datetime import date, timedelta
class NoCopyAvailableError(Exception):
    pass
class LoanNotFoundError(Exception):
    pass
class LoanAlreadyReturnedError(Exception):
    pass
class LibraryService:
    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository
    def checkout(self, isbn, borrower_name):
        book = self.book_repository.get(isbn)
        if book is None:
            raise NoCopyAvailableError("Book not found")
        available_copy = None
        for copy in self.book_repository.list_copies():
            if copy.book.isbn == isbn and copy.is_available:
                available_copy = copy
                break
        if available_copy is None:
            raise NoCopyAvailableError("No copies available")
        available_copy.is_available = False
        loans = self.loan_repository.list()
        loan_id = max(
            [loan.loan_id for loan in loans],
            default=0
        ) + 1
        loan = Loan(
            loan_id=loan_id,
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )
        self.loan_repository.add(loan)
        return loan

    def return_copy(self, loan_id):
        loan = self.loan_repository.get(loan_id)
        if loan is None:
            raise LoanNotFoundError("Loan not found")
        if loan.returned:
            raise LoanAlreadyReturnedError("Book already returned")
        loan.returned = True
        loan.copy.is_available = True
        return loan
    def search_books(self, query):

        if not query or not query.strip():
            return []

        query = query.strip().lower()

        scored_books = []

        for book in self.book_repository.list():

            score = 0

            title = book.title.lower()
            author = book.author.lower()

            # Exact title match
            if title == query:
                score += 10

            # Title contains query
            if query in title:
                score += 5

            # Author contains query
            if query in author:
                score += 3

            if score > 0:
                scored_books.append((score, book))

        # Sort by relevance score
        scored_books = sorted(
            scored_books,
            key=lambda item: item[0],
            reverse=True
            )
        # Return top 10 results
        return [
            book for score, book in scored_books[:10]
        ]