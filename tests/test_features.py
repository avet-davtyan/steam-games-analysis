import pytest
from examples import make_raw_game

from steam_games.cleaning import clean_game
from steam_games.features import add_features, get_price_tier
from steam_games.models import LanguageTier, PriceTier


def test_features_of_a_normal_game() -> None:
    game = add_features(clean_game(make_raw_game({})))
    assert game.release_year == 2019
    assert game.platform_count == 2
    assert game.language_tier == LanguageTier.FROM_2_TO_4
    assert game.is_multiplayer is True
    assert game.is_self_published is True
    assert game.positive_share == pytest.approx(0.9)
    assert game.owners_midpoint == 150_000
    assert game.is_hit is True
    assert game.playtime_hours == 2


def test_positive_share_needs_enough_reviews() -> None:
    game = add_features(clean_game(make_raw_game({"Positive": "3", "Negative": "0"})))
    assert game.total_reviews == 3
    assert game.positive_share is None


def test_unknown_popularity_gives_unknown_features() -> None:
    raw_game = make_raw_game({"Tags": "", "Positive": "0", "Negative": "0"})
    game = add_features(clean_game(raw_game))
    assert game.total_reviews is None
    assert game.is_hit is None


def test_price_tier_borders() -> None:
    assert get_price_tier(0) == PriceTier.FREE
    assert get_price_tier(4.99) == PriceTier.UNDER_5
    assert get_price_tier(5) == PriceTier.FROM_5_TO_10
    assert get_price_tier(10) == PriceTier.FROM_10_TO_20
    assert get_price_tier(20) == PriceTier.FROM_20
