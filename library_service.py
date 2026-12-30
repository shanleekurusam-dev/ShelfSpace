from models import Loan
from datetime import date, timedelta
from collections import OrderedDict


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

        self.search_cache = OrderedDict()
        self.cache_capacity = 5
        self.cache_hits = 0
        self.cache_misses = 0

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

        try:
            self.loan_repository.add(loan)
        except ValueError:
            raise NoCopyAvailableError("No copies available")

        available_copy.is_available = False

        # Invalidate search cache after checkout
        self.search_cache.clear()

        return loan

    def return_copy(self, loan_id):
        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError("Loan not found")

        if loan.returned:
            raise LoanAlreadyReturnedError("Book already returned")

        if hasattr(self.loan_repository, "return_loan"):

            result = self.loan_repository.return_loan(loan_id)

            if result == "not_found":
                raise LoanNotFoundError("Loan not found")

            if result == "already_returned":
                raise LoanAlreadyReturnedError("Book already returned")

            if result == "success":
                self.search_cache.clear()
                return self.loan_repository.get(loan_id)

        loan.returned = True
        loan.copy.is_available = True

        # Invalidate search cache after return
        self.search_cache.clear()

        return loan

    def search_books(self, query):
        if not query or not query.strip():
            return []

        query = query.strip().lower()

        # Check cache
        if query in self.search_cache:
            self.cache_hits += 1
            self.search_cache.move_to_end(query)
            return list(self.search_cache[query])

        self.cache_misses += 1

        scored_books = []

        for book in self.book_repository.list():
            score = 0

            title = book.title.lower()
            author = book.author.lower()

            if title == query:
                score += 10

            if query in title:
                score += 5

            if query in author:
                score += 3

            if score > 0:
                scored_books.append((score, book))

        scored_books.sort(
            key=lambda item: item[0],
            reverse=True
        )

        results = [
            book for score, book in scored_books[:10]
        ]

        # Store in cache
        self.search_cache[query] = results

        if len(self.search_cache) > self.cache_capacity:
            self.search_cache.popitem(last=False)

        return list(results)