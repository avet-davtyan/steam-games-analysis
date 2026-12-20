"""Pydantic models for every stage of the data: raw, clean and with features."""

from datetime import date, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def parse_release_date(text: str) -> date:
    """Convert text such as "Aug 1, 2023" to a date."""
    return datetime.strptime(text, "%b %d, %Y").date()


def empty_text_to_none(text: str) -> str | None:
    """Convert an empty CSV cell to None."""
    if text.strip() == "":
        return None
    return text


class RawGame(BaseModel):
    """One row of games.csv. Columns that the project does not use are ignored."""

    model_config = ConfigDict(frozen=True)

    app_id: int = Field(alias="AppID")
    name: str = Field(alias="Name")
    release_date: Annotated[date, BeforeValidator(parse_release_date)] = Field(alias="Release date")
    estimated_owners: str = Field(alias="Estimated owners")
    price: float = Field(alias="Price", ge=0)
    initial_price: Annotated[float | None, BeforeValidator(empty_text_to_none)] = Field(
        alias="Initial price"
    )
    dlc_count: int = Field(alias="DLC count", ge=0)
    supported_languages: str = Field(alias="Supported languages")
    full_audio_languages: str = Field(alias="Full audio languages")
    windows: bool = Field(alias="Windows")
    mac: bool = Field(alias="Mac")
    linux: bool = Field(alias="Linux")
    metacritic_score: int = Field(alias="Metacritic score", ge=0, le=100)
    positive_reviews: int = Field(alias="Positive", ge=0)
    negative_reviews: int = Field(alias="Negative", ge=0)
    achievement_count: int = Field(alias="Achievements", ge=0)
    median_playtime_minutes: int = Field(alias="Median playtime forever", ge=0)
    developers: str = Field(alias="Developers")
    publishers: str = Field(alias="Publishers")
    categories: str = Field(alias="Categories")
    genres: str = Field(alias="Genres")
    tags: str = Field(alias="Tags")
    uses_ai: Annotated[bool | None, BeforeValidator(empty_text_to_none)] = Field(alias="Uses AI")


class CleanGame(BaseModel):
    """One game after cleaning. None always means "we do not know"."""

    model_config = ConfigDict(frozen=True)

    app_id: int
    name: str
    release_date: date
    price: float
    dlc_count: int
    achievement_count: int
    windows: bool
    mac: bool
    linux: bool
    genres: list[str]
    categories: list[str]
    languages: list[str] | None
    audio_languages: list[str] | None
    developers: str | None
    publishers: str | None
    uses_ai: bool | None
    metacritic_score: int | None
    owners_min: int | None
    owners_max: int | None
    positive_reviews: int | None
    negative_reviews: int | None
    median_playtime_minutes: int | None


class PriceTier(StrEnum):
    FREE = "Free"
    UNDER_5 = "Under $5"
    FROM_5_TO_10 = "$5 to $10"
    FROM_10_TO_20 = "$10 to $20"
    FROM_20 = "$20 and more"


class LanguageTier(StrEnum):
    ONE = "1 language"
    FROM_2_TO_4 = "2 to 4"
    FROM_5_TO_9 = "5 to 9"
    FROM_10 = "10 and more"


class GameWithFeatures(CleanGame):
    """A clean game together with the features created in features.py."""

    release_year: int
    release_month: int
    age_years: float
    is_free: bool
    price_tier: PriceTier
    platform_count: int
    genre_count: int
    language_count: int | None
    language_tier: LanguageTier | None
    has_full_audio: bool | None
    is_multiplayer: bool
    is_self_published: bool | None
    total_reviews: int | None
    positive_share: float | None
    owners_midpoint: float | None
    is_hit: bool | None
    playtime_hours: float | None


class CleaningReport(BaseModel):
    """How many rows every cleaning step removed."""

    model_config = ConfigDict(frozen=True)

    raw_rows: int
    playtests_removed: int
    software_removed: int
    unreleased_removed: int
    duplicates_removed: int
    clean_rows: int


class CleaningResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    games: list[CleanGame]
    report: CleaningReport


class ColumnSummary(BaseModel):
    """Quality of one raw column."""

    model_config = ConfigDict(frozen=True)

    column: str
    missing_share: float
    zero_share: float
    unique_values: int


class YearSummary(BaseModel):
    """Games released in one year."""

    model_config = ConfigDict(frozen=True)

    year: int
    games: int
    popularity_data_share: float
    ai_share: float


class GroupSummary(BaseModel):
    """Success of one group of games, for example one genre."""

    model_config = ConfigDict(frozen=True)

    group: str
    games: int
    hit_share: float
    median_positive_share: float
