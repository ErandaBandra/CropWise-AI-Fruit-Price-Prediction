
import asyncio
from playwright.async_api import async_playwright

async def test_cpc():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
        )

        print("Opening CPC website...")

        await page.goto(
            "https://ceypetco.gov.lk/marketing-sales",
            wait_until="networkidle",
            timeout=60000
        )

        await page.wait_for_timeout(5000)

        cards = await page.locator(".fuel-price-card").count()

        print("Fuel cards found:", cards)

        diesel = page.locator(".fuel-price-card").filter(
            has_text="Lanka Auto Diesel"
        )

        if await diesel.count() > 0:
            price = await diesel.locator(
                ".price-value b"
            ).inner_text()

            effective = await diesel.locator(
                ".price-effective"
            ).inner_text()

            print("Diesel price:", price)
            print("Effective date:", effective)
        else:
            print("Diesel price card not found.")

            html = await page.content()

            with open("cpc_playwright_debug.html", "w", encoding="utf-8") as f:
                f.write(html)

            print("Debug HTML saved.")

        await browser.close()

asyncio.run(test_cpc())
