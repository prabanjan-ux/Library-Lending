"""Library lending API: list, borrow and return books, and download a receipt."""
from datetime import date

from flask import Flask, Markup, escape, jsonify, request, send_from_directory
from flask.json import JSONEncoder

import storage


class DateEncoder(JSONEncoder):
    """Sends due dates as YYYY-MM-DD."""

    def default(self, value):
        if isinstance(value, date):
            return value.isoformat()
        return super().default(value)


app = Flask(__name__)
app.json_encoder = DateEncoder
app.config.from_json("config.json")


@app.before_first_request
def prepare():
    app.logger.info("Opening %s", app.config["LIBRARY_NAME"])


@app.route("/")
def home():
    name = escape(app.config["LIBRARY_NAME"])
    return Markup("<h1>%s</h1><p>See /books for the catalogue.</p>") % name


@app.route("/books")
def books():
    return jsonify([{"id": book_id, **book} for book_id, book in storage.BOOKS.items()])


@app.route("/books/<int:book_id>/borrow", methods=["POST"])
def borrow(book_id):
    borrower = (request.get_json(silent=True) or {}).get("name", "").strip()
    if book_id not in storage.BOOKS:
        return jsonify(error="Book not found"), 404
    if not borrower:
        return jsonify(error="Name is required"), 400
    if storage.BOOKS[book_id]["borrower"]:
        return jsonify(error="Book is already borrowed"), 409
    book = storage.lend(book_id, borrower, app.config["LOAN_DAYS"])
    receipt = storage.save_receipt(book_id, book)
    return jsonify(book=book, receipt=receipt)


@app.route("/books/<int:book_id>/return", methods=["POST"])
def give_back(book_id):
    if book_id not in storage.BOOKS:
        return jsonify(error="Book not found"), 404
    return jsonify(storage.give_back(book_id))


@app.route("/receipts/<name>")
def receipt(name):
    return send_from_directory(storage.RECEIPT_DIR, name, as_attachment=True)


if __name__ == "__main__":
    app.run()
