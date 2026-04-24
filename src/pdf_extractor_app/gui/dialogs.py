"""Dialog helpers for the Tkinter GUI."""

from __future__ import annotations

from tkinter import messagebox


def show_error(title: str, message: str) -> None:
    """Show an error dialog."""
    messagebox.showerror(title, message)


def show_info(title: str, message: str) -> None:
    """Show an informational dialog."""
    messagebox.showinfo(title, message)

