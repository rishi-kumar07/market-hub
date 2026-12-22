# Market Hub

One free feed of market news for the people, coins and stocks traders follow.

**Live site:** https://rishi-kumar07.github.io/market-hub/

## Features
- 100 well-known people: streamers, crypto founders, global business leaders, investors and Indian market voices
- Top 10 cryptocurrencies and 30 large Indian stocks, plus Nifty 50, Sensex, Bank Nifty, Nvidia and Tesla
- Search with highlighted matches, filters by person or asset, and a "most in the news" panel
- Shareable links such as `/#Bitcoin`
- Quick links to X, YouTube, Reddit and TradingView for any selection
- Light and dark mode, mobile friendly

## How it works
1. A scheduled GitHub Action runs `fetch.py` every 30 minutes.
2. The script reads Google News RSS for every name in `config.json` and tags each headline.
3. The result is saved as `data.json` and published with the page on GitHub Pages.

Python standard library only, plain HTML, CSS and JavaScript, no paid services or API keys.

## Run it locally
    python fetch.py
    python -m http.server
Then open http://localhost:8000

## Customise
Edit `config.json`: each entry is `"Name shown": "search words"`.

## Limits
- Shows news headlines, not the people's own social media posts, because X's API is paid.
- Headlines link to the original publishers. For information only, not financial advice.
- Google News RSS is for personal, non-commercial use.
