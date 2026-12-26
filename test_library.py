import pytest
from models import Book, Copy
from store import BookRepository, LoanRepository
from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)
@pytest.fixture
def setup_library():
    book_repo = BookRepository()
    loan_repo = LoanRepository()
    book = Book("Python Basics", "John Smith", "12345")
    copy = Copy(1, book)
    book_repo.add(book)
    book_repo.add_copy(copy)
    service = LibraryService(book_repo, loan_repo)
    return service, copy

def test_successful_checkout(setup_library):
    service, copy = setup_library
    loan = service.checkout("12345", "Shanonlee")
    assert loan.borrower_name == "Shanonlee"
    assert copy.is_available == False
    assert loan.returned == False


def test_checkout_no_copies_available(setup_library):
    service, copy = setup_library

    service.checkout("12345", "Shanonlee")

    with pytest.raises(NoCopyAvailableError):
        service.checkout("12345", "John")


def test_successful_return(setup_library):
    service, copy = setup_library

    loan = service.checkout("12345", "Shanonlee")

    service.return_copy(loan.loan_id)

    assert loan.returned == True
    assert copy.is_available == True


def test_return_already_returned(setup_library):
    service, copy = setup_library

    loan = service.checkout("12345", "Shanonlee")

    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        service.return_copy(loan.loan_id)


def test_loan_not_found(setup_library):
    service, copy = setup_library

    with pytest.raises(LoanNotFoundError):
        service.return_copy(999)
 