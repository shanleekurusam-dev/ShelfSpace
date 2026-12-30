from concurrent.futures import ThreadPoolExecutor

from database import initialize_database
from models import Book, Copy
from sqlite_store import SqliteBookRepository, SqliteLoanRepository
from library_service import LibraryService, NoCopyAvailableError


def create_service(db_path):
    initialize_database(str(db_path))

    book_repository = SqliteBookRepository(str(db_path))
    loan_repository = SqliteLoanRepository(str(db_path))

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="ISBN001"
    )

    book_repository.add(book)

    copy = Copy(
        copy_id=1,
        book=book
    )

    book_repository.add_copy(copy)

    service = LibraryService(
        book_repository,
        loan_repository
    )

    return service, book_repository


# Test 1: Repeated search should use cache
def test_search_cache_hit(tmp_path):
    service, book_repository = create_service(
        tmp_path / "cache_test.db"
    )

    original_list = book_repository.list
    calls = {"count": 0}

    def counting_list():
        calls["count"] += 1
        return original_list()

    book_repository.list = counting_list

    service.search_books("python")
    service.search_books("python")

    assert calls["count"] == 1
    assert service.cache_hits == 1
    assert service.cache_misses == 1


# Test 2: Only one user can checkout the last copy
def test_concurrent_checkout(tmp_path):
    service, book_repository = create_service(
        tmp_path / "concurrent_test.db"
    )

    def checkout(name):
        try:
            service.checkout("ISBN001", name)
            return "success"
        except NoCopyAvailableError:
            return "failed"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(
            checkout,
            ["User 1", "User 2"]
        ))

    assert results.count("success") == 1
    assert results.count("failed") == 1


# Test 3: Checkout should fail when no copies are available
def test_sold_out_integration(tmp_path):
    service, book_repository = create_service(
        tmp_path / "sold_out_test.db"
    )

    service.checkout("ISBN001", "User 1")

    try:
        service.checkout("ISBN001", "User 2")
        assert False, "Expected NoCopyAvailableError"
    except NoCopyAvailableError:
        pass