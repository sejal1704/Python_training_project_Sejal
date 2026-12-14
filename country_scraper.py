"""Scrape the first 20 country records and load them into SQLite."""

from typing import Any

import requests
from bs4 import BeautifulSoup

from database import CountryDatabaseManager


SOURCE_URL = "https://www.scrapethissite.com/pages/simple/"
COUNTRY_LIMIT = 20


def scrape_countries(limit: int = COUNTRY_LIMIT) -> list[dict[str, Any]]:
    """Fetch and parse the first ``limit`` country cards from the source page."""
    if limit < 1:
        raise ValueError("The country limit must be at least 1.")

    response = requests.get(
        SOURCE_URL,
        headers={"User-Agent": "CountryDataPipeline/1.0"},
        timeout=30,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    countries: list[dict[str, Any]] = []

    for card in soup.select(".country")[:limit]:
        name = card.select_one(".country-name")
        capital = card.select_one(".country-capital")
        population = card.select_one(".country-population")
        area = card.select_one(".country-area")
        if not all((name, capital, population, area)):
            raise ValueError("A country card is missing one or more required fields.")

        countries.append(
            {
                "country_name": name.get_text(" ", strip=True),
                "capital": capital.get_text(" ", strip=True),
                "population": int(population.get_text(strip=True)),
                "area": float(area.get_text(strip=True)),
            }
        )

    if len(countries) != limit:
        raise ValueError(
            f"Expected {limit} country records but found {len(countries)}."
        )
    return countries


def main() -> None:
    countries = scrape_countries()
    database = CountryDatabaseManager()
    for country in countries:
        database.upsert_country(country)
    print(f"Loaded {len(countries)} countries into {database.database_path}")


if __name__ == "__main__":
    main()
