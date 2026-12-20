"""Cleaning: remove rows that are not released games and mark hidden missing values."""

from datetime import date

from steam_games.models import CleanGame, CleaningReport, CleaningResult, RawGame
from steam_games.settings import SETTINGS

SOFTWARE_GENRES = {
    "Accounting",
    "Animation & Modeling",
    "Audio Production",
    "Design & Illustration",
    "Education",
    "Game Development",
    "Photo Editing",
    "Software Training",
    "Utilities",
    "Video Production",
    "Web Publishing",
}

GAME_GENRES = {
    "Action",
    "Adventure",
    "Casual",
    "Massively Multiplayer",
    "RPG",
    "Racing",
    "Simulation",
    "Sports",
    "Strategy",
}

MISSING_TEXTS = {"", "None", "N/A"}

# A few language cells contain pieces of HTML or line breaks instead of a clean list.
BROKEN_LANGUAGE_MARKERS = ["[b]", "&amp;", ";", "\\r", "\\n"]


def split_text(text: str) -> list[str]:
    """Split "Action, Indie" into ["Action", "Indie"]."""
    parts: list[str] = []
    for part in text.split(","):
        clean_part = part.strip()
        if clean_part != "":
            parts.append(clean_part)
    return parts


def parse_languages(text: str) -> list[str] | None:
    """Convert "['English', 'German']" to a list. Broken cells become None."""
    for marker in BROKEN_LANGUAGE_MARKERS:
        if marker in text:
            return None
    text_without_symbols = text.replace("[", "").replace("]", "").replace("'", "")
    return split_text(text_without_symbols)


def parse_company(text: str) -> str | None:
    clean_text = text.strip()
    if clean_text in MISSING_TEXTS:
        return None
    return clean_text


def parse_owner_range(text: str) -> tuple[int, int]:
    """Convert "20000 - 50000" to (20000, 50000)."""
    minimum, maximum = text.split(" - ")
    return int(minimum), int(maximum)


def is_playtest(game: RawGame) -> bool:
    """Playtests are temporary test versions of other games in the dataset."""
    return "playtest" in game.name.lower()


def is_software(game: RawGame) -> bool:
    """Steam also sells programs, for example video editors. They are not games."""
    genres = set(split_text(game.genres))
    has_software_genre = len(genres & SOFTWARE_GENRES) > 0
    has_game_genre = len(genres & GAME_GENRES) > 0
    return has_software_genre and not has_game_genre


def is_unreleased(game: RawGame) -> bool:
    return game.release_date > SETTINGS.snapshot_date


def has_popularity_data(game: RawGame) -> bool:
    """Tell real zeros from data that was never collected.

    Tags, reviews, owners and playtime come from the same source (Steam Spy).
    When a game has no tags and no reviews, the source did not know the game.
    """
    has_tags = game.tags != ""
    has_reviews = game.positive_reviews + game.negative_reviews > 0
    return has_tags or has_reviews


def clean_price(game: RawGame) -> float:
    """Prefer the price before a discount, when the dataset has it."""
    if game.initial_price is not None:
        return game.initial_price
    return game.price


def clean_metacritic_score(game: RawGame) -> int | None:
    """A score of 0 means that Metacritic has no page for the game."""
    if game.metacritic_score == 0:
        return None
    return game.metacritic_score


def clean_playtime(game: RawGame) -> int | None:
    """A playtime of 0 means "not measured". Huge values are data errors."""
    if game.median_playtime_minutes == 0:
        return None
    if game.median_playtime_minutes > SETTINGS.max_playtime_minutes:
        return None
    return game.median_playtime_minutes


def clean_supported_languages(game: RawGame) -> list[str] | None:
    """Every game has at least one language, so an empty list means "unknown"."""
    languages = parse_languages(game.supported_languages)
    if languages == []:
        return None
    return languages


def clean_game(game: RawGame) -> CleanGame:
    """Convert one raw game to a clean game."""
    owners_min: int | None = None
    owners_max: int | None = None
    positive_reviews: int | None = None
    negative_reviews: int | None = None
    median_playtime_minutes: int | None = None

    if has_popularity_data(game):
        owners_min, owners_max = parse_owner_range(game.estimated_owners)
        positive_reviews = game.positive_reviews
        negative_reviews = game.negative_reviews
        median_playtime_minutes = clean_playtime(game)

    return CleanGame(
        app_id=game.app_id,
        name=game.name.strip(),
        release_date=game.release_date,
        price=clean_price(game),
        dlc_count=game.dlc_count,
        achievement_count=game.achievement_count,
        windows=game.windows,
        mac=game.mac,
        linux=game.linux,
        genres=split_text(game.genres),
        categories=split_text(game.categories),
        languages=clean_supported_languages(game),
        audio_languages=parse_languages(game.full_audio_languages),
        developers=parse_company(game.developers),
        publishers=parse_company(game.publishers),
        uses_ai=game.uses_ai,
        metacritic_score=clean_metacritic_score(game),
        owners_min=owners_min,
        owners_max=owners_max,
        positive_reviews=positive_reviews,
        negative_reviews=negative_reviews,
        median_playtime_minutes=median_playtime_minutes,
    )


def count_reviews(game: CleanGame) -> int:
    if game.positive_reviews is None or game.negative_reviews is None:
        return 0
    return game.positive_reviews + game.negative_reviews


def remove_duplicates(games: list[CleanGame]) -> list[CleanGame]:
    """Keep the most reviewed store page of every game.

    Two rows are the same game when name, developer and release date are equal.
    """
    unique_games: list[CleanGame] = []
    best_games: dict[tuple[str, str, date], CleanGame] = {}

    for game in games:
        if game.developers is None:
            # Without a developer we cannot be sure that two rows are the same game.
            unique_games.append(game)
            continue

        key = (game.name, game.developers, game.release_date)
        best_game = best_games.get(key)
        if best_game is None or count_reviews(game) > count_reviews(best_game):
            best_games[key] = game

    unique_games.extend(best_games.values())
    unique_games.sort(key=lambda game: game.app_id)
    return unique_games


def clean_games(raw_games: list[RawGame]) -> CleaningResult:
    """Run all cleaning steps and count the removed rows."""
    playtests_removed = 0
    software_removed = 0
    unreleased_removed = 0
    games: list[CleanGame] = []

    for raw_game in raw_games:
        if is_playtest(raw_game):
            playtests_removed += 1
        elif is_software(raw_game):
            software_removed += 1
        elif is_unreleased(raw_game):
            unreleased_removed += 1
        else:
            games.append(clean_game(raw_game))

    unique_games = remove_duplicates(games)

    report = CleaningReport(
        raw_rows=len(raw_games),
        playtests_removed=playtests_removed,
        software_removed=software_removed,
        unreleased_removed=unreleased_removed,
        duplicates_removed=len(games) - len(unique_games),
        clean_rows=len(unique_games),
    )
    return CleaningResult(games=unique_games, report=report)
