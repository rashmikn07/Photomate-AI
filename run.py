"""Beginner-friendly launcher for PhotoMate AI."""

from __future__ import annotations

import webbrowser
from threading import Timer

import uvicorn

from app.config import HOST, PORT


def _open_browser() -> None:
    webbrowser.open(f"http://{HOST}:{PORT}")


if __name__ == "__main__":
    print("=" * 56)
    print("  PhotoMate AI - Capture Your Mood. Create Your Story.")
    print(f"  Starting Creative Studio at http://{HOST}:{PORT}")
    print("=" * 56)
    Timer(1.4, _open_browser).start()
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=False)
