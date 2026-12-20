"""All charts of the project. Every function returns one matplotlib figure."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from steam_games.models import ColumnSummary, GroupSummary, PriceTier, YearSummary

BLUE = "#257de0"
ORANGE = "#f47230"
LIGHT_GRAY = "#e6e6e6"
DARK_TEXT = "#191919"
GRAY_TEXT = "#666666"

# Without this setting matplotlib reads "$5 to $10" as a math formula.
plt.rcParams["text.parse_math"] = False


def create_chart(title: str, height: float = 4.5) -> tuple[Figure, Axes]:
    """Create an empty chart in the common style."""
    figure, axes = plt.subplots(figsize=(9, height), layout="constrained")
    axes.set_title(title, loc="left", fontsize=13, color=DARK_TEXT, pad=12)
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(LIGHT_GRAY)
    axes.tick_params(colors=GRAY_TEXT, length=0)
    axes.set_axisbelow(True)
    return figure, axes


def draw_horizontal_bars(
    axes: Axes, labels: list[str], values: list[float], value_labels: list[str]
) -> None:
    """Draw bars from top to bottom with the value written next to each bar."""
    bars = axes.barh(labels, values, color=BLUE, height=0.7)
    axes.bar_label(bars, labels=value_labels, padding=4, color=GRAY_TEXT, fontsize=9)
    axes.invert_yaxis()
    axes.margins(x=0.1)
    axes.xaxis.set_visible(False)
    axes.spines["bottom"].set_visible(False)


def plot_raw_column_quality(summaries: list[ColumnSummary]) -> Figure:
    """Compare visible missing values with zeros, the possible hidden ones."""
    selected: list[ColumnSummary] = []
    for summary in summaries:
        if summary.missing_share + summary.zero_share > 0.05:
            selected.append(summary)
    selected.sort(key=lambda summary: summary.missing_share + summary.zero_share, reverse=True)

    columns = [summary.column for summary in selected]
    missing_shares = [summary.missing_share for summary in selected]
    zero_shares = [summary.zero_share for summary in selected]

    figure, axes = create_chart("Raw data: empty cells and zeros in each column", height=9)
    axes.barh(columns, missing_shares, color=BLUE, edgecolor="white", label="Empty")
    axes.barh(
        columns, zero_shares, left=missing_shares, color=ORANGE, edgecolor="white", label="Zero"
    )
    axes.invert_yaxis()
    axes.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    axes.grid(axis="x", color=LIGHT_GRAY)
    axes.legend(frameon=False, loc="lower right")
    return figure


def plot_games_per_year(summaries: list[YearSummary]) -> Figure:
    recent = [summary for summary in summaries if summary.year >= 2006]
    years = [str(summary.year) for summary in recent]
    games = [summary.games for summary in recent]

    figure, axes = create_chart("Number of games released on Steam per year")
    bars = axes.bar(years, games, color=BLUE, width=0.75)
    axes.bar_label(bars, fmt="{:,.0f}", padding=3, color=GRAY_TEXT, fontsize=8)
    axes.yaxis.set_visible(False)
    axes.tick_params(axis="x", labelsize=9)
    return figure


def plot_popularity_coverage(summaries: list[YearSummary]) -> Figure:
    recent = [summary for summary in summaries if summary.year >= 2014]
    years = [summary.year for summary in recent]
    shares = [summary.popularity_data_share for summary in recent]

    figure, axes = create_chart("Share of games with review and owner data, by release year")
    axes.plot(years, shares, color=BLUE, linewidth=2, marker="o", markersize=7)
    for year, share in zip(years, shares, strict=True):
        axes.annotate(
            f"{share:.0%}",
            (year, share),
            xytext=(4, 8),
            textcoords="offset points",
            color=GRAY_TEXT,
            fontsize=9,
        )
    axes.set_ylim(0, 1.12)
    axes.set_xticks(years)
    axes.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    axes.grid(axis="y", color=LIGHT_GRAY)
    return figure


def plot_ai_usage(summaries: list[YearSummary]) -> Figure:
    recent = [summary for summary in summaries if summary.year >= 2018]
    years = [str(summary.year) for summary in recent]
    shares = [summary.ai_share for summary in recent]

    figure, axes = create_chart("Share of games that disclose the use of AI, by release year")
    bars = axes.bar(years, shares, color=BLUE, width=0.6)
    axes.bar_label(bars, fmt="{:.1%}", padding=3, color=GRAY_TEXT, fontsize=9)
    axes.yaxis.set_visible(False)
    return figure


def plot_price_tiers(games: pd.DataFrame) -> Figure:
    labels = [tier.value for tier in PriceTier]
    shares: list[float] = []
    for label in labels:
        shares.append(float((games["price_tier"] == label).mean()))
    value_labels = [f"{share:.0%}" for share in shares]

    figure, axes = create_chart("Share of games in each price group", height=3.2)
    draw_horizontal_bars(axes, labels, shares, value_labels)
    return figure


def plot_genre_counts(games: pd.DataFrame, top: int = 12) -> Figure:
    genre_counts = games["genres"].explode().value_counts().head(top)
    labels = [str(genre) for genre in genre_counts.index]
    shares = [float(count) / len(games) for count in genre_counts]
    value_labels = [f"{share:.0%}" for share in shares]

    figure, axes = create_chart("Most common genres (a game can have several)")
    draw_horizontal_bars(axes, labels, shares, value_labels)
    return figure


def plot_owner_ranges(games: pd.DataFrame) -> Figure:
    """Show how many games reached each range of owners."""
    games_with_data = games[games["owners_min"].notna()]
    labels: list[str] = []
    counts: list[float] = []
    for owners_min in sorted(games_with_data["owners_min"].unique()):
        labels.append(f"from {owners_min:,.0f}")
        counts.append(float(games_with_data["owners_min"].eq(owners_min).sum()))
    value_labels = [f"{count:,.0f}" for count in counts]

    figure, axes = create_chart("Number of games in each range of estimated owners", height=5)
    draw_horizontal_bars(axes, labels, counts, value_labels)
    return figure


def plot_positive_share(games: pd.DataFrame) -> Figure:
    positive_shares = games["positive_share"].dropna()
    median = float(positive_shares.median())

    figure, axes = create_chart("Share of positive reviews (games with at least 10 reviews)")
    axes.hist(positive_shares, bins=40, range=(0, 1), color=BLUE, edgecolor="white")
    axes.axvline(median, color=DARK_TEXT, linewidth=1.5, linestyle="--")
    axes.annotate(
        f"Median: {median:.0%}",
        (median, 1),
        xycoords=("data", "axes fraction"),
        xytext=(-6, -12),
        textcoords="offset points",
        ha="right",
        color=DARK_TEXT,
    )
    axes.xaxis.set_major_formatter(PercentFormatter(xmax=1))
    axes.yaxis.set_major_formatter("{x:,.0f}")
    axes.set_ylabel("Games", color=GRAY_TEXT)
    axes.grid(axis="y", color=LIGHT_GRAY)
    return figure


def plot_hit_share(summaries: list[GroupSummary], title: str) -> Figure:
    """Compare groups by the share of games with at least 100,000 owners."""
    labels = [summary.group for summary in summaries]
    shares = [summary.hit_share for summary in summaries]
    value_labels = [f"{summary.hit_share:.0%} ({summary.games:,} games)" for summary in summaries]

    height = 1.2 + 0.4 * len(summaries)
    figure, axes = create_chart(title, height=height)
    draw_horizontal_bars(axes, labels, shares, value_labels)
    return figure


def plot_correlations(correlations: pd.DataFrame) -> Figure:
    labels = [str(column).replace("_", " ") for column in correlations.columns]
    positions = range(len(labels))
    color_map = LinearSegmentedColormap.from_list("diverging", [ORANGE, "#f2f2f2", BLUE])

    figure, axes = create_chart("Spearman correlation between numerical features", height=8)
    axes.imshow(correlations.to_numpy(), cmap=color_map, vmin=-1, vmax=1)
    axes.set_xticks(positions, labels=labels, rotation=45, ha="right")
    axes.set_yticks(positions, labels=labels)
    axes.spines["bottom"].set_visible(False)

    for row in positions:
        for column in positions:
            value = float(correlations.to_numpy()[row, column])
            axes.text(
                column, row, f"{value:.2f}", ha="center", va="center", fontsize=8, color=DARK_TEXT
            )
    return figure
