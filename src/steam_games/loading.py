"""Reading games.csv."""

import csv
from collections.abc import Sequence
from pathlib import Path

import pandas as pd
from pydantic import BaseModel

from steam_games.models import RawGame


def load_raw_games(path: Path) -> list[RawGame]:
    """Read the CSV file and validate every row."""
    games: list[RawGame] = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            games.append(RawGame.model_validate(row))
    return games


def load_raw_table(path: Path) -> pd.DataFrame:
    """Read the CSV file as plain text, so that nothing is converted silently."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def models_to_table(models: Sequence[BaseModel]) -> pd.DataFrame:
    """Convert pydantic models to a pandas table with one row per model."""
    rows = [model.model_dump() for model in models]
    return pd.DataFrame(rows)
