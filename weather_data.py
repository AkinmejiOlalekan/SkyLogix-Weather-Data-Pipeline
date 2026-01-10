import os
import requests
import logging

from dotenv import load_dotenv
from datetime import datetime
from pymongo import MongoClient, UpdateOne

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
    filename="process_etl.log",
    encoding="utf-8",
    filemode="a",
)
logger = logging.getLogger(__name__)

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = "skylogix_weather"
COLLECTION_NAME = "weather_data"
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


CITIES = [
    {"name": "Lagos", "lat":6.4550575, "lon": 3.3941795},
    {"name": "Accra", "lat": 5.5571096, "lon": -0.2012376},
    {"name": "Nairobi", "lat": -1.30326415, "lon": 36.826384099341595},
    {"name": "Johannesburg", "lat": -26.205, "lon": 28.049722}
]

class WeatherCollector:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DATABASE_NAME]
        self.collection = self.db[COLLECTION_NAME]
        self._setup_indexes()

    def _setup_indexes(self):
        """ Creating indexes for better performance """

        self.collection.create_index([("city", 1), ("timestamp", -1)])
        self.collection.create_index("updatedAt")

        logger.info("Database indexes created successfully")

    def fetch_weather(self, city_info):
        """ Getting current weather for better performance """

        url = "https://api.openweathermap.org/data/2.5/weather"

        param = {
            "lat": city_info["lat"],
            "lon": city_info["lon"],
            "appid": OPENWEATHER_API_KEY,
            "units": "metric"
        }

        try:
            response = requests.get(url, params=param, timeout=10)
            response.raise_for_status()
            return response.json()
        
        except Exception as e:
            logger.error(f"Error fetching weather for {city_info['name']}: {e}")
            return None
        
    def processed_weather_data(self, raw_data, city_name):
        """ Flattening API response into a standard format """

        if not raw_data:
            return None
        
        now = datetime.utcnow()

        return{
            "_id": f"{city_name}_{int(now.timestamp())}",
            "city_name": city_name,
            "temperature": raw_data["main"]["temp"],
            "feels_like": raw_data["main"]["feels_like"],
            "humidity": raw_data["main"]["humidity"],
            "pressure": raw_data["main"]["pressure"],
            "weather_condition": raw_data["weather"][0]["main"],
            "weather_description": raw_data["weather"][0]["description"],
            "wind_speed": raw_data["wind"]["speed"],
            "wind_direction": raw_data["wind"].get("deg", 0),
            "cloudiness": raw_data["clouds"]["all"],
            "visibility": raw_data.get("visibility", 10000),
            "rain_1h": raw_data.get("rain", {}).get("1h", 0),
            "timestamp": datetime.fromtimestamp(raw_data["dt"]),
            "updatedAt": now,
            "coordinates": {
                "lat": raw_data["coord"]["lat"],
                "lon": raw_data["coord"]["lon"]
            }
        }
    
    
    def collect_all_weather(self):
        """ Main collection process """

        logger.info(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting weather collection")
        
        records = []
        for city in CITIES:
            raw_data = self.fetch_weather(city)
            if raw_data:
                processed = self.processed_weather_data(raw_data, city["name"])
                if processed:
                    records.append(processed)
                    logger.info(f"Collected data for {city['name']}: {processed['temperature']}C, {processed['weather_description']}")

        if records:
            self.upsert_records(records)

        logger.info(f"Collection complete. Processed {len(records)} cities.\n")


    def upsert_records(self, records):
        """ Insert or Update recors in MongoDB """

        operation = []
        for record in records:
            operation.append(UpdateOne(
                {"_id": record["_id"]},
                {"$set": record},
                upsert=True
            )
        )
            
        if operation:
            try:
                result = self.collection.bulk_write(operation)
                logger.info(f"Database sync: {result.upserted_count} new records")
                logger.info(f"Number of existing records updated is: {result.modified_count}")
            except Exception as e:
                logger.error(f"Database write failed: {e}")

if __name__ == "__main__":
    collector = WeatherCollector()
    collector.collect_all_weather()
