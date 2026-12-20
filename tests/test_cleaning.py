from datetime import date

import pytest
from examples import make_raw_game
from pydantic import ValidationError

from steam_games.cleaning import clean_game, clean_games, parse_languages


def test_raw_row_is_converted_to_correct_types() -> None:
    game = make_raw_game({})
    assert game.release_date == date(2019, 8, 1)
    assert game.linux is True
    assert game.uses_ai is None


def test_invalid_raw_row_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_raw_game({"Price": "-1"})


def test_price_before_discount_is_preferred() -> None:
    assert clean_game(make_raw_game({})).price == 9.99
    assert clean_game(make_raw_game({"Initial price": ""})).price == 4.99


def test_zero_metacritic_score_means_missing() -> None:
    assert clean_game(make_raw_game({})).metacritic_score is None
    assert clean_game(make_raw_game({"Metacritic score": "80"})).metacritic_score == 80


def test_popularity_is_missing_when_it_was_never_collected() -> None:
    game = clean_game(make_raw_game({"Tags": "", "Positive": "0", "Negative": "0"}))
    assert game.owners_min is None
    assert game.positive_reviews is None


def test_zero_reviews_are_real_when_the_game_has_tags() -> None:
    game = clean_game(make_raw_game({"Positive": "0", "Negative": "0"}))
    assert game.positive_reviews == 0
    assert game.owners_min == 100_000


def test_impossible_playtime_is_missing() -> None:
    game = clean_game(make_raw_game({"Median playtime forever": "1714283"}))
    assert game.median_playtime_minutes is None


def test_languages() -> None:
    assert parse_languages("['English', 'German']") == ["English", "German"]
    assert parse_languages("[]") == []
    assert parse_languages("['English[b][/b]']") is None


def test_rows_outside_the_project_scope_are_removed() -> None:
    result = clean_games(
        [
            make_raw_game({}),
            make_raw_game({"AppID": "2", "Name": "Example Game Playtest"}),
            make_raw_game({"AppID": "3", "Name": "Editor", "Genres": "Utilities"}),
            make_raw_game({"AppID": "4", "Name": "Future", "Release date": "Mar 1, 2027"}),
        ]
    )
    assert result.report.playtests_removed == 1
    assert result.report.software_removed == 1
    assert result.report.unreleased_removed == 1
    assert result.report.clean_rows == 1


def test_most_reviewed_duplicate_is_kept() -> None:
    result = clean_games([make_raw_game({}), make_raw_game({"AppID": "2", "Positive": "500"})])
    assert result.report.duplicates_removed == 1
    assert result.games[0].app_id == 2
