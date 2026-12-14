from contextlib import closing
from pathlib import Path
import sqlite3

from flask import Flask, abort, redirect, render_template, request, url_for


app = Flask(__name__)
DB_NAME = Path(__file__).with_name("books.db")


def connectdb() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(connectdb()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                judul VARCHAR(100) NOT NULL,
                penulis VARCHAR(100) NOT NULL
            )
            """
        )
        conn.commit()


@app.route("/")
def index():
    with closing(connectdb()) as conn:
        books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    return render_template("index.html", books=books)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        judul = request.form.get("judul", "").strip()
        penulis = request.form.get("penulis", "").strip()
        if not judul or not penulis:
            return render_template(
                "add.html",
                judul=judul,
                penulis=penulis,
                error="Judul dan penulis wajib diisi.",
            ), 400
        if len(judul) > 100 or len(penulis) > 100:
            return render_template(
                "add.html",
                judul=judul,
                penulis=penulis,
                error="Judul dan penulis maksimal 100 karakter.",
            ), 400

        with closing(connectdb()) as conn:
            conn.execute(
                "INSERT INTO books (judul, penulis) VALUES (?, ?)",
                (judul, penulis),
            )
            conn.commit()
        return redirect(url_for("index"))
    return render_template("add.html", judul="", penulis="")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id: int):
    with closing(connectdb()) as conn:
        book = conn.execute("SELECT * FROM books WHERE id = ?", (id,)).fetchone()
    if book is None:
        abort(404)

    if request.method == "POST":
        judul = request.form.get("judul", "").strip()
        penulis = request.form.get("penulis", "").strip()
        if not judul or not penulis:
            return render_template(
                "edit.html",
                book=book,
                judul=judul,
                penulis=penulis,
                error="Judul dan penulis wajib diisi.",
            ), 400
        if len(judul) > 100 or len(penulis) > 100:
            return render_template(
                "edit.html",
                book=book,
                judul=judul,
                penulis=penulis,
                error="Judul dan penulis maksimal 100 karakter.",
            ), 400

        with closing(connectdb()) as conn:
            conn.execute(
                "UPDATE books SET judul = ?, penulis = ? WHERE id = ?",
                (judul, penulis, id),
            )
            conn.commit()
        return redirect(url_for("index"))

    return render_template("edit.html", book=book, judul=book["judul"], penulis=book["penulis"])


@app.post("/delete/<int:id>")
def delete(id: int):
    with closing(connectdb()) as conn:
        conn.execute("DELETE FROM books WHERE id = ?", (id,))
        conn.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=6001, debug=False)
