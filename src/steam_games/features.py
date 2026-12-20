"""Feature engineering: new columns calculated from a clean game."""

from steam_games.models import CleanGame, GameWithFeatures, LanguageTier, PriceTier
from steam_games.settings import SETTINGS

MULTIPLAYER_CATEGORIES = {"Multi-player", "MMO", "PvP", "Co-op"}
DAYS_IN_YEAR = 365.25


def get_price_tier(price: float) -> PriceTier:
    if price == 0:
        return PriceTier.FREE
    if price < 5:
        return PriceTier.UNDER_5
    if price < 10:
        return PriceTier.FROM_5_TO_10
    if price < 20:
        return PriceTier.FROM_10_TO_20
    return PriceTier.FROM_20


def get_language_count(game: CleanGame) -> int | None:
    if game.languages is None:
        return None
    return len(game.languages)


def get_language_tier(language_count: int | None) -> LanguageTier | None:
    if language_count is None:
        return None
    if language_count == 1:
        return LanguageTier.ONE
    if language_count < 5:
        return LanguageTier.FROM_2_TO_4
    if language_count < 10:
        return LanguageTier.FROM_5_TO_9
    return LanguageTier.FROM_10


def get_has_full_audio(game: CleanGame) -> bool | None:
    if game.audio_languages is None:
        return None
    return len(game.audio_languages) > 0


def get_platform_count(game: CleanGame) -> int:
    platforms = [game.windows, game.mac, game.linux]
    return platforms.count(True)


def get_is_multiplayer(game: CleanGame) -> bool:
    for category in game.categories:
        if category in MULTIPLAYER_CATEGORIES:
            return True
    return False


def get_is_self_published(game: CleanGame) -> bool | None:
    """Self-published games usually come from small independent studios."""
    if game.developers is None or game.publishers is None:
        return None
    return game.developers == game.publishers


def get_total_reviews(game: CleanGame) -> int | None:
    if game.positive_reviews is None or game.negative_reviews is None:
        return None
    return game.positive_reviews + game.negative_reviews


def get_positive_share(game: CleanGame, total_reviews: int | None) -> float | None:
    """Share of positive reviews, only for games with enough reviews."""
    if game.positive_reviews is None or total_reviews is None:
        return None
    if total_reviews < SETTINGS.min_reviews_for_rating:
        return None
    return game.positive_reviews / total_reviews


def get_owners_midpoint(game: CleanGame) -> float | None:
    if game.owners_min is None or game.owners_max is None:
        return None
    return (game.owners_min + game.owners_max) / 2


def get_is_hit(game: CleanGame) -> bool | None:
    if game.owners_min is None:
        return None
    return game.owners_min >= SETTINGS.hit_min_owners


def get_playtime_hours(game: CleanGame) -> float | None:
    if game.median_playtime_minutes is None:
        return None
    return game.median_playtime_minutes / 60


def add_features(game: CleanGame) -> GameWithFeatures:
    """Create all new features for one game."""
    age_days = (SETTINGS.snapshot_date - game.release_date).days
    language_count = get_language_count(game)
    total_reviews = get_total_reviews(game)

    return GameWithFeatures(
        **game.model_dump(),
        release_year=game.release_date.year,
        release_month=game.release_date.month,
        age_years=age_days / DAYS_IN_YEAR,
        is_free=game.price == 0,
        price_tier=get_price_tier(game.price),
        platform_count=get_platform_count(game),
        genre_count=len(game.genres),
        language_count=language_count,
        language_tier=get_language_tier(language_count),
        has_full_audio=get_has_full_audio(game),
        is_multiplayer=get_is_multiplayer(game),
        is_self_published=get_is_self_published(game),
        total_reviews=total_reviews,
        positive_share=get_positive_share(game, total_reviews),
        owners_midpoint=get_owners_midpoint(game),
        is_hit=get_is_hit(game),
        playtime_hours=get_playtime_hours(game),
    )
