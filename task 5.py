import os
import requests
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_KEY")
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
def fetch_data(url, city):
    """Fetches JSON data from OpenWeather API with error handling."""
    if not API_KEY:
        print("Error: OPENWEATHER_KEY not found in .env file.")
        return None
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException:
        print("Network error. Please check your internet connection.")
        return None
    if response.status_code == 404:
        print(f"City '{city}' not found. Please check the spelling.")
        return None
    elif response.status_code == 401:
        print("Invalid API key. (Note: New keys can take up to 2 hours to activate).")
        return None
    elif response.status_code != 200:
        print(f"API error occurred (Status code: {response.status_code}).")
        return None
    return response.json()
def display_current_weather(data):
    """Extracts and displays current weather using safe .get() lookups."""
    city_name = data.get("name", "Unknown")
    main = data.get("main", {})
    wind = data.get("wind", {})
    weather_list = data.get("weather", [{}])
    temp = main.get("temp", "N/A")
    humidity = main.get("humidity", "N/A")
    wind_speed = wind.get("speed", "N/A")
    description = weather_list[0].get("description", "N/A").capitalize()
    print(f"\n--- Current Weather in {city_name} ---")
    print(f"Temperature : {temp}°C")
    print(f"Humidity    : {humidity}%")
    print(f"Wind Speed  : {wind_speed} m/s")
    print(f"Condition   : {description}")
def display_forecast(data):
    """Extracts one entry per day from the 5-day forecast and prints a table."""
    print("\n--- 5-Day Forecast ---")
    print(f"{'Date':<12} | {'Temp (°C)':<10} | {'Condition'}")
    print("-" * 42)
    seen_dates = set()
    for entry in data.get("list", []):
        dt_txt = entry.get("dt_txt", "")
        date_str = dt_txt.split(" ")[0]
        if date_str and date_str not in seen_dates and ("12:00:00" in dt_txt or len(seen_dates) == 0):
            seen_dates.add(date_str)
            temp = entry.get("main", {}).get("temp", "N/A")
            desc = entry.get("weather", [{}])[0].get("description", "N/A").capitalize()
            print(f"{date_str:<12} | {str(temp) + '°C':<10} | {desc}")
def main():
    print("=== Live Weather App ===")
    while True:
        city = input("\nEnter city name (or press Enter to quit): ").strip()
        if not city:
            print("Goodbye!")
            break

        current_data = fetch_data(CURRENT_URL, city)
        if current_data:
            display_current_weather(current_data)

            forecast_data = fetch_data(FORECAST_URL, city)
            if forecast_data:
                display_forecast(forecast_data)
if __name__ == "__main__":
    main()
