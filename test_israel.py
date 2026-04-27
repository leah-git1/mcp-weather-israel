# -*- coding: utf-8 -*-
import asyncio
from playwright.async_api import async_playwright

async def test():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto('https://www.weather2day.co.il/forecast')
        await page.wait_for_load_state('domcontentloaded')
        await page.wait_for_timeout(2000)

        await page.locator('#city_search_forecast').click()
        await page.locator('#city_search_forecast').press_sequentially('תל אביב', delay=150)
        await page.wait_for_timeout(2000)

        first = page.locator('#city_search_forecastautocomplete-list div').first
        await first.wait_for(timeout=5000)
        await first.click()
        await page.wait_for_load_state('networkidle')
        await page.wait_for_timeout(1000)

        text = await page.evaluate('''
            () => {
                const clone = document.body.cloneNode(true);
                for (const tag of ['script', 'style', 'nav', 'footer', 'form', 'header']) {
                    clone.querySelectorAll(tag).forEach(el => el.remove());
                }
                return clone.innerText;
            }
        ''')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned = '\n'.join(lines)
        import sys
        sys.stdout.buffer.write(cleaned[:3000].encode('utf-8'))
        sys.stdout.buffer.write(b'\n')
        await browser.close()

asyncio.run(test())
