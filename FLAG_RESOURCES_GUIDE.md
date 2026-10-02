# Flag Assets & Resource Guide

This guide details where to obtain **free, high-resolution country flag images**, their licensing, and how to store them locally in your application's `resources/` directory.

---

## 1. Top Recommended Free & High-Resolution Flag Sources

### Option A: FlagCDN & Flagpedia (Recommended for Streamlit)
- **Website:** [flagpedia.net/download](https://flagpedia.net/download) / [flagcdn.com](https://flagcdn.com)
- **Format:** High-resolution PNGs (640px, 1280px, 2560px width) and Vector SVG
- **Coverage:** All 195+ UN recognized countries + dependencies and territories (~250 total)
- **License:** Public Domain / Free for commercial and non-commercial use
- **Direct High-Res PNG URL Pattern:**
  - 640px Width: `https://flagcdn.com/w640/{iso2_code}.png` (e.g. `https://flagcdn.com/w640/us.png`, `https://flagcdn.com/w640/jp.png`)
  - 1280px Width: `https://flagcdn.com/w1280/{iso2_code}.png`
  - Vector SVG: `https://flagcdn.com/{iso2_code}.svg`
- **Why it's best for Vexillo:** 640px and 1280px PNGs are perfectly sized for slicing into crisp $3 \times 3$, $4 \times 4$, and $5 \times 5$ puzzle tiles without performance bottlenecks or vector rasterization overhead in Python PIL.

---

### Option B: Lipis Flag-Icons Repository
- **GitHub Repository:** [github.com/lipis/flag-icons](https://github.com/lipis/flag-icons)
- **Format:** Pure SVG (4x3 ratio and 1x1 square ratio)
- **License:** MIT License
- **Direct GitHub Raw Download:**
  - `https://raw.githubusercontent.com/lipis/flag-icons/main/flags/4x3/{iso2_code}.svg`
- **How to download in bulk:**
  ```bash
  # Clone only the flags directory (sparse checkout) or download the release zip:
  git clone --depth 1 https://github.com/lipis/flag-icons.git temp_flags
  cp -r temp_flags/flags/4x3 resources/flags/
  rm -rf temp_flags
  ```

---

### Option C: Hampusborgos Country-Flags
- **GitHub Repository:** [github.com/hampusborgos/country-flags](https://github.com/hampusborgos/country-flags)
- **Format:** PNG at 1000px width and SVG
- **License:** Public Domain
- **Direct Raw Link:**
  - `https://raw.githubusercontent.com/hampusborgos/country-flags/main/png1000px/{iso2_code}.png`

---

## 2. Recommended Directory Storage Layout

In your Streamlit application, store the downloaded assets under `resources/flags/`:

```
flag-puzzle-game/
├── resources/
│   ├── countries.json              # Country metadata (name, code, continent, capital)
│   └── flags/
│       ├── us.png                  # United States (640px or 1280px)
│       ├── jp.png                  # Japan
│       ├── br.png                  # Brazil
│       ├── fr.png                  # France
│       ├── za.png                  # South Africa
│       └── ... (250+ country flags)
```

---

## 3. Automated Downloader Utility

An automated Python script has been prepared at [`scripts/download_flags.py`](file:///Users/khairahn/Documents/flag-puzzle-game/scripts/download_flags.py).

It performs the following:
1. Loads country definitions (ISO 3166-1 alpha-2 codes, official country names, continents, and capitals).
2. Connects to the high-resolution FlagCDN endpoint (`w640` resolution).
3. Downloads the flags with concurrent threads for fast execution.
4. Saves them locally into `resources/flags/<country_code>.png`.
5. Exports a rich `resources/countries.json` dataset for the game's trivia, filters, and difficulty tiers.

### Status: Fully Downloaded & Ready
- **World Flags Library:** 250 countries and sovereign territories downloaded locally to `resources/flags/` at high-resolution 640px.
- **Malaysian States Edition:** 17 flags (13 states, 3 federal territories, and Malaysia national flag) downloaded locally to `resources/flags_malaysia/`.
- **US States Edition:** 51 flags (50 states + United States national flag) downloaded locally to `resources/flags_usa/`.
- **Total Local Catalog:** **318 flags** with state capitals, nicknames, continents, pronunciation data, and toddler visual stories.
- **Offline Capable:** 100% locally cached, zero external network requests required during gameplay.

### Re-running the Downloaders (Optional / Updates):
```bash
# To update or refresh the complete 250 world countries:
python3 scripts/download_flags.py --all

# To update or refresh the Malaysian states edition:
python3 scripts/download_malaysia_flags.py

# To update or refresh the US states edition:
python3 scripts/download_usa_flags.py
```
