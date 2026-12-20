"""Example data shared by the tests."""

from steam_games.models import RawGame

RAW_ROW = {
    "AppID": "1",
    "Name": "Example Game",
    "Release date": "Aug 1, 2019",
    "Estimated owners": "100000 - 200000",
    "Price": "4.99",
    "Initial price": "9.99",
    "DLC count": "0",
    "Supported languages": "['English', 'German']",
    "Full audio languages": "[]",
    "Windows": "True",
    "Mac": "False",
    "Linux": "True",
    "Metacritic score": "0",
    "Positive": "90",
    "Negative": "10",
    "Achievements": "5",
    "Median playtime forever": "120",
    "Developers": "Studio",
    "Publishers": "Studio",
    "Categories": "Single-player,Co-op",
    "Genres": "Action,Indie",
    "Tags": "Action",
    "Uses AI": "",
}


def make_raw_game(changes: dict[str, str]) -> RawGame:
    """Create a raw game and replace some of its cells."""
    row = RAW_ROW | changes
    return RawGame.model_validate(row)
