"""SQLite persistence for country records."""

import sqlite3
from pathlib import Path
from typing import Any


DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent / "countries.db"


class CountryDatabaseManager:
    """Create and manage country records in a SQLite database."""

    def __init__(self, database_path: str | Path = DEFAULT_DATABASE_PATH) -> None:
        self.database_path = Path(database_path)
        self.create_table()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_table(self) -> None:
        """Create the countries table if it does not already exist."""
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    country_name TEXT PRIMARY KEY,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL,
                    area REAL NOT NULL
                )
                """
            )

    def create_country(self, country: dict[str, Any]) -> dict[str, Any]:
        """Insert one country and return the inserted record."""
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO countries (country_name, capital, population, area)
                VALUES (:country_name, :capital, :population, :area)
                """,
                country,
            )
        return self.get_country(country["country_name"])  # type: ignore[return-value]

    def upsert_country(self, country: dict[str, Any]) -> None:
        """Insert or refresh one record, for repeatable scraper runs."""
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO countries (country_name, capital, population, area)
                VALUES (:country_name, :capital, :population, :area)
                ON CONFLICT(country_name) DO UPDATE SET
                    capital = excluded.capital,
                    population = excluded.population,
                    area = excluded.area
                """,
                country,
            )

    def get_countries(self) -> list[dict[str, Any]]:
        """Return every country ordered by its natural key."""
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT country_name, capital, population, area
                FROM countries
                ORDER BY country_name
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_country(self, country_name: str) -> dict[str, Any] | None:
        """Return one country by its name, or None when it is absent."""
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT country_name, capital, population, area
                FROM countries
                WHERE country_name = ?
                """,
                (country_name,),
            ).fetchone()
        return dict(row) if row is not None else None

    def update_country(
        self, country_name: str, updates: dict[str, Any]
    ) -> dict[str, Any] | None:
        """Update supplied fields and return the updated record, if present."""
        allowed_fields = {"capital", "population", "area"}
        invalid_fields = set(updates) - allowed_fields
        if invalid_fields:
            raise ValueError(f"Unsupported country fields: {sorted(invalid_fields)}")
        if not updates:
            raise ValueError("At least one field is required for an update.")

        assignments = ", ".join(f"{field} = ?" for field in updates)
        values = [*updates.values(), country_name]
        with self._connect() as connection:
            cursor = connection.execute(
                f"UPDATE countries SET {assignments} WHERE country_name = ?",
                values,
            )
            if cursor.rowcount == 0:
                return None
        return self.get_country(country_name)

    def delete_country(self, country_name: str) -> bool:
        """Delete a country and report whether a row was removed."""
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM countries WHERE country_name = ?",
                (country_name,),
            )
        return cursor.rowcount > 0
