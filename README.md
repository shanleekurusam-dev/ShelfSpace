# ShelfSpace – Library Lending Service

## Project Description

ShelfSpace is a Python-based Library Lending Service built using FastAPI and SQLite. It allows users to search for books, borrow available copies, return borrowed books, and track loan details.

The project was developed in three stages, progressing from in-memory storage to REST APIs and SQLite-based persistence with caching and concurrency safety.

## Features

- Add and manage books.
- Track available and borrowed book copies.
- Checkout books with a 14-day loan period.
- Return borrowed books.
- Search books by title and author.
- Rank search results based on relevance.
- Store books, copies, and loans in SQLite.
- Use an LRU-style cache for repeated searches.
- Track cache hits and misses.
- Invalidate cache after checkout and return.
- Handle concurrent checkout attempts safely.
- Handle unavailable books and invalid loans.
- Provide REST API endpoints using FastAPI.

## Technologies Used

- Python
- FastAPI
- SQLite
- Uvicorn
- Pytest
- Pydantic
- Dataclasses

## Project Structure

```text
ShelfSpace/
├── models.py
├── store.py
├── database.py
├── sqlite_store.py
├── library_service.py
├── main.py
├── test_library.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_week3.py
└── README.md
```

## Installation

Install the required packages:

```bash
python -m pip install fastapi uvicorn httpx pytest
```

## Database

ShelfSpace uses SQLite for persistent storage.

The database contains three tables:

- `books` – Stores book details.
- `copies` – Stores individual book copies and availability.
- `loans` – Stores borrowing and return records.

The database is initialized automatically when the application starts.

## Run the Application

```bash
python -m uvicorn main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/books` | Get books with pagination |
| GET | `/books/search?q=python` | Search books by relevance |
| POST | `/checkout` | Borrow a book |
| POST | `/return/{loan_id}` | Return a borrowed book |
| GET | `/loans/{loan_id}` | Get loan details |

## Example Checkout Request

```json
{
  "isbn": "ISBN001",
  "borrower_name": "User 1"
}
```

## Caching

ShelfSpace uses an LRU-style in-memory cache to improve repeated book searches.

- Uses OrderedDict to manage cache order.
- Cache capacity is limited to 5 entries.
- Tracks cache hits and misses.
- Invalidates cached results after checkout and return.

## Concurrency Safety

SQLite transactions using `BEGIN IMMEDIATE` help prevent two users from checking out the same last available copy.

A concurrent checkout test verifies that only one user succeeds when two users attempt to borrow the same available copy.

## Error Handling

- HTTP 400 – Invalid or empty search query.
- HTTP 404 – Loan not found.
- HTTP 409 – No copies available or book already returned.

## Testing

Run all tests:

```bash
python -m pytest -v
```

**Current test result: 17 tests passed successfully.**

Tests cover:

- Library service operations.
- FastAPI endpoints.
- Search ranking and pagination.
- Search cache functionality.
- Concurrent checkout safety.
- SQLite sold-out integration.

## Internship

This project was developed during a remote Software Development Engineer (SDE) internship at **SkillMe**.

The project was completed through weekly milestones covering library service development, REST API implementation, database persistence, caching, and concurrency safety.

Each weekly milestone was reviewed by the internship team.