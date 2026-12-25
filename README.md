# ShelfSpace – Library Lending Service

## About
ShelfSpace is a simple library lending service developed using Python. It manages books, copies, and borrowing records using an in-memory storage system.

## Features
- Add and manage books.
- Track available book copies.
- Checkout books.
- Return borrowed books.
- Set a 14-day loan period.
- Handle unavailable books and invalid loans.

## Project Structure

- models.py – Defines Book, Copy and Loan classes.
- store.py – Implements in-memory repositories.
- library_service.py – Handles library business logic.
- test_library.py – Contains unit tests.
- README.md – Project documentation.

## Technologies Used
- Python
- Dataclasses
- Pytest

## Installation

Install pytest:

```bash
python -m pip install pytest
```

## Run Tests

```bash
python -m pytest -v
```

## Test Results

All 5 unit tests passed successfully.