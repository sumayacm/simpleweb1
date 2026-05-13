"""
Guestbook — a deliberately tiny end-to-end webapp.

Request flow you can trace by reading top-to-bottom:
  1. Browser GETs "/"               -> read_messages() reads from SQLite, renders index.html
  2. Browser submits the HTML form  -> post_message() inserts a row, then redirects back to "/"
  3. Browser follows the redirect   -> step 1 again, now showing the new message

Everything lives in one file on purpose: easier to see how the pieces fit.
"""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

BASE_DIR = Path(__file__).parent
DB_PATH = os.environ.get("GUESTBOOK_DB", str(BASE_DIR / "guestbook.db"))

app = FastAPI()
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT    NOT NULL,
                message    TEXT    NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def read_messages(request: Request):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT name, message, created_at FROM messages ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return templates.TemplateResponse(
        "index.html", {"request": request, "messages": rows}
    )


@app.post("/messages")
def post_message(name: str = Form(...), message: str = Form(...)):
    name = name.strip()[:50]
    message = message.strip()[:500]
    if name and message:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO messages (name, message) VALUES (?, ?)",
                (name, message),
            )
    return RedirectResponse(url="/", status_code=303)


@app.get("/healthz")
def healthz():
    return {"ok": True}
