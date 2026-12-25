"""Keeps the book list and saves receipts for borrowed books."""
import os
from datetime import date, timedelta

from flask import safe_join

RECEIPT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "receipts")

BOOKS = {
    1: {"title": "Wings of Fire", "author": "A. P. J. Abdul Kalam", "borrower": None, "due": None},
    2: {"title": "The Guide", "author": "R. K. Narayan", "borrower": None, "due": None},
    3: {"title": "Clean Code", "author": "Robert C. Martin", "borrower": None, "due": None},
}


def lend(book_id, borrower, days):
    book = BOOKS[book_id]
    book["borrower"] = borrower
    book["due"] = date.today() + timedelta(days=days)
    return book


def give_back(book_id):
    BOOKS[book_id].update(borrower=None, due=None)
    return BOOKS[book_id]


def save_receipt(book_id, book):
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    name = f"receipt-{book_id}.txt"
    with open(safe_join(RECEIPT_DIR, name), "w", encoding="utf-8") as handle:
        handle.write(f"{book['title']}\nBorrower: {book['borrower']}\nDue: {book['due']}\n")
    return name
