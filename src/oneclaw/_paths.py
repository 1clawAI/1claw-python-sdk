"""Putting caller-supplied names into URL paths."""

from __future__ import annotations

from urllib.parse import quote


def encode_segment(name: str) -> str:
    """Encode a name as one path segment."""
    # The HTTP client resolves these into a parent path, which can name another resource.
    if name in (".", ".."):
        raise ValueError(f'{name!r} cannot be used as a name in a URL path')
    return quote(name, safe="")
