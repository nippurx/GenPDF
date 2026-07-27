from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class MarkdownDoc:
    body: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


def read_markdown(path: str) -> MarkdownDoc:
    text = Path(path).read_text(encoding="utf-8")
    metadata: dict[str, Any] = {}
    body = text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            raw_meta, body = parts[1], parts[2].lstrip()
            for line in raw_meta.splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    metadata[key.strip()] = value.strip().strip("\"'")
    return MarkdownDoc(body=body, metadata=metadata)

