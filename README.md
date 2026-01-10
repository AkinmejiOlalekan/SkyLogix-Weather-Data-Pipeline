# SkyLogix Weather Data Pipeline

## Project Overview

SkyLogix Transportation is a logistics and delivery company operating across multiple African cities, including Lagos, Accra, Nairobi, and Johannesburg. Due to the unpredictable nature of weather across these regions, SkyLogix faces operational challenges such as delivery delays, safety risks, and increased costs.

This project implements an automated weather data pipeline that collects real-time weather data, stores it centrally, and prepares it for analytics and dashboarding. The solution eliminates manual weather checks, improves data consistency, and enables proactive decision-making.

## Problem Statement

SkyLogix previously relied on manual and third-party weather applications, which led to:

- Delays in accessing weather information

- Inconsistent and fragmented data sources

- No historical weather data for trend analysis

- Limited integration with operational dashboards

These issues increased delivery risks, insurance costs, and reduced operational efficiency.


## Solution Overview

This project builds a simple, scalable, and cloud-ready data pipeline using the following tools:

- Python – Fetches and processes weather data from an external API

- MongoDB Atlas – Acts as the staging database for raw and processed weather data

- Airbyte (Cloud) – Replicates data from MongoDB into DuckDB

- Motherduck – Serves as the analytics and reporting layer

The pipeline supports incremental data loading, deduplication, and historical analysis.

## Project Architecture

![Alt text](image/skyligix.gif)


## Data Model (MongoDB)

Database: skylogix_weather
Collection: weather_data

Each document represents a weather snapshot for a city at a specific time.

### Sample Document

```
    {
        "_id": "Lagos_1704532000",
        "city_name": "Lagos",
        "temperature": 29.4,
        "feels_like": 32.1,
        "humidity": 80,
        "pressure": 1012,
        "weather_condition": "Clouds",
        "weather_description": "scattered clouds",
        "wind_speed": 3.6,
        "wind_direction": 180,
        "cloudiness": 40,
        "visibility": 10000,
        "rain_1h": 0,
        "timestamp": "2026-01-06T09:45:00Z",
        "updatedAt": "2026-01-06T09:45:00Z",
        "coordinates": {
        "lat": 6.45,
        "lon": 3.39
        }
}
```

## Python Ingestion Script

The Python script performs the following tasks:

1. Connects securely to MongoDB Atlas

2. Fetches real-time weather data from the OpenWeather API

3. Processes and flattens the API response

4. Performs bulk upserts into MongoDB

5. Automatically creates databases, collections, and indexes
