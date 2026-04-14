
from dotenv import load_dotenv
import os

load_dotenv(verbose=True)

print("ALLA ENV VARIABLER:")
print(os.environ)



import os
import requests
from dotenv import load_dotenv


# Ladda variabler från .env
load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
print("API_KEY:", API_KEY)

if not API_KEY:
    raise ValueError("API_FOOTBALL_KEY hittades inte i .env")

url = "https://v3.football.api-sports.io/fixtures"

headers = {
    "x-apisports-key": API_KEY
}

params = {
    "league": 39,   # Premier League
    "season": 2023
}

response = requests.get(url, headers=headers, params=params)

print("HTTP-status:", response.status_code)

data = response.json()
print("Antal matcher hämtade:", len(data.get("response", [])))
