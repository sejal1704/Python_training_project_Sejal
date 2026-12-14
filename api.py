"""FastAPI service exposing country records."""

import sqlite3
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Response, status
from pydantic import BaseModel, ConfigDict, Field

from database import CountryDatabaseManager


class CountryCreate(BaseModel):
    country_name: str = Field(min_length=1)
    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(ge=0)


class CountryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    capital: str | None = Field(default=None, min_length=1)
    population: int | None = Field(default=None, ge=0)
    area: float | None = Field(default=None, ge=0)


app = FastAPI(title="Country Data API", version="1.0.0")
database = CountryDatabaseManager()


@app.get("/countries")
def get_countries() -> list[dict]:
    return database.get_countries()


@app.get("/countries/{country_name}")
def get_country(country_name: Annotated[str, Path(min_length=1)]) -> dict:
    country = database.get_country(country_name)
    if country is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Country not found")
    return country


@app.post("/countries", status_code=status.HTTP_201_CREATED)
def create_country(country: CountryCreate) -> dict:
    try:
        return database.create_country(country.model_dump())
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A country with this name already exists",
        ) from error


@app.put("/countries/{country_name}")
def update_country(
    country_name: Annotated[str, Path(min_length=1)],
    country: CountryUpdate,
) -> dict:
    updates = country.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide at least one field to update",
        )
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Updated fields cannot be null",
        )
    updated = database.update_country(country_name, updates)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Country not found")
    return updated


@app.delete("/countries/{country_name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_country(country_name: Annotated[str, Path(min_length=1)]) -> Response:
    if not database.delete_country(country_name):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Country not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
