"""Centralized user-facing messages for the desktop UI.

The editor intentionally keeps a compact terminal/ASCII vocabulary so status
messages, validation errors and empty states look consistent in every view.
"""
from __future__ import annotations

import re


class MessageCatalog:
    """Small presentation catalog; no view should invent status copy inline."""

    READY = "[ READY ]"
    INFO = "[ INFO  ]"
    OK = "[ OK    ]"
    WARN = "[ WARN  ]"
    ERROR = "[ ERROR ]"
    LOAD = "[ LOAD  ]"
    APPLY = "[ APPLY ]"
    PREVIEW = "[ PREV  ]"
    ENTRY_PLACEHOLDERS = {
        "date_from": "From YYYY-MM-DD",
        "date_to": "To YYYY-MM-DD",
        "image_name": "Image name",
        "date_time": "YYYY-MM-DD HH:MM:SS",
    }

    @classmethod
    def format(cls, label: str, text: object) -> str:
        value = cls.single_line(text)
        return f"[ {label:<5} ] {value}" if value else f"[ {label:<5} ]"

    @staticmethod
    def single_line(value: object) -> str:
        return re.sub(r"\s+", " ", str(value)).strip()

    @classmethod
    def ensure(cls, value: object) -> str:
        """Normalize legacy callers while keeping one central visual format."""
        text = cls.single_line(value)
        return text if text.startswith("[") else cls.format("INFO", text)

    @classmethod
    def ready(cls) -> str:
        return cls.READY

    @classmethod
    def loaded(cls, name: object) -> str:
        return cls.format("LOAD", name)

    @classmethod
    def applying(cls, label: object) -> str:
        return cls.format("APPLY", f"Applying {label}...")

    @classmethod
    def applied(cls, label: object) -> str:
        return cls.format("OK", f"Applied: {label}")

    @classmethod
    def ok(cls, message: object) -> str:
        return cls.format("OK", message)

    @classmethod
    def error(cls, error: object) -> str:
        return cls.format("ERROR", error)

    @classmethod
    def warning(cls, message: object) -> str:
        return cls.format("WARN", message)

    @classmethod
    def preview(cls, message: object) -> str:
        return cls.format("PREV", message)

    @classmethod
    def entry_placeholder(cls, kind: str) -> str:
        try:
            return cls.ENTRY_PLACEHOLDERS[kind]
        except KeyError as exc:
            raise ValueError(f"Unknown entry placeholder: {kind}") from exc

    @classmethod
    def loading_card(cls, name: object) -> str:
        return f"{cls.format('INFO', 'Loading...')}\n{cls.single_line(name)}"

    @classmethod
    def unreadable_card(cls, name: object) -> str:
        return f"{cls.format('ERROR', 'Unreadable image')}\n{cls.single_line(name)}"

    @classmethod
    def placeholder(cls, kind: str) -> str:
        if kind == "upload":
            return (
                "+--------------------------+\n"
                "| UPLOAD AN IMAGE TO START |\n"
                "|                          |\n"
                "|    [ UPLOAD IMAGE ]      |\n"
                "+--------------------------+"
            )
        if kind == "gallery":
            return (
                "+--------------------------+\n"
                "|      SELECT AN IMAGE     |\n"
                "|       FROM GALLERY       |\n"
                "+--------------------------+"
            )
        return (
            "+--------------------------+\n"
            "|     KERNEL PREVIEW       |\n"
            "|       APPEARS HERE       |\n"
            "+--------------------------+"
        )
