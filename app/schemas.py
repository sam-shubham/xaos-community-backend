from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


class ComplexPoint(BaseModel):
    real: float
    imag: float


class ViewWindow(BaseModel):
    rr: float
    ri: float


class PaletteSettings(BaseModel):
    type: str
    seed: int
    shift: int
    manualShift: int


class ColoringSettings(BaseModel):
    outColoring: int
    inColoring: int
    trueColorMode: int
    interiorColor: int


class FractalState(BaseModel):
    formula: str
    mode: Literal["mandelbrot", "julia"]
    center: ComplexPoint
    view: ViewWindow
    maxIterations: int
    bailout: float
    palette: PaletteSettings
    coloring: ColoringSettings
    angle: float
    range: float
    plane: int
    juliaSeed: ComplexPoint | None = None
    perturbation: dict[str, Any] | None = None
    engineState: dict[str, Any] | None = None


class SignupRequest(BaseModel):
    name: str = Field(min_length=1)
    username: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=6)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserResponse(BaseModel):
    id: str
    name: str
    username: str
    email: EmailStr
    createdAt: datetime


class AuthResponse(BaseModel):
    token: str
    user: UserResponse


class UsernameAvailabilityResponse(BaseModel):
    available: bool


class CommentCreateRequest(BaseModel):
    content: str = Field(min_length=1)


class CommentResponse(BaseModel):
    id: str
    content: str
    createdAt: datetime
    user: UserResponse


class PostStats(BaseModel):
    likesCount: int
    commentsCount: int
    remixesCount: int


class ParentPostPreview(BaseModel):
    id: str
    title: str | None
    caption: str | None
    previewImageUrl: str | None
    imageUrl: str | None


class PostCreateRequest(BaseModel):
    title: str | None = None
    caption: str | None = None
    tags: list[str] = Field(default_factory=list)
    previewImageUrl: str | None = None
    fractalState: FractalState | None = None
    customFormula: str | None = None
    customInit: str | None = None
    parentPostId: str | None = None

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, value: list[str]) -> list[str]:
        return [item.strip().lower() for item in value if item.strip()]

    @model_validator(mode="after")
    def validate_payload(self) -> "PostCreateRequest":
        if not self.title and not self.caption:
            raise ValueError("At least one of title or caption is required")
        if not self.previewImageUrl and self.fractalState is None:
            raise ValueError("Either previewImageUrl or fractalState is required")
        if bool(self.customFormula) != bool(self.customInit):
            raise ValueError("customFormula and customInit must be provided together")
        return self


class PostResponse(BaseModel):
    id: str
    authorId: str
    title: str
    caption: str
    tags: list[str]
    previewImageUrl: str | None
    fractalState: FractalState | None
    customFormula: str | None
    customInit: str | None
    parentPostId: str | None
    isRemix: bool
    isLegacy: bool
    stats: PostStats
    createdAt: datetime
    updatedAt: datetime
    user: UserResponse | None = None
    parentPost: ParentPostPreview | None = None
    comments: list[CommentResponse] = Field(default_factory=list)
