from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright

mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"

_playwright = None
_browser = None
_page = None


@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """Opens the browser and navigates to the Israeli weather forecast site. Call this first."""
    global _playwright, _browser, _page
    _playwright = await async_playwright().start()
    _browser = await _playwright.chromium.launch(headless=False)
    _page = await _browser.new_page()
    await _page.goto(FORECAST_URL)
    await _page.wait_for_load_state("domcontentloaded")
    await _page.wait_for_timeout(2000)
    return "Browser opened. Call enter_weather_forecast_city_israel with the city name in Hebrew."


@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    """Types a city name in Hebrew into the search field and waits for suggestions to appear.

    Args:
        city: The city name in Hebrew (e.g. תל אביב, ירושלים, חיפה)
    """
    await _page.locator('#city_search_forecast').click()
    await _page.locator('#city_search_forecast').press_sequentially(city, delay=150)
    await _page.wait_for_timeout(2000)
    dropdown = _page.locator('#city_search_forecastautocomplete-list div')
    await dropdown.first.wait_for(timeout=5000)
    return f"City '{city}' entered. Call select_weather_forecast_city_israel to select the first result."


@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    """Clicks the first city suggestion from the dropdown to show its forecast."""
    first = _page.locator('#city_search_forecastautocomplete-list div').first
    await first.click()
    await _page.wait_for_load_state("networkidle")
    return "City selected. The forecast is now displayed in the browser. Call get_weather_forecast_content_israel to read the forecast."


@mcp.tool()
async def get_weather_forecast_content_israel() -> str:
    """Extracts and returns the weather forecast text from the current page so the LLM can answer the user."""
    await _page.wait_for_timeout(1000)
    # Extract all visible text from the page body, strip tags
    text = await _page.evaluate('''
        () => {
            const clone = document.body.cloneNode(true);
            // remove scripts, styles, nav, footer, forms
            for (const tag of ['script', 'style', 'nav', 'footer', 'form', 'header']) {
                clone.querySelectorAll(tag).forEach(el => el.remove());
            }
            return clone.innerText;
        }
    ''')
    # Clean up excessive whitespace
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    cleaned = "\n".join(lines)
    return cleaned[:3000]


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()