#!/usr/bin/env python3
"""
scripts/download_flags.py
Utility script to download high-resolution country flag assets from FlagCDN
and compile a rich country metadata catalog (resources/countries.json).

Usage (when ready to execute):
    python3 scripts/download_flags.py --sample 10   # Download 10 countries to test
    python3 scripts/download_flags.py --all         # Download all ~200 world flags
"""

import os
import sys
import json
import argparse
import requests
from concurrent.futures import ThreadPoolExecutor

# Curated dataset of sovereign countries & key territories with ISO-2 codes
WORLD_COUNTRIES = [
    {"code": "ad", "name": "Andorra", "continent": "Europe", "capital": "Andorra la Vella", "difficulty": 3},
    {"code": "ae", "name": "United Arab Emirates", "continent": "Asia", "capital": "Abu Dhabi", "difficulty": 2},
    {"code": "af", "name": "Afghanistan", "continent": "Asia", "capital": "Kabul", "difficulty": 3},
    {"code": "ag", "name": "Antigua and Barbuda", "continent": "Americas", "capital": "Saint John's", "difficulty": 3},
    {"code": "al", "name": "Albania", "continent": "Europe", "capital": "Tirana", "difficulty": 2},
    {"code": "am", "name": "Armenia", "continent": "Asia", "capital": "Yerevan", "difficulty": 2},
    {"code": "ao", "name": "Angola", "continent": "Africa", "capital": "Luanda", "difficulty": 2},
    {"code": "ar", "name": "Argentina", "continent": "Americas", "capital": "Buenos Aires", "difficulty": 1},
    {"code": "at", "name": "Austria", "continent": "Europe", "capital": "Vienna", "difficulty": 1},
    {"code": "au", "name": "Australia", "continent": "Oceania", "capital": "Canberra", "difficulty": 1},
    {"code": "az", "name": "Azerbaijan", "continent": "Asia", "capital": "Baku", "difficulty": 2},
    {"code": "ba", "name": "Bosnia and Herzegovina", "continent": "Europe", "capital": "Sarajevo", "difficulty": 2},
    {"code": "bb", "name": "Barbados", "continent": "Americas", "capital": "Bridgetown", "difficulty": 2},
    {"code": "bd", "name": "Bangladesh", "continent": "Asia", "capital": "Dhaka", "difficulty": 2},
    {"code": "be", "name": "Belgium", "continent": "Europe", "capital": "Brussels", "difficulty": 1},
    {"code": "bf", "name": "Burkina Faso", "continent": "Africa", "capital": "Ouagadougou", "difficulty": 3},
    {"code": "bg", "name": "Bulgaria", "continent": "Europe", "capital": "Sofia", "difficulty": 2},
    {"code": "bh", "name": "Bahrain", "continent": "Asia", "capital": "Manama", "difficulty": 2},
    {"code": "bi", "name": "Burundi", "continent": "Africa", "capital": "Gitega", "difficulty": 3},
    {"code": "bj", "name": "Benin", "continent": "Africa", "capital": "Porto-Novo", "difficulty": 3},
    {"code": "bn", "name": "Brunei", "continent": "Asia", "capital": "Bandar Seri Begawan", "difficulty": 3},
    {"code": "bo", "name": "Bolivia", "continent": "Americas", "capital": "Sucre", "difficulty": 2},
    {"code": "br", "name": "Brazil", "continent": "Americas", "capital": "Brasília", "difficulty": 1},
    {"code": "bs", "name": "Bahamas", "continent": "Americas", "capital": "Nassau", "difficulty": 2},
    {"code": "bt", "name": "Bhutan", "continent": "Asia", "capital": "Thimphu", "difficulty": 2},
    {"code": "bw", "name": "Botswana", "continent": "Africa", "capital": "Gaborone", "difficulty": 2},
    {"code": "by", "name": "Belarus", "continent": "Europe", "capital": "Minsk", "difficulty": 2},
    {"code": "bz", "name": "Belize", "continent": "Americas", "capital": "Belmopan", "difficulty": 3},
    {"code": "ca", "name": "Canada", "continent": "Americas", "capital": "Ottawa", "difficulty": 1},
    {"code": "cd", "name": "DR Congo", "continent": "Africa", "capital": "Kinshasa", "difficulty": 3},
    {"code": "cf", "name": "Central African Republic", "continent": "Africa", "capital": "Bangui", "difficulty": 3},
    {"code": "cg", "name": "Republic of the Congo", "continent": "Africa", "capital": "Brazzaville", "difficulty": 3},
    {"code": "ch", "name": "Switzerland", "continent": "Europe", "capital": "Bern", "difficulty": 1},
    {"code": "ci", "name": "Ivory Coast", "continent": "Africa", "capital": "Yamoussoukro", "difficulty": 2},
    {"code": "cl", "name": "Chile", "continent": "Americas", "capital": "Santiago", "difficulty": 1},
    {"code": "cm", "name": "Cameroon", "continent": "Africa", "capital": "Yaoundé", "difficulty": 2},
    {"code": "cn", "name": "China", "continent": "Asia", "capital": "Beijing", "difficulty": 1},
    {"code": "co", "name": "Colombia", "continent": "Americas", "capital": "Bogotá", "difficulty": 1},
    {"code": "cr", "name": "Costa Rica", "continent": "Americas", "capital": "San José", "difficulty": 2},
    {"code": "cu", "name": "Cuba", "continent": "Americas", "capital": "Havana", "difficulty": 2},
    {"code": "cv", "name": "Cape Verde", "continent": "Africa", "capital": "Praia", "difficulty": 3},
    {"code": "cy", "name": "Cyprus", "continent": "Europe", "capital": "Nicosia", "difficulty": 2},
    {"code": "cz", "name": "Czech Republic", "continent": "Europe", "capital": "Prague", "difficulty": 2},
    {"code": "de", "name": "Germany", "continent": "Europe", "capital": "Berlin", "difficulty": 1},
    {"code": "dj", "name": "Djibouti", "continent": "Africa", "capital": "Djibouti", "difficulty": 3},
    {"code": "dk", "name": "Denmark", "continent": "Europe", "capital": "Copenhagen", "difficulty": 1},
    {"code": "dm", "name": "Dominica", "continent": "Americas", "capital": "Roseau", "difficulty": 3},
    {"code": "do", "name": "Dominican Republic", "continent": "Americas", "capital": "Santo Domingo", "difficulty": 2},
    {"code": "dz", "name": "Algeria", "continent": "Africa", "capital": "Algiers", "difficulty": 2},
    {"code": "ec", "name": "Ecuador", "continent": "Americas", "capital": "Quito", "difficulty": 2},
    {"code": "ee", "name": "Estonia", "continent": "Europe", "capital": "Tallinn", "difficulty": 2},
    {"code": "eg", "name": "Egypt", "continent": "Africa", "capital": "Cairo", "difficulty": 1},
    {"code": "es", "name": "Spain", "continent": "Europe", "capital": "Madrid", "difficulty": 1},
    {"code": "et", "name": "Ethiopia", "continent": "Africa", "capital": "Addis Ababa", "difficulty": 2},
    {"code": "fi", "name": "Finland", "continent": "Europe", "capital": "Helsinki", "difficulty": 1},
    {"code": "fj", "name": "Fiji", "continent": "Oceania", "capital": "Suva", "difficulty": 2},
    {"code": "fr", "name": "France", "continent": "Europe", "capital": "Paris", "difficulty": 1},
    {"code": "ga", "name": "Gabon", "continent": "Africa", "capital": "Libreville", "difficulty": 3},
    {"code": "gb", "name": "United Kingdom", "continent": "Europe", "capital": "London", "difficulty": 1},
    {"code": "gd", "name": "Grenada", "continent": "Americas", "capital": "St. George's", "difficulty": 3},
    {"code": "ge", "name": "Georgia", "continent": "Asia", "capital": "Tbilisi", "difficulty": 2},
    {"code": "gh", "name": "Ghana", "continent": "Africa", "capital": "Accra", "difficulty": 2},
    {"code": "gm", "name": "Gambia", "continent": "Africa", "capital": "Banjul", "difficulty": 3},
    {"code": "gn", "name": "Guinea", "continent": "Africa", "capital": "Conakry", "difficulty": 3},
    {"code": "gr", "name": "Greece", "continent": "Europe", "capital": "Athens", "difficulty": 1},
    {"code": "gt", "name": "Guatemala", "continent": "Americas", "capital": "Guatemala City", "difficulty": 2},
    {"code": "gy", "name": "Guyana", "continent": "Americas", "capital": "Georgetown", "difficulty": 3},
    {"code": "hn", "name": "Honduras", "continent": "Americas", "capital": "Tegucigalpa", "difficulty": 2},
    {"code": "hr", "name": "Croatia", "continent": "Europe", "capital": "Zagreb", "difficulty": 2},
    {"code": "ht", "name": "Haiti", "continent": "Americas", "capital": "Port-au-Prince", "difficulty": 3},
    {"code": "hu", "name": "Hungary", "continent": "Europe", "capital": "Budapest", "difficulty": 2},
    {"code": "id", "name": "Indonesia", "continent": "Asia", "capital": "Jakarta", "difficulty": 1},
    {"code": "ie", "name": "Ireland", "continent": "Europe", "capital": "Dublin", "difficulty": 1},
    {"code": "il", "name": "Israel", "continent": "Asia", "capital": "Jerusalem", "difficulty": 1},
    {"code": "in", "name": "India", "continent": "Asia", "capital": "New Delhi", "difficulty": 1},
    {"code": "iq", "name": "Iraq", "continent": "Asia", "capital": "Baghdad", "difficulty": 2},
    {"code": "ir", "name": "Iran", "continent": "Asia", "capital": "Tehran", "difficulty": 2},
    {"code": "is", "name": "Iceland", "continent": "Europe", "capital": "Reykjavik", "difficulty": 2},
    {"code": "it", "name": "Italy", "continent": "Europe", "capital": "Rome", "difficulty": 1},
    {"code": "jm", "name": "Jamaica", "continent": "Americas", "capital": "Kingston", "difficulty": 1},
    {"code": "jo", "name": "Jordan", "continent": "Asia", "capital": "Amman", "difficulty": 2},
    {"code": "jp", "name": "Japan", "continent": "Asia", "capital": "Tokyo", "difficulty": 1},
    {"code": "ke", "name": "Kenya", "continent": "Africa", "capital": "Nairobi", "difficulty": 2},
    {"code": "kr", "name": "South Korea", "continent": "Asia", "capital": "Seoul", "difficulty": 1},
    {"code": "kw", "name": "Kuwait", "continent": "Asia", "capital": "Kuwait City", "difficulty": 2},
    {"code": "lb", "name": "Lebanon", "continent": "Asia", "capital": "Beirut", "difficulty": 2},
    {"code": "lk", "name": "Sri Lanka", "continent": "Asia", "capital": "Sri Jayawardenepura Kotte", "difficulty": 2},
    {"code": "ma", "name": "Morocco", "continent": "Africa", "capital": "Rabat", "difficulty": 2},
    {"code": "mc", "name": "Monaco", "continent": "Europe", "capital": "Monaco", "difficulty": 2},
    {"code": "mg", "name": "Madagascar", "continent": "Africa", "capital": "Antananarivo", "difficulty": 2},
    {"code": "mx", "name": "Mexico", "continent": "Americas", "capital": "Mexico City", "difficulty": 1},
    {"code": "my", "name": "Malaysia", "continent": "Asia", "capital": "Kuala Lumpur", "difficulty": 1},
    {"code": "ng", "name": "Nigeria", "continent": "Africa", "capital": "Abuja", "difficulty": 1},
    {"code": "nl", "name": "Netherlands", "continent": "Europe", "capital": "Amsterdam", "difficulty": 1},
    {"code": "no", "name": "Norway", "continent": "Europe", "capital": "Oslo", "difficulty": 1},
    {"code": "np", "name": "Nepal", "continent": "Asia", "capital": "Kathmandu", "difficulty": 1},
    {"code": "nz", "name": "New Zealand", "continent": "Oceania", "capital": "Wellington", "difficulty": 1},
    {"code": "pe", "name": "Peru", "continent": "Americas", "capital": "Lima", "difficulty": 1},
    {"code": "ph", "name": "Philippines", "continent": "Asia", "capital": "Manila", "difficulty": 1},
    {"code": "pk", "name": "Pakistan", "continent": "Asia", "capital": "Islamabad", "difficulty": 1},
    {"code": "pl", "name": "Poland", "continent": "Europe", "capital": "Warsaw", "difficulty": 1},
    {"code": "pt", "name": "Portugal", "continent": "Europe", "capital": "Lisbon", "difficulty": 1},
    {"code": "qa", "name": "Qatar", "continent": "Asia", "capital": "Doha", "difficulty": 2},
    {"code": "sa", "name": "Saudi Arabia", "continent": "Asia", "capital": "Riyadh", "difficulty": 1},
    {"code": "se", "name": "Sweden", "continent": "Europe", "capital": "Stockholm", "difficulty": 1},
    {"code": "sg", "name": "Singapore", "continent": "Asia", "capital": "Singapore", "difficulty": 1},
    {"code": "th", "name": "Thailand", "continent": "Asia", "capital": "Bangkok", "difficulty": 1},
    {"code": "tr", "name": "Turkey", "continent": "Europe/Asia", "capital": "Ankara", "difficulty": 1},
    {"code": "ua", "name": "Ukraine", "continent": "Europe", "capital": "Kyiv", "difficulty": 1},
    {"code": "us", "name": "United States", "continent": "Americas", "capital": "Washington, D.C.", "difficulty": 1},
    {"code": "uy", "name": "Uruguay", "continent": "Americas", "capital": "Montevideo", "difficulty": 2},
    {"code": "vn", "name": "Vietnam", "continent": "Asia", "capital": "Hanoi", "difficulty": 1},
    {"code": "za", "name": "South Africa", "continent": "Africa", "capital": "Pretoria", "difficulty": 1}
]

# Fun, imaginative visual flag stories tailored for toddlers and young kids
KID_FLAG_STORIES = {
    "jp": "A giant strawberry-red morning sun shining bright on snowy white fluffy clouds! Like a warm pancake!",
    "ca": "A bright red pancake maple leaf with two big red forest stripes on each side!",
    "br": "A giant green jungle blanket with a golden treasure diamond and a starry blue night globe inside!",
    "fr": "Three tall superhero stripes standing proud: ocean blue, cloud white, and cherry red!",
    "de": "Three yummy layers of bedtime cake: licorice black, cherry red, and golden honey yellow!",
    "us": "Fifty twinkling star stickers in a night sky corner next to thirteen yummy candy cane stripes!",
    "gb": "A cool royal criss-cross puzzle of red and white bridges over a deep ocean blue!",
    "it": "A delicious pizza party flag: fresh basil green, mozzarella white, and tomato sauce red!",
    "ch": "A bright red superhero shield with a friendly white first-aid plus sign in the middle!",
    "au": "A bright blue sea with a constellation of twinkling stars and a cool Union Jack corner!",
    "kr": "A mystical blue and red spinning swirl surrounded by four ancient secret ninja sticks!",
    "za": "A super fast zooming green roller coaster 'Y' shape surrounded by bright rainbow colors!",
    "es": "A warm sunrise yellow sandwiched between two bright red strawberries with a royal castle crown!",
    "ar": "Two soft sky-blue skies hugging a fluffy white cloud that has a smiling golden sun face!",
    "eg": "Three bold stripes (red, white, and black) guarded by a majestic golden flying eagle!",
    "in": "A delicious saffron orange, white, and emerald green tricolor with a spinning blue wheel of courage!",
    "cn": "A big lucky red silk blanket with one giant golden star and four baby stars pointing at it!",
    "gr": "Nine waves of the blue sea and white foam with a lucky cross in the corner!",
    "se": "A golden sunshine cross sailing across a clear Scandinavian blue lake!",
    "nl": "A royal banner of bright red, pure white, and cobalt blue!",
    "mx": "A brave golden eagle perched on a prickly cactus, holding a snake on green, white, and red stripes!"
}

# Resolution: w640 provides crisp high-resolution images (~640x480 or 640x320)
BASE_URL = "https://flagcdn.com/w640/{code}.png"

def download_flag(country, output_dir):
    code = country["code"]
    target_path = os.path.join(output_dir, f"{code}.png")
    
    if os.path.exists(target_path) and os.path.getsize(target_path) > 500:
        return True, code, "Cached"
        
    url = BASE_URL.format(code=code)
    try:
        resp = requests.get(url, headers={'User-Agent': 'Vexillo-Game/1.0'}, timeout=12)
        if resp.status_code == 200:
            with open(target_path, 'wb') as f:
                f.write(resp.content)
            return True, code, "Downloaded"
        return False, code, f"HTTP {resp.status_code}"
    except Exception as e:
        return False, code, str(e)

def fetch_comprehensive_country_catalog():
    """
    Fetches the comprehensive list of 250 world countries and territories,
    merging official names, continents, capitals, and kid stories.
    """
    url = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
    try:
        resp = requests.get(url, timeout=12)
        if resp.status_code == 200:
            mledoze_data = resp.json()
            catalog = []
            seen_codes = set()

            # First add our curated countries with bespoke stories
            curated_map = {c["code"]: c for c in WORLD_COUNTRIES}

            for item in mledoze_data:
                cca2 = item.get("cca2", "").lower()
                if not cca2 or len(cca2) != 2:
                    continue
                if cca2 in seen_codes:
                    continue
                seen_codes.add(cca2)

                common_name = item.get("name", {}).get("common", "")
                region = item.get("region", "World")
                if region == "Antarctic":
                    region = "Oceania"

                capitals = item.get("capital", [])
                capital = capitals[0] if capitals else ""

                # Check curated override
                if cca2 in curated_map:
                    curated = curated_map[cca2]
                    entry = {
                        "code": cca2,
                        "name": curated.get("name", common_name),
                        "continent": curated.get("continent", region),
                        "capital": curated.get("capital", capital),
                        "difficulty": curated.get("difficulty", 2)
                    }
                else:
                    entry = {
                        "code": cca2,
                        "name": common_name,
                        "continent": region,
                        "capital": capital,
                        "difficulty": 2 if item.get("independent", False) else 3
                    }

                # Kid story
                story = KID_FLAG_STORIES.get(
                    cca2,
                    f"A vibrant flag of {entry['name']} filled with colorful stripes, emblems, and friendly shapes to discover!"
                )
                entry["kid_story"] = story
                catalog.append(entry)

            # Sort catalog alphabetically by country name
            catalog.sort(key=lambda x: x["name"])
            return catalog
    except Exception as e:
        print(f"Warning: Could not fetch online dataset ({e}), falling back to curated list.")

    # Fallback to local curated list
    enriched = []
    for c in WORLD_COUNTRIES:
        c_copy = dict(c)
        c_copy["kid_story"] = KID_FLAG_STORIES.get(
            c["code"],
            f"A colorful national flag of {c['name']} filled with vibrant stripes and friendly shapes to explore!"
        )
        enriched.append(c_copy)
    return enriched

def main():
    parser = argparse.ArgumentParser(description="Download high-resolution flag images for Vexillo.")
    parser.add_argument("--all", action="store_true", help="Download all world flags")
    parser.add_argument("--sample", type=int, default=0, help="Download only N sample flags")
    parser.add_argument("--out-dir", default="resources/flags", help="Output directory for flags")
    args = parser.parse_args()

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(project_root, args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    
    print("Building comprehensive world country catalog...")
    full_catalog = fetch_comprehensive_country_catalog()
    print(f"Catalog contains {len(full_catalog)} countries and territories.")

    # Save metadata JSON
    metadata_path = os.path.join(project_root, "resources", "countries.json")
    os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(full_catalog, f, indent=2, ensure_ascii=False)
    print(f"Saved complete country metadata ({len(full_catalog)} entries) to: {metadata_path}")

    targets = full_catalog
    if args.sample > 0:
        targets = targets[:args.sample]
    elif not args.all:
        print("Please specify --all or --sample <N>. Run with -h for help.")
        sys.exit(0)

    print(f"Starting download of {len(targets)} flags into {out_dir}...")
    with ThreadPoolExecutor(max_workers=16) as executor:
        results = list(executor.map(lambda c: download_flag(c, out_dir), targets))

    success = sum(1 for r in results if r[0])
    cached = sum(1 for r in results if r[2] == "Cached")
    downloaded = sum(1 for r in results if r[2] == "Downloaded")
    print(f"Download complete: {success}/{len(targets)} flags ready ({cached} cached, {downloaded} newly downloaded).")

if __name__ == "__main__":
    main()
