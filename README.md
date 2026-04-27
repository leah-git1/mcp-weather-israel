# 🌦️ MCP Weather Israel — Playwright + OpenAI

An MCP (Model Context Protocol) server that gives an LLM the ability to control a real browser using Playwright and fetch live weather forecasts from the Israeli weather site [weather2day.co.il](https://www.weather2day.co.il/forecast).

Instead of using a weather API, the agent opens a browser, searches for a city, and reads the forecast directly from the page — just like a human would.

---

## 🗂️ Project Structure

```
├── host.py             # Terminal chat that connects the LLM to all MCP servers
├── client.py           # Generic MCP client (handles stdio communication)
├── weather_USA.py      # MCP server for US weather via the NWS API
├── weather_israel.py   # MCP server for Israeli weather via Playwright browser automation
├── pyproject.toml      # Dependencies
└── .env                # API keys (not committed)
```

---

## ⚙️ Setup & Installation

### 1. Clone the repo

```bash
git clone <your-repo-url>
cd <repo-folder>
```

### 2. Create your `.env` file

```
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Install Playwright browser

```bash
uv run playwright install chromium
```

### 5. Run the project

```bash
uv run host.py
```

---

## 🤖 How It Works

The project uses two MCP servers connected to a single chat host:

### `weather_USA.py`
Fetches weather data for US locations using the [National Weather Service API](https://www.weather.gov/documentation/services-web-api).

### `weather_israel.py`
Uses Playwright to automate a real Chromium browser. It exposes 4 tools that the LLM calls in sequence:

| Tool | What it does |
|------|-------------|
| `open_weather_forecast_israel` | Opens the browser and navigates to the forecast site |
| `enter_weather_forecast_city_israel` | Types the city name in Hebrew into the search field |
| `select_weather_forecast_city_israel` | Clicks the first suggestion from the dropdown |
| `get_weather_forecast_content_israel` | Extracts and cleans the forecast text from the page and returns it to the LLM |

The last tool is the **RAG** step — it feeds the page content directly into the LLM's context so it can answer the user's question with real, live data.

---

## 💬 Example Questions

```
What is the weather in Bnei Brak?
מה מזג האוויר בירושלים?
Is it going to rain in Haifa this week?
What's the temperature in באר שבע right now?
What are the weather alerts in New York state?
What is the forecast for latitude 40.71, longitude -74.00?
```

> **Note:** For Israeli cities, the agent automatically translates the city name to Hebrew before searching.

---

## 🛠️ Tech Stack

- [MCP SDK](https://github.com/anthropics/anthropic-sdk-python) — Model Context Protocol, exposes tools to the LLM
- [Playwright](https://playwright.dev/python/) — Browser automation (Chromium)
- [OpenAI API](https://platform.openai.com/) — `gpt-4o-mini` as the LLM
- [python-dotenv](https://pypi.org/project/python-dotenv/) — Environment variable management
- [uv](https://github.com/astral-sh/uv) — Fast Python package manager
