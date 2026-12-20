# Steam Games Analysis

Exploratory data analysis, cleaning and feature engineering of the
[Steam Games Dataset](https://www.kaggle.com/datasets/fronkongames/steam-games-dataset)
(156,468 products, 46 columns, MIT license).

**Question:** what do successful games on Steam have in common?

The full analysis with comments is in
[notebooks/steam_games_analysis.ipynb](notebooks/steam_games_analysis.ipynb).

## Main conclusions

1. **Most zeros in reviews, owners and Metacritic scores are hidden missing values.**
   Popularity data exists for 92–100% of the games from 2014–2020, but only for 1% of the games from 2026.
2. **The market is crowded.** About 1,500 games were released in 2014 and more than 34,000 in 2026.
3. **Success is unequal.** 1% of the games received about 75% of all reviews.
4. **Hits are translated more.** 37% of the games with 10 or more languages have at least
   100,000 owners, compared with 8% of the games with one language. This is a relation, not proof of a cause.
5. **Rating and popularity are different things.** Their correlation is only 0.11.

![Popularity data by release year](reports/figures/02_popularity_coverage.png)
![Share of hits by number of languages](reports/figures/09_hits_by_languages.png)

## How to run

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
```

Download the data (542 MB, too large for GitHub). The command uses version 66, the one analysed here:

```bash
mkdir -p data/raw && curl -L -o data/raw/games.csv "https://www.kaggle.com/api/v1/datasets/download/fronkongames/steam-games-dataset/games.csv?datasetVersionNumber=66"
```

Create the clean data, the cleaning report and all charts:

```bash
uv run steam-games
```

Open the notebook:

```bash
uv run jupyter lab notebooks/steam_games_analysis.ipynb
```

## Structure

```text
src/steam_games/
    settings.py    paths and numeric decisions
    models.py      pydantic models: raw game, clean game, game with features, summaries
    loading.py     reading and validating games.csv
    cleaning.py    cleaning rules
    features.py    new features
    analysis.py    calculations for the analysis
    charts.py      charts
    pipeline.py    runs everything
notebooks/         analysis with comments and conclusions
reports/           cleaning report and charts
tests/             tests of the cleaning rules and features
```

## Code quality

Every row is validated with pydantic. The code is checked with pyright in strict mode,
and `Any` and `cast` are forbidden by the ruff configuration.

```bash
uv run pyright
```

```bash
uv run ruff check
```

```bash
uv run pytest
```
