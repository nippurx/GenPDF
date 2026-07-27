from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FlexibleModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class LayoutSpec(FlexibleModel):
    page_break_before: bool = False
    keep_together: bool = False
    width: str | None = None
    position: str | None = None


class Component(FlexibleModel):
    id: str
    type: str
    variant: str | None = None
    purpose: str | None = None
    importance: str | None = None
    source_span: str | None = None
    content: dict[str, Any] = Field(default_factory=dict)
    layout: LayoutSpec = Field(default_factory=LayoutSpec)
    style: dict[str, Any] = Field(default_factory=dict)


class Section(FlexibleModel):
    id: str
    title: str | None = None
    summary: str | None = None
    source_span: str | None = None
    components: list[Component] = Field(default_factory=list)
    layout: LayoutSpec = Field(default_factory=LayoutSpec)


class Asset(FlexibleModel):
    id: str
    type: str | None = None
    filename: str | None = None
    content: str | None = None
    alt_text: str | None = None


class Theme(FlexibleModel):
    style_name: str | None = None
    page_size: str = "A4"
    orientation: str = "portrait"
    density: str = "media"
    palette: dict[str, Any] = Field(default_factory=dict)
    typography: dict[str, Any] = Field(default_factory=dict)


class DocumentMeta(FlexibleModel):
    title: str = "Documento"
    subtitle: str | None = None
    language: str | None = None
    audience: str | None = None
    tone: str | None = None
    source_type: str | None = None
    editorial_goal: str | None = None


class Document(FlexibleModel):
    document: DocumentMeta
    theme: Theme = Field(default_factory=Theme)
    sections: list[Section] = Field(default_factory=list)
    assets: list[Asset] = Field(default_factory=list)
    qa: dict[str, Any] | list[Any] | None = None

    @field_validator("sections")
    @classmethod
    def require_sections(cls, value: list[Section]) -> list[Section]:
        if value is None:
            raise ValueError("sections es obligatorio")
        return value

