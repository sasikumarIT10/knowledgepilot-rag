"""Reusable HTTP guard helpers for FastAPI endpoints."""

from typing import TypeVar

from fastapi import HTTPException, status

T = TypeVar("T")


def require_found(obj: T | None, detail: str = "Resource not found") -> T:
    """Return *obj* if it is not ``None``; otherwise raise HTTP 404.

    Eliminates the repeated pattern::

        if obj is None:
            raise HTTPException(status_code=404, detail="…")
    """
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
        )
    return obj
