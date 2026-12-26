from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
def test_get_books():
    response = client.get("/books")
    assert response.status_code == 200
    assert len(response.json()) == 20
def test_search_books():
    response = client.get("/books/search?q=python")
    assert response.status_code == 200
    assert len(response.json()) > 0
def test_checkout_book():
    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Test User"
        }
    )
    assert response.status_code == 200
    assert response.json()["returned"] is False
def test_return_book():
    checkout = client.post(
        "/checkout",
        json={
            "isbn": "ISBN002",
            "borrower_name": "Test User"
        }
    )
    loan_id = checkout.json()["loan_id"]
    response = client.post(f"/return/{loan_id}")
    assert response.status_code == 200
    assert response.json()["loan"]["returned"] is True
def test_get_loan():
    checkout = client.post(
        "/checkout",
        json={
            "isbn": "ISBN003",
            "borrower_name": "Test User"
        }
    )
    loan_id = checkout.json()["loan_id"]
    response = client.get(f"/loans/{loan_id}")
    assert response.status_code == 200
def test_checkout_unavailable_book():
    client.post("/checkout", json={
        "isbn": "ISBN004",
        "borrower_name": "User 1"
    })

    response = client.post("/checkout", json={
        "isbn": "ISBN004",
        "borrower_name": "User 2"
    })

    assert response.status_code == 409


def test_nonexistent_loan():
    response = client.get("/loans/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Loan not found"


def test_search_ranking():
    response = client.get("/books/search?q=python")

    assert response.status_code == 200

    books = response.json()

    assert len(books) > 0
    assert books[0]["title"] == "Python Programming"