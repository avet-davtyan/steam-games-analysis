"""Run the whole project: load, clean, create features, save results."""

from matplotlib.figure import Figure

from steam_games import analysis, charts
from steam_games.cleaning import clean_games
from steam_games.features import add_features
from steam_games.loading import load_raw_games, load_raw_table, models_to_table
from steam_games.models import LanguageTier, PriceTier
from steam_games.settings import SETTINGS


def save_figure(figure: Figure, name: str) -> None:
    SETTINGS.figures_folder.mkdir(parents=True, exist_ok=True)
    figure.savefig(SETTINGS.figures_folder / f"{name}.png", dpi=150)


def main() -> None:
    print("Loading raw data...")
    raw_games = load_raw_games(SETTINGS.raw_file)

    print("Cleaning...")
    result = clean_games(raw_games)
    SETTINGS.cleaning_report_file.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.cleaning_report_file.write_text(result.report.model_dump_json(indent=2) + "\n")

    print("Creating features...")
    games = models_to_table([add_features(game) for game in result.games])
    SETTINGS.processed_file.parent.mkdir(parents=True, exist_ok=True)
    games.to_csv(SETTINGS.processed_file, index=False)

    print("Drawing charts...")
    column_summaries = analysis.summarize_raw_columns(load_raw_table(SETTINGS.raw_file))
    year_summaries = analysis.summarize_years(games)
    comparable_games = analysis.select_comparable_games(games)
    genre_summaries = analysis.summarize_genres(comparable_games, min_games=500)
    price_summaries = analysis.summarize_groups(comparable_games, "price_tier")
    language_summaries = analysis.summarize_groups(comparable_games, "language_tier")

    save_figure(charts.plot_raw_column_quality(column_summaries), "01_raw_column_quality")
    save_figure(charts.plot_popularity_coverage(year_summaries), "02_popularity_coverage")
    save_figure(charts.plot_games_per_year(year_summaries), "03_games_per_year")
    save_figure(charts.plot_price_tiers(games), "04_price_tiers")
    save_figure(charts.plot_genre_counts(games), "05_genres")
    save_figure(charts.plot_owner_ranges(games), "06_owner_ranges")
    save_figure(charts.plot_positive_share(games), "07_positive_share")
    save_figure(
        charts.plot_hit_share(
            analysis.sort_by_labels(price_summaries, [tier.value for tier in PriceTier]),
            "Share of hits by price",
        ),
        "08_hits_by_price",
    )
    save_figure(
        charts.plot_hit_share(
            analysis.sort_by_labels(language_summaries, [tier.value for tier in LanguageTier]),
            "Share of hits by number of languages",
        ),
        "09_hits_by_languages",
    )
    save_figure(
        charts.plot_hit_share(
            analysis.sort_by_hit_share(genre_summaries), "Share of hits by genre"
        ),
        "10_hits_by_genre",
    )
    save_figure(charts.plot_ai_usage(year_summaries), "11_ai_usage")
    save_figure(
        charts.plot_correlations(analysis.calculate_correlations(comparable_games)),
        "12_correlations",
    )
    print(f"Done. Clean games: {result.report.clean_rows:,}")


if __name__ == "__main__":
    main()
