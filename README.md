# Country Data Pipeline

An end-to-end project that scrapes the first 20 countries from
[Scrape This Site](https://www.scrapethissite.com/pages/simple/), stores them in
SQLite, serves them through FastAPI, and exports a CSV and population-versus-area
scatter plot.

## 1. Set up the environment

From PowerShell in this project folder:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. Scrape and load the first 20 records

```powershell
python country_scraper.py
```

This creates `countries.db` and inserts or refreshes the 20 scraped records.
Country name is the table's natural primary key, so rerunning the scraper does
not create duplicates.

## 3. Start the API

In a PowerShell terminal in the project folder:

```powershell
python -m uvicorn api:app --reload
```

Open `http://127.0.0.1:8000/docs` to explore the API. Available routes:

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/countries` | List all countries |
| GET | `/countries/{country_name}` | Get a country by its exact name |
| POST | `/countries` | Create a country |
| PUT | `/countries/{country_name}` | Update supplied country fields |
| DELETE | `/countries/{country_name}` | Delete a country |

The database manager's `create_country`, `get_countries`, `get_country`,
`update_country`, and `delete_country` methods provide the CRUD layer.

## 4. Run the client and generate deliverables

Keep the API running, then open a second terminal:

```powershell
python client.py
```

The client prints the DataFrame and creates:

- `exported_countries.csv`
- `population_vs_area.png`

## 5. Run tests

```powershell
python -m unittest discover -s tests -v
```
