"""Fetch API data, print a DataFrame, and export a CSV and scatter plot."""

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import requests


API_URL = "http://127.0.0.1:8000/countries"
OUTPUT_DIRECTORY = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIRECTORY / "exported_countries.csv"
PLOT_PATH = OUTPUT_DIRECTORY / "population_vs_area.png"


def fetch_countries(api_url: str = API_URL) -> list[dict[str, Any]]:
    response = requests.get(api_url, timeout=30)
    response.raise_for_status()
    countries = response.json()
    if not isinstance(countries, list):
        raise ValueError("The countries API response must be a JSON list.")
    if not countries:
        raise ValueError("The API returned no countries; run the scraper first.")
    return countries


def export_results(countries: list[dict[str, Any]]) -> None:
    frame = pd.DataFrame(countries)
    expected_columns = ["country_name", "capital", "population", "area"]
    missing_columns = set(expected_columns) - set(frame.columns)
    if missing_columns:
        raise ValueError(f"API response is missing columns: {sorted(missing_columns)}")

    frame = frame[expected_columns]
    print(frame.to_string(index=False))
    frame.to_csv(CSV_PATH, index=False)

    figure, axis = plt.subplots(figsize=(9, 6))
    axis.scatter(frame["population"], frame["area"], alpha=0.8)
    axis.set_title("Population vs. Area of Countries")
    axis.set_xlabel("Population")
    axis.set_ylabel("Area (sq. km)")
    axis.grid(True, linestyle="--", alpha=0.5)
    figure.tight_layout()
    figure.savefig(PLOT_PATH, dpi=150)
    plt.close(figure)
    print(f"\nCSV exported to: {CSV_PATH}")
    print(f"Scatter plot saved to: {PLOT_PATH}")


def main() -> None:
    export_results(fetch_countries())


if __name__ == "__main__":
    main()
