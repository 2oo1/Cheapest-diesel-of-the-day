"""This is a diesel price statistics program for Wesel."""

import requests

API_KEY = "47b2ff8c-868b-798e-e136-39e25ecc0604"

LAT = 51.656
LNG = 6.615

stations = [
    "ORLEN", "ARAL", "Shell", "SB",
    "STAR", "TotalEnergies", "AVIA XPress", "JET"
]

URL = "https://creativecommons.tankerkoenig.de/json/list.php"
params = {
    "lat": LAT,
    "lng": LNG,
    "rad": 10,
    "sort": "dist",
    "type": "diesel",
    "apikey": API_KEY
}

response = requests.get(URL, params=params, timeout=10)
data = response.json()

diesel_prices = {}

for station in data.get("stations", []):
    name = station["brand"] if station["brand"] else station["name"]
    price = station["price"]
    diesel_prices[name] = price

print("Diesel prices in Wesel:")
for name in stations:
    price = diesel_prices.get(name, "N/A")
    print(f"{name}: {price} EUR")


def get_lowest_price(prices):
    """get lowest price"""
    lowest = None
    station_1 = None
    for name_1, price_1 in prices.items():
        if isinstance(price_1, (int, float)) and (lowest is None or price_1 < lowest):
            lowest = price_1
            station_1 = name_1
    return lowest, station_1


lowest_price, lowest_station = get_lowest_price(diesel_prices)

if lowest_price is not None:
    try:
        with open("lowest_price.txt", "r", encoding='UTF-8') as f:
            prev_lowest = float(f.read().strip())
    except (FileNotFoundError, ValueError):
        PREV_LOWEST = None

    if prev_lowest is None or lowest_price < prev_lowest:
        NTFY_URL = "https://ntfy.sh/DieselPricesWesel"
        MESSAGE = f"New lowest diesel price: {lowest_price} EUR at {lowest_station}"
        requests.post(NTFY_URL, data=MESSAGE.encode("utf-8"), timeout=10)
        print(f"Notification sent: {MESSAGE}")

        with open("lowest_price.txt", "w", encoding='UTF-8') as f:
            f.write(str(lowest_price))
    else:
        print("No new lowest price today.")
else:
    print("No valid prices found.")
