import asyncio
from playwright.async_api import async_playwright

async def inspect():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=500)
        page = await browser.new_page()
        await page.goto('https://www.weather2day.co.il/forecast')
        await page.wait_for_load_state('domcontentloaded')
        await page.wait_for_timeout(3000)

        inputs = await page.query_selector_all('input')
        print('NUM INPUTS:', len(inputs))
        for i, inp in enumerate(inputs):
            outer = await inp.evaluate('el => el.outerHTML')
            print(f'input[{i}]:', outer)

        search = page.locator('#city_search_forecast')
        await search.click()
        await search.press_sequentially('תל אביב', delay=150)
        await page.wait_for_timeout(2000)
        
        dropdown = await page.query_selector('#city_search_forecastautocomplete-list')
        inner = await dropdown.inner_html()
        print('Dropdown HTML:', inner[:600])
        
        # click first suggestion and wait
        first = page.locator('#city_search_forecastautocomplete-list div').first
        await first.click()
        await page.wait_for_load_state('networkidle')
        await page.wait_for_timeout(2000)
        
        # find forecast content
        result = await page.evaluate('''
            () => {
                const days = document.querySelector('.days');
                const forecast = document.querySelector('.forecast');
                const main = document.querySelector('main') || document.querySelector('.content') || document.querySelector('#content');
                return {
                    url: window.location.href,
                    daysHTML: days ? days.outerHTML.substring(0, 1000) : 'not found',
                    forecastHTML: forecast ? forecast.outerHTML.substring(0, 1000) : 'not found',
                    mainHTML: main ? main.outerHTML.substring(0, 1000) : 'not found',
                };
            }
        ''')
        print('URL:', result['url'])
        print('days:', result['daysHTML'])
        print('forecast:', result['forecastHTML'])
        print('main:', result['mainHTML'])
        
        # dump all class names on the page to find forecast container
        classes = await page.evaluate('''
            () => [...new Set(
                Array.from(document.querySelectorAll('[class]'))
                .map(el => el.className)
                .filter(c => typeof c === 'string')
            )].slice(0, 60)
        ''')
        print('Classes on page:')
        for c in classes:
            print(' ', c)

        await browser.close()

asyncio.run(inspect())
