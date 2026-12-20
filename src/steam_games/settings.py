"""All paths and numeric decisions of the project in one place."""

from datetime import date
from pathlib import Path

from pydantic import BaseModel, ConfigDict

PROJECT_FOLDER = Path(__file__).resolve().parents[2]


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True)

    raw_file: Path = PROJECT_FOLDER / "data" / "raw" / "games.csv"
    processed_file: Path = PROJECT_FOLDER / "data" / "processed" / "games.csv"
    cleaning_report_file: Path = PROJECT_FOLDER / "reports" / "cleaning_report.json"
    figures_folder: Path = PROJECT_FOLDER / "reports" / "figures"

    # The day version 66 of the dataset was published.
    snapshot_date: date = date(2026, 12, 20)

    # A median playtime above 1000 hours is treated as a data error.
    max_playtime_minutes: int = 60_000

    # The share of positive reviews is too noisy for games with fewer reviews.
    min_reviews_for_rating: int = 10

    # A game with at least this many owners is called a "hit".
    hit_min_owners: int = 100_000

    # Popularity data is almost complete only for these release years.
    first_comparison_year: int = 2014
    last_comparison_year: int = 2020


SETTINGS = Settings()
