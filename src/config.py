"""
src/config.py
Configuration constants, paths, and settings for Vexillo Flag Puzzle Game.
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
FLAGS_DIR = os.path.join(RESOURCES_DIR, "flags")
FLAGS_MALAYSIA_DIR = os.path.join(RESOURCES_DIR, "flags_malaysia")
FLAGS_USA_DIR = os.path.join(RESOURCES_DIR, "flags_usa")
COUNTRIES_JSON = os.path.join(RESOURCES_DIR, "countries.json")
MALAYSIA_JSON = os.path.join(RESOURCES_DIR, "malaysia_states.json")
USA_JSON = os.path.join(RESOURCES_DIR, "usa_states.json")
STYLES_DIR = os.path.join(BASE_DIR, "styles")
THEME_CSS_PATH = os.path.join(STYLES_DIR, "theme.css")

# Game Editions
EDITION_WORLD = "🌍 World Flags"
EDITION_MALAYSIA = "🇲🇾 Malaysian States Edition"
EDITION_USA = "🇺🇸 US States Edition"

# Age Group Profiles
PROFILE_KIDS = "🧒 Toddlers & Kids (Ages 3–9)"
PROFILE_ADULT = "🧑 Adults & Enthusiasts (Ages 10+)"

# Piece Count Configurations (Minimum pieces: 4)
PIECE_OPTIONS_KIDS = {
    4: {"label": "4 Pieces (2 × 2 Grid)", "rows": 2, "cols": 2, "desc": "Four corner pieces"},
    6: {"label": "6 Pieces (2 × 3 Grid)", "rows": 2, "cols": 3, "desc": "Six fun puzzle pieces"},
    9: {"label": "9 Pieces (3 × 3 Grid)", "rows": 3, "cols": 3, "desc": "Nine puzzle pieces"}
}

PIECE_OPTIONS_ADULT = {
    4: {"label": "4 Pieces (2 × 2)", "rows": 2, "cols": 2, "desc": "Quick warm-up"},
    6: {"label": "6 Pieces (2 × 3)", "rows": 2, "cols": 3, "desc": "Light challenge"},
    9: {"label": "9 Pieces (3 × 3)", "rows": 3, "cols": 3, "desc": "Classic 9-tile grid"},
    16: {"label": "16 Pieces (4 × 4)", "rows": 4, "cols": 4, "desc": "Explorer difficulty"},
    25: {"label": "25 Pieces (5 × 5)", "rows": 5, "cols": 5, "desc": "Vexillology Master"}
}

CONTINENTS = ["All Continents", "Africa", "Americas", "Asia", "Europe", "Oceania"]
