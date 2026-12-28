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
# ShelfSpace – Library Lending Service

## Project Description
ShelfSpace is a Python-based Library Lending Service built using FastAPI. It supports book searching, checkout, returns, and loan tracking.

## Technologies Used
- Python
- FastAPI
- Uvicorn
- Pytest
- Pydantic

## Installation

```bash
pip install fastapi uvicorn httpx pytest
```

## Run the Application

```bash
python -m uvicorn main:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /books | Get all books |
| GET | /books/search?q=python | Search books by relevance |
| POST | /checkout | Borrow a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |

## Example Checkout Request

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Shanonlee"
}
```

## Example Search Request

```text
GET /books/search?q=python
```

## Error Handling
- HTTP 409: No copies available.
- HTTP 404: Loan not found.
- HTTP 400: Empty search query.

## Testing

Run all tests using:

```bash
python -m pytest -v
```

## Features
- In-memory book and loan repositories.
- Book checkout and return.
- Automatic due date calculation.
- Search relevance ranking.
- Custom exception handling.
- Automated API tests.
- ## Internship

This project was built during the remote [SDE internship](https://www.skill-me-intern.in/internships/software-engineering?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe SDE internship](https://img.shields.io/static/v1?label=SkillMe&message=SDE%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3188)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3188
## Internship

This project was built during the remote [SDE internship](https://www.skill-me-intern.in/internships/software-engineering?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe SDE internship](https://img.shields.io/static/v1?label=SkillMe&message=SDE%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3188)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3188
