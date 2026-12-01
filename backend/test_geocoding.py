
import asyncio
import httpx

async def test():
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": "Ratnapura",
        "count": 10,
        "language": "en",
        "format": "json"
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)

        print("HTTP STATUS:", response.status_code)
        print("\nRAW API RESPONSE:")

        data = response.json()
        print(data)

        print("\nINDIVIDUAL RESULTS:")

        for item in data.get("results", []):
            print("-------------------------")
            print("Name:", item.get("name"))
            print("Country:", item.get("country"))
            print("Country code:", item.get("country_code"))
            print("Latitude:", item.get("latitude"))
            print("Longitude:", item.get("longitude"))

asyncio.run(test())
