"""Fetch Eurovision odds for Bulgaria and Germany from eurovisionworld.com"""
import asyncio
import sys
from playwright.async_api import async_playwright

TARGET_COUNTRIES = {"Bulgaria", "Germany", "BG"}

async def fetch_odds():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        await page.goto("https://eurovisionworld.com/odds/eurovision", wait_until="networkidle", timeout=30000)

        # Try to extract odds rows - the table typically has country + odds
        rows = await page.query_selector_all(".odds_td, .odds-row, tr, .country-row")

        # Broader: get all text that might contain country + odds
        content = await page.content()

        # Try structured extraction via JS
        result = await page.evaluate("""() => {
            const rows = [];
            // Try table rows
            document.querySelectorAll('tr, .odds_row, [class*="odds"]').forEach(el => {
                rows.push(el.innerText.trim());
            });
            return rows.filter(r => r.length > 0 && r.length < 300);
        }""")

        await browser.close()
        return result

def main():
    rows = asyncio.run(fetch_odds())

    found = {}
    for row in rows:
        low = row.lower()
        if "bulgaria" in low or "bg" in low.split():
            if "Bulgaria" not in found:
                found["Bulgaria"] = row.strip()
        if "germany" in low:
            if "Germany" not in found:
                found["Germany"] = row.strip()

    from datetime import datetime
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n=== Eurovision Odds [{ts}] ===")
    for country in ["Bulgaria", "Germany"]:
        val = found.get(country, "not found")
        print(f"  {country}: {val}")
    print()

if __name__ == "__main__":
    main()
