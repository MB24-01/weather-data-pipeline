# Morocco Real-Time Weather Analytics

An end-to-end, one-command data engineering demo. It collects live weather data
from Open-Meteo, stores it in PostgreSQL, transforms it with dbt, orchestrates
updates with Airflow, and serves a ready-to-use Apache Superset dashboard.

No API key, account, or credit card is required.

## What you get

- Real weather data for Casablanca, Rabat, Marrakech, Tangier, and Agadir
- The latest 24 hours loaded automatically on first startup
- Automatic updates every 5 minutes with Apache Airflow
- dbt staging and mart models
- A preconfigured Superset database, datasets, charts, and dashboard
- Six ready-to-present visualizations:
  - current average temperature
  - current average wind speed
  - 24-hour temperature trend by city
  - temperature comparison by city
  - weather-condition distribution
  - latest detailed observations

## Architecture

```text
Open-Meteo API → Airflow → PostgreSQL → dbt → Superset
```

![Project architecture](images/Project%20Architecture.PNG)

## Quick start

Requirements: Docker Desktop with Docker Compose.

```bash
git clone https://github.com/omaarelsherif/Real-Time-Weather-Data-Pipeline-using-Airflow-dbt-Docker.git
cd Real-Time-Weather-Data-Pipeline-using-Airflow-dbt-Docker
docker compose up -d
```

The first startup can take a few minutes while Docker downloads the images,
loads recent weather data, runs dbt, initializes Superset, and imports the
dashboard.

Check that initialization finished:

```bash
docker compose ps -a
```

Expected one-shot service statuses:

```text
weather-init    Exited (0)
dbt             Exited (0)
superset-init   Exited (0)
```

Open the ready-made dashboard:

**http://localhost:8088/superset/dashboard/morocco-live-weather/**

Superset credentials:

```text
username: admin
password: admin
```

Airflow is available at **http://localhost:8000**. The DAG is named
`weather-api-dbt-orchestrator` and runs every five minutes.

## Useful commands

Follow initialization logs:

```bash
docker compose logs -f weather-init dbt superset-init
```

Stop the project:

```bash
docker compose down
```

## Data models

- `dev.raw_weather_data`: raw Open-Meteo observations
- `dev.stg_weather_data`: cleaned and deduplicated observations
- `dev.weather_report`: dashboard-ready detailed data
- `dev.daily_average`: daily averages by city

## Stack

- Apache Airflow 3.0
- Apache Superset 3.0
- dbt-postgres 1.9
- PostgreSQL 14
- Redis 7
- Docker Compose
- Open-Meteo API
