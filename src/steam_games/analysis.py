"""Calculations that answer the questions of the project."""

import pandas as pd

from steam_games.models import ColumnSummary, GroupSummary, YearSummary
from steam_games.settings import SETTINGS

CORRELATION_COLUMNS = [
    "price",
    "release_year",
    "platform_count",
    "language_count",
    "genre_count",
    "dlc_count",
    "achievement_count",
    "metacritic_score",
    "positive_share",
    "total_reviews",
    "owners_midpoint",
    "playtime_hours",
]


def summarize_raw_columns(raw_table: pd.DataFrame) -> list[ColumnSummary]:
    """Measure empty cells and zeros in every raw column."""
    summaries: list[ColumnSummary] = []
    for column in raw_table.columns:
        values = raw_table[column]
        summary = ColumnSummary(
            column=column,
            missing_share=float(values.isin(["", "[]", "None"]).mean()),
            zero_share=float(values.isin(["0", "0.0"]).mean()),
            unique_values=values.nunique(),
        )
        summaries.append(summary)
    return summaries


def summarize_years(games: pd.DataFrame) -> list[YearSummary]:
    """Count games and measure data coverage for every release year."""
    summaries: list[YearSummary] = []
    for year in sorted(games["release_year"].unique()):
        games_of_year = games.loc[games["release_year"].eq(year)]
        summary = YearSummary(
            year=year,
            games=len(games_of_year),
            popularity_data_share=float(games_of_year["owners_min"].notna().mean()),
            ai_share=float(games_of_year["uses_ai"].eq(True).mean()),
        )
        summaries.append(summary)
    return summaries


def select_comparable_games(games: pd.DataFrame) -> pd.DataFrame:
    """Keep the release years in which popularity data is almost complete.

    Comparing success in other years would compare data coverage, not games.
    """
    is_in_period = games["release_year"].between(
        SETTINGS.first_comparison_year, SETTINGS.last_comparison_year
    )
    has_data = games["is_hit"].notna()
    return games[is_in_period & has_data]


def summarize_group(group: str, games: pd.DataFrame) -> GroupSummary:
    return GroupSummary(
        group=group,
        games=len(games),
        hit_share=float(games["is_hit"].astype(float).mean()),
        median_positive_share=float(games["positive_share"].median()),
    )


def summarize_groups(games: pd.DataFrame, column: str) -> list[GroupSummary]:
    """Compare the success of games for every value of one column."""
    summaries: list[GroupSummary] = []
    for value in games[column].dropna().unique():
        games_of_group = games.loc[games[column].eq(value)]
        summaries.append(summarize_group(str(value), games_of_group))
    return summaries


def summarize_genres(games: pd.DataFrame, min_games: int) -> list[GroupSummary]:
    """Compare genres. A game with three genres is counted in all three."""
    games_by_genre = games.explode("genres")
    summaries: list[GroupSummary] = []
    for summary in summarize_groups(games_by_genre, "genres"):
        if summary.games >= min_games:
            summaries.append(summary)
    return summaries


def sort_by_hit_share(summaries: list[GroupSummary]) -> list[GroupSummary]:
    return sorted(summaries, key=lambda summary: summary.hit_share, reverse=True)


def sort_by_labels(summaries: list[GroupSummary], labels: list[str]) -> list[GroupSummary]:
    """Put groups in their natural order, for example from cheap to expensive."""
    return sorted(summaries, key=lambda summary: labels.index(summary.group))


def calculate_correlations(games: pd.DataFrame) -> pd.DataFrame:
    """Spearman correlation works with ranks, so huge outliers do not dominate it."""
    return games[CORRELATION_COLUMNS].corr(method="spearman")
