from __future__ import annotations

from html import escape
import re
from pathlib import Path
from typing import Any


def assert_file_exists(path: str, label: str) -> Path:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"ERROR: no existe {label}: {file_path}")
    if not file_path.is_file():
        raise FileNotFoundError(f"ERROR: {label} no es un archivo: {file_path}")
    return file_path


_ALLOWED_TAG_RE = re.compile(r"</?(?:b|i|u|br)\s*/?>", re.IGNORECASE)


def xml(text: Any) -> str:
    if text is None:
        return ""
    raw = str(text)
    placeholders: dict[str, str] = {}

    def stash(match: re.Match[str]) -> str:
        token = f"___GENPDF_TAG_{len(placeholders)}___"
        tag = match.group(0)
        placeholders[token] = "<br/>" if tag.lower().startswith("<br") else tag
        return token

    protected = _ALLOWED_TAG_RE.sub(stash, raw)
    escaped = escape(protected).replace("\n", "<br/>")
    for token, tag in placeholders.items():
        escaped = escaped.replace(token, tag)
    return escaped


def strip_for_pdf(text: Any) -> str:
    if text is None:
        return ""
    return str(text).replace("\u2610", "[ ]")


def extract_text_from_content(value: Any, indent: int = 0) -> str:
    prefix = "  " * indent
    if value is None:
        return ""
    if isinstance(value, str):
        return prefix + value
    if isinstance(value, (int, float, bool)):
        return prefix + str(value)
    if isinstance(value, list):
        parts = []
        for item in value:
            rendered = extract_text_from_content(item, indent)
            if rendered:
                parts.append(rendered)
        return "\n".join(parts)
    if isinstance(value, dict):
        parts = []
        for key, item in value.items():
            rendered = extract_text_from_content(item, indent + 1)
            if rendered:
                if isinstance(item, (dict, list)):
                    parts.append(f"{prefix}{key}:\n{rendered}")
                else:
                    parts.append(f"{prefix}{key}: {rendered.strip()}")
        return "\n".join(parts)
    return prefix + str(value)


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]
