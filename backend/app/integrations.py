
import httpx
from math import radians, sin, cos, sqrt, atan2
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import asyncio
from playwright.sync_api import sync_playwright

from app.core.config import settings


async def distance(a, b, c, d):
    if settings.ors_api_key:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                r = await client.post(
                    "https://api.openrouteservice.org/v2/directions/driving-car",
                    headers={"Authorization": settings.ors_api_key},
                    json={"coordinates": [[b, a], [d, c]]}
                )
                r.raise_for_status()
                s = r.json()["routes"][0]["summary"]

                return {
                    "distance_km": s["distance"] / 1000,
                    "duration_minutes": s["duration"] / 60,
                    "source": "OpenRouteService",
                    "is_estimate": False
                }
        except Exception:
            pass

    try:
        url = (
            f"https://router.project-osrm.org/route/v1/driving/"
            f"{b},{a};{d},{c}?overview=false"
        )

        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(url)
            r.raise_for_status()
            s = r.json()["routes"][0]

            return {
                "distance_km": s["distance"] / 1000,
                "duration_minutes": s["duration"] / 60,
                "source": "OSRM public demo",
                "is_estimate": False
            }

    except Exception:
        rad = lambda x: radians(x)

        x = (
            sin(rad(c - a) / 2) ** 2
            + cos(rad(a)) * cos(rad(c)) * sin(rad(d - b) / 2) ** 2
        )

        km = 6371 * 2 * atan2(sqrt(x), sqrt(1 - x)) * 1.3

        return {
            "distance_km": km,
            "duration_minutes": None,
            "source": "Approximate distance",
            "is_estimate": True
        }



    

def _fetch_live_fuel_price():
    url = "https://ceypetco.gov.lk/marketing-sales"

    print("FUEL TEST 1: Starting Sync Playwright")

    with sync_playwright() as p:
        print("FUEL TEST 2: Launching Chromium")

        browser = p.chromium.launch(
            headless=True,
            timeout=20000
        )

        try:
            print("FUEL TEST 3: Browser launched")

            page = browser.new_page()

            print("FUEL TEST 4: Opening CPC")

            page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            print("FUEL TEST 5: CPC page opened")

            diesel = page.locator(
                ".fuel-price-card"
            ).filter(has_text="Lanka Auto Diesel")

            diesel.wait_for(timeout=15000)

            price_text = diesel.locator(
                ".price-value b"
            ).inner_text()

            effective_date = diesel.locator(
                ".price-effective"
            ).inner_text()

            price = float(
                price_text.replace(",", "").strip()
            )

            if price <= 0:
                raise ValueError("Invalid CPC diesel price")

            print("FUEL TEST 6: Price retrieved:", price)

            return {
                "fuel_type": "diesel",
                "fuel_name": "Lanka Auto Diesel",
                "price_lkr_per_litre": price,
                "source": "Ceylon Petroleum Corporation",
                "source_url": url,
                "effective_date": effective_date.strip(),
                "is_live_api": False,
                "is_live_source": True
            }

        finally:
            browser.close()


async def get_live_fuel_price():
    try:
        return await asyncio.to_thread(
            _fetch_live_fuel_price
        )

    except Exception as e:
        print("FUEL ERROR TYPE:", type(e).__name__)
        print("FUEL ERROR DETAILS:", repr(e))
        raise



def fuel():
    return {
        "fuel_type": "diesel",
        "price_lkr_per_litre": settings.fuel_price_lkr_per_litre,
        "source": settings.fuel_price_source,
        "is_live_api": False,
        "note": "Configured fallback, not a live feed. Verify current official fuel price."
    }




async def search_location(query):
    if not query or len(query.strip()) < 2:
        raise ValueError(
            "Enter at least two characters for location search."
        )

    params = {
        "name": query.strip(),
        "count": 10,
        "language": "en",
        "format": "json"
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params=params
        )

        response.raise_for_status()
        data = response.json()

    results = data.get("results") or []

    # Keep only Sri Lankan results.
    return [
        {
            "name": item.get("name"),
            "district": item.get("admin2"),
            "region": item.get("admin1"),
            "country": item.get("country"),
            "latitude": item["latitude"],
            "longitude": item["longitude"]
        }
        for item in results
        if item.get("country_code") == "LK"
    ]




async def get_weather(latitude, longitude, prediction_date):
    if isinstance(prediction_date, str):
        requested_date = date.fromisoformat(prediction_date)
    else:
        requested_date = prediction_date

    today = datetime.now(
        ZoneInfo("Asia/Colombo")
    ).date()

    difference = (requested_date - today).days

    # Forecast API supports recent past dates and
    # forecasts within its available forecast period.
    if -2 <= difference <= 16:
        api_url = "https://api.open-meteo.com/v1/forecast"

    elif difference < -2:
        # Historical weather data
        api_url = "https://archive-api.open-meteo.com/v1/archive"

    else:
        raise ValueError(
            "Weather forecast is not available for this date. "
            "Choose a date within the available forecast period."
        )

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": requested_date.isoformat(),
        "end_date": requested_date.isoformat(),
        "daily": (
            "temperature_2m_mean,"
            "precipitation_sum,"
            "relative_humidity_2m_mean"
        ),
        "timezone": "Asia/Colombo"
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(api_url, params=params)
        response.raise_for_status()
        data = response.json()

    daily = data.get("daily", {})

    if not daily.get("time"):
        raise ValueError("Weather information is unavailable for this date.")

    temperature = daily["temperature_2m_mean"][0]
    rainfall = daily["precipitation_sum"][0]
    humidity = daily["relative_humidity_2m_mean"][0]

    if any(v is None for v in [temperature, rainfall, humidity]):
        raise ValueError(
            "The weather service returned incomplete weather information."
        )

    return {
        "date": requested_date.isoformat(),
        "temperature": temperature,
        "rainfall": rainfall,
        "humidity": humidity,
        "latitude": latitude,
        "longitude": longitude,
        "source": "Open-Meteo",
        "weather_type": (
            "Forecast" if difference >= -2 else "Historical"
        )
    }



async def get_district_weather(region, prediction_date):
    locations = await search_location(
        f"{region}, Sri Lanka"
    )

    if not locations:
        raise ValueError(
            f"Could not find a weather location for {region}."
        )

    location = locations[0]

    weather = await get_weather(
        location["latitude"],
        location["longitude"],
        prediction_date
    )

    weather["region"] = region
    weather["weather_location"] = location["name"]

    return weather
