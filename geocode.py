import os
import requests
import json

from dotenv import load_dotenv

load_dotenv()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

url = f"http://api.openweathermap.org/geo/1.0/direct?q=Johannesburg&limit=5&appid={OPENWEATHER_API_KEY}"


res = requests.get(url)
res_dic = res.json()

file_path = "weather.json1"

with open(file_path, "w") as f:
    json.dump(res_dic, f, indent=4)