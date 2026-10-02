#!/usr/bin/env python3
"""
scripts/download_usa_flags.py
Downloads high-resolution US state flag images from FlagCDN
and compiles resources/usa_states.json with capitals, nicknames, and toddler stories.
"""

import os
import json
import requests
from concurrent.futures import ThreadPoolExecutor

US_STATES_DATA = [
    {
        "code": "us_al", "state_code": "al", "name": "Alabama", "capital": "Montgomery",
        "nickname": "Yellowhammer State",
        "kid_story": "A big bold red 'X' cross shining bright on pure snowy white, like a giant game of tic-tac-toe!",
        "difficulty": 1
    },
    {
        "code": "us_ak", "state_code": "ak", "name": "Alaska", "capital": "Juneau",
        "nickname": "The Last Frontier",
        "kid_story": "Eight twinkling golden stars in a deep dark midnight-blue sky forming the Big Dipper constellation!",
        "difficulty": 1
    },
    {
        "code": "us_az", "state_code": "az", "name": "Arizona", "capital": "Phoenix",
        "nickname": "Grand Canyon State",
        "kid_story": "A glowing copper star rising up with thirteen warm red and yellow sunrise rays shining across the desert!",
        "difficulty": 1
    },
    {
        "code": "us_ar", "state_code": "ar", "name": "Arkansas", "capital": "Little Rock",
        "nickname": "The Natural State",
        "kid_story": "A sparkling white diamond holding blue stars on a bright red blanket, like a treasure box!",
        "difficulty": 2
    },
    {
        "code": "us_ca", "state_code": "ca", "name": "California", "capital": "Sacramento",
        "nickname": "The Golden State",
        "kid_story": "A friendly giant brown grizzly bear strolling across a grassy hill under a bright red star!",
        "difficulty": 1
    },
    {
        "code": "us_co", "state_code": "co", "name": "Colorado", "capital": "Denver",
        "nickname": "Centennial State",
        "kid_story": "A cheerful bright red letter 'C' hugging a warm golden honey-drop sunshine inside snowy blue stripes!",
        "difficulty": 1
    },
    {
        "code": "us_ct", "state_code": "ct", "name": "Connecticut", "capital": "Hartford",
        "nickname": "Constitution State",
        "kid_story": "Three yummy green grapevines bearing sweet juicy grapes on a silver royal shield!",
        "difficulty": 2
    },
    {
        "code": "us_de", "state_code": "de", "name": "Delaware", "capital": "Dover",
        "nickname": "The First State",
        "kid_story": "A cozy colonial blue flag with a golden diamond holding a farmer, a sailor, and an ox!",
        "difficulty": 2
    },
    {
        "code": "us_fl", "state_code": "fl", "name": "Florida", "capital": "Tallahassee",
        "nickname": "Sunshine State",
        "kid_story": "A bold red saltire cross framing a sunny golden seal of tall green sabal palm trees and blooming flowers!",
        "difficulty": 1
    },
    {
        "code": "us_ga", "state_code": "ga", "name": "Georgia", "capital": "Atlanta",
        "nickname": "Peach State",
        "kid_story": "Three bold candy stripes of red and white with a blue corner of thirteen stars protecting the arch of wisdom!",
        "difficulty": 2
    },
    {
        "code": "us_hi", "state_code": "hi", "name": "Hawaii", "capital": "Honolulu",
        "nickname": "Aloha State",
        "kid_story": "Eight ocean stripes of red, white, and blue for the Hawaiian islands with a royal Union Jack corner!",
        "difficulty": 1
    },
    {
        "code": "us_id", "state_code": "id", "name": "Idaho", "capital": "Boise",
        "nickname": "Gem State",
        "kid_story": "A brave gold-mining explorer and lady of liberty by snowy mountains and a blue river!",
        "difficulty": 2
    },
    {
        "code": "us_il", "state_code": "il", "name": "Illinois", "capital": "Springfield",
        "nickname": "Prairie State",
        "kid_story": "A proud bald eagle perched on a rock holding a red, white, and blue shield of liberty on snowy white!",
        "difficulty": 2
    },
    {
        "code": "us_in", "state_code": "in", "name": "Indiana", "capital": "Indianapolis",
        "nickname": "Hoosier State",
        "kid_story": "A blazing golden torch of freedom shining bright with nineteen stars in a royal midnight sky!",
        "difficulty": 1
    },
    {
        "code": "us_ia", "state_code": "ia", "name": "Iowa", "capital": "Des Moines",
        "nickname": "Hawkeye State",
        "kid_story": "Three vertical stripes of blue, white, and red with a majestic soaring eagle carrying blue ribbons!",
        "difficulty": 2
    },
    {
        "code": "us_ks", "state_code": "ks", "name": "Kansas", "capital": "Topeka",
        "nickname": "Sunflower State",
        "kid_story": "A happy bright yellow sunflower blossoming above a sunrise scene on deep navy blue!",
        "difficulty": 2
    },
    {
        "code": "us_ky", "state_code": "ky", "name": "Kentucky", "capital": "Frankfort",
        "nickname": "Bluegrass State",
        "kid_story": "A buckskin pioneer and a gentleman in a suit shaking hands with goldenrod flowers smiling below!",
        "difficulty": 2
    },
    {
        "code": "us_la", "state_code": "la", "name": "Louisiana", "capital": "Baton Rouge",
        "nickname": "Pelican State",
        "kid_story": "A gentle mother pelican bird with her wings spread caring for her three cute fluffy chicks in a nest!",
        "difficulty": 1
    },
    {
        "code": "us_me", "state_code": "me", "name": "Maine", "capital": "Augusta",
        "nickname": "Pine Tree State",
        "kid_story": "A tall green pine tree guarded by a moose resting in a meadow with a sailor and farmer!",
        "difficulty": 2
    },
    {
        "code": "us_md", "state_code": "md", "name": "Maryland", "capital": "Annapolis",
        "nickname": "Old Line State",
        "kid_story": "A colorful royal checkerboard puzzle of golden-black heraldic bars and red-white cross bottony!",
        "difficulty": 1
    },
    {
        "code": "us_ma", "state_code": "ma", "name": "Massachusetts", "capital": "Boston",
        "nickname": "Bay State",
        "kid_story": "A blue shield of peace on crisp white with a golden arm holding a saber defending freedom!",
        "difficulty": 2
    },
    {
        "code": "us_mi", "state_code": "mi", "name": "Michigan", "capital": "Lansing",
        "nickname": "Great Lakes State",
        "kid_story": "A friendly tall elk and a big moose standing guard beside a sun rising over the blue Great Lakes!",
        "difficulty": 2
    },
    {
        "code": "us_mn", "state_code": "mn", "name": "Minnesota", "capital": "Saint Paul",
        "nickname": "North Star State",
        "kid_story": "A sleek modern shape of the North Star shining bright over blue waters and peaceful skies!",
        "difficulty": 1
    },
    {
        "code": "us_ms", "state_code": "ms", "name": "Mississippi", "capital": "Jackson",
        "nickname": "Magnolia State",
        "kid_story": "A beautiful white blooming magnolia flower surrounded by twenty-one golden stars on red and blue bars!",
        "difficulty": 1
    },
    {
        "code": "us_mo", "state_code": "mo", "name": "Missouri", "capital": "Jefferson City",
        "nickname": "Show Me State",
        "kid_story": "Red, white, and blue stripes guarded by two strong brown bears holding a circle of twenty-four stars!",
        "difficulty": 2
    },
    {
        "code": "us_mt", "state_code": "mt", "name": "Montana", "capital": "Helena",
        "nickname": "Treasure State",
        "kid_story": "Tall rocky mountains, rolling green hills, and roaring waterfalls under bright blue skies!",
        "difficulty": 2
    },
    {
        "code": "us_ne", "state_code": "ne", "name": "Nebraska", "capital": "Lincoln",
        "nickname": "Cornhusker State",
        "kid_story": "A hardworking blacksmith by his anvil with a chugging steam train and paddlewheel riverboat!",
        "difficulty": 2
    },
    {
        "code": "us_nv", "state_code": "nv", "name": "Nevada", "capital": "Carson City",
        "nickname": "Silver State",
        "kid_story": "A glittering silver star nestled between friendly green sagebrush branches in a midnight sky corner!",
        "difficulty": 2
    },
    {
        "code": "us_nh", "state_code": "nh", "name": "New Hampshire", "capital": "Concord",
        "nickname": "Granite State",
        "kid_story": "A historic wooden sailing ship resting by granite rocks surrounded by a golden laurel wreath of stars!",
        "difficulty": 2
    },
    {
        "code": "us_nj", "state_code": "nj", "name": "New Jersey", "capital": "Trenton",
        "nickname": "Garden State",
        "kid_story": "A warm creamy jersey-buff flag with goddesses of liberty and agriculture holding ripe harvest baskets!",
        "difficulty": 2
    },
    {
        "code": "us_nm", "state_code": "nm", "name": "New Mexico", "capital": "Santa Fe",
        "nickname": "Land of Enchantment",
        "kid_story": "An ancient bright red Zia sun symbol with four sets of rays shining over a warm golden-yellow canvas!",
        "difficulty": 1
    },
    {
        "code": "us_ny", "state_code": "ny", "name": "New York", "capital": "Albany",
        "nickname": "Empire State",
        "kid_story": "Lady Liberty with her cap of freedom and Justice with her balance scales smiling by the Hudson River!",
        "difficulty": 2
    },
    {
        "code": "us_nc", "state_code": "nc", "name": "North Carolina", "capital": "Raleigh",
        "nickname": "Tar Heel State",
        "kid_story": "A bold blue side bar holding a glowing white star flanked by 'N' and 'C' next to red and white stripes!",
        "difficulty": 1
    },
    {
        "code": "us_nd", "state_code": "nd", "name": "North Dakota", "capital": "Bismarck",
        "nickname": "Peace Garden State",
        "kid_story": "A noble bald eagle spreading wide wings clutching arrows and an olive branch of peace!",
        "difficulty": 2
    },
    {
        "code": "us_oh", "state_code": "oh", "name": "Ohio", "capital": "Columbus",
        "nickname": "Buckeye State",
        "kid_story": "The only swallowtail flag in the country! A buckeye circle with seventeen stars and zooming stripes!",
        "difficulty": 1
    },
    {
        "code": "us_ok", "state_code": "ok", "name": "Oklahoma", "capital": "Oklahoma City",
        "nickname": "Sooner State",
        "kid_story": "A traditional Osage buffalo-skin shield decorated with eagle feathers and an olive peace pipe!",
        "difficulty": 1
    },
    {
        "code": "us_or", "state_code": "or", "name": "Oregon", "capital": "Salem",
        "nickname": "Beaver State",
        "kid_story": "Golden covered wagons heading west under mountains and thirty-three stars on royal navy blue!",
        "difficulty": 2
    },
    {
        "code": "us_pa", "state_code": "pa", "name": "Pennsylvania", "capital": "Harrisburg",
        "nickname": "Keystone State",
        "kid_story": "Two beautiful black draft horses standing on their hind legs guarding a golden keystone shield!",
        "difficulty": 2
    },
    {
        "code": "us_ri", "state_code": "ri", "name": "Rhode Island", "capital": "Providence",
        "nickname": "Ocean State",
        "kid_story": "A gleaming golden anchor of hope surrounded by thirteen golden stars on a clean snowy white banner!",
        "difficulty": 1
    },
    {
        "code": "us_sc", "state_code": "sc", "name": "South Carolina", "capital": "Columbia",
        "nickname": "Palmetto State",
        "kid_story": "A smiling white crescent moon shining next to a tall tropical palmetto palm tree on indigo blue!",
        "difficulty": 1
    },
    {
        "code": "us_sd", "state_code": "sd", "name": "South Dakota", "capital": "Pierre",
        "nickname": "Mount Rushmore State",
        "kid_story": "A blazing golden sun sending warm triangular rays across a clear sky-blue field!",
        "difficulty": 2
    },
    {
        "code": "us_tn", "state_code": "tn", "name": "Tennessee", "capital": "Nashville",
        "nickname": "Volunteer State",
        "kid_story": "A bright crimson flag with three white stars spinning together inside a blue circle of unity!",
        "difficulty": 1
    },
    {
        "code": "us_tx", "state_code": "tx", "name": "Texas", "capital": "Austin",
        "nickname": "The Lone Star State",
        "kid_story": "The famous Lone Star flag! A giant brilliant white star in deep blue with bold white and red bars!",
        "difficulty": 1
    },
    {
        "code": "us_ut", "state_code": "ut", "name": "Utah", "capital": "Salt Lake City",
        "nickname": "Beehive State",
        "kid_story": "A golden beehive of friendly busy bees inside a white star on bold blue, white, and red mountain stripes!",
        "difficulty": 1
    },
    {
        "code": "us_vt", "state_code": "vt", "name": "Vermont", "capital": "Montpelier",
        "nickname": "Green Mountain State",
        "kid_story": "A majestic tall green pine tree with golden wheat sheaves and a cow resting in green pastures!",
        "difficulty": 2
    },
    {
        "code": "us_va", "state_code": "va", "name": "Virginia", "capital": "Richmond",
        "nickname": "Old Dominion",
        "kid_story": "Virtus dressed like an ancient hero holding a spear of bravery with a red wreath of persimmons!",
        "difficulty": 2
    },
    {
        "code": "us_wa", "state_code": "wa", "name": "Washington", "capital": "Olympia",
        "nickname": "Evergreen State",
        "kid_story": "A lush forest-green flag holding a historic portrait of George Washington inside a golden ring!",
        "difficulty": 1
    },
    {
        "code": "us_wv", "state_code": "wv", "name": "West Virginia", "capital": "Charleston",
        "nickname": "Mountain State",
        "kid_story": "Two brave mountaineers resting by a giant stone of freedom framed by rhododendron flower garlands!",
        "difficulty": 2
    },
    {
        "code": "us_wi", "state_code": "wi", "name": "Wisconsin", "capital": "Madison",
        "nickname": "Badger State",
        "kid_story": "A clever little badger sitting atop a golden horn of plenty with a hardworking miner and sailor!",
        "difficulty": 2
    },
    {
        "code": "us_wy", "state_code": "wy", "name": "Wyoming", "capital": "Cheyenne",
        "nickname": "Equality State",
        "kid_story": "A proud white silhouette of an American buffalo bison standing tall on deep navy blue and red borders!",
        "difficulty": 1
    },
    {
        "code": "us_us", "state_code": "us", "name": "United States (National Flag)", "capital": "Washington, D.C.",
        "nickname": "Old Glory",
        "kid_story": "The Stars and Stripes! Fifty twinkling white star stickers in a night sky corner next to thirteen yummy candy cane stripes!",
        "difficulty": 1
    }
]

BASE_URL = "https://flagcdn.com/w640/{asset}.png"

def download_flag(state, output_dir):
    code = state["code"]
    state_code = state["state_code"]
    target_path = os.path.join(output_dir, f"{code}.png")

    if os.path.exists(target_path) and os.path.getsize(target_path) > 500:
        return True, code, "Cached"

    # National flag is 'us', states are 'us-{code}'
    asset_name = "us" if state_code == "us" else f"us-{state_code}"
    url = BASE_URL.format(asset=asset_name)

    try:
        resp = requests.get(url, headers={'User-Agent': 'Vexillo-Game/1.0 (educational)'}, timeout=12)
        if resp.status_code == 200:
            with open(target_path, 'wb') as f:
                f.write(resp.content)
            return True, code, "Downloaded"
        return False, code, f"HTTP {resp.status_code}"
    except Exception as e:
        return False, code, str(e)

def main():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(project_root, "resources", "flags_usa")
    os.makedirs(out_dir, exist_ok=True)

    metadata_path = os.path.join(project_root, "resources", "usa_states.json")

    # Format JSON
    formatted_data = []
    for s in US_STATES_DATA:
        item = {
            "code": s["code"],
            "name": s["name"],
            "capital": s["capital"],
            "continent": "North America",
            "nickname": s.get("nickname", ""),
            "kid_story": s["kid_story"],
            "difficulty": s.get("difficulty", 1)
        }
        formatted_data.append(item)

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(formatted_data, f, indent=2, ensure_ascii=False)
    print(f"Saved US states metadata ({len(formatted_data)} entries) to: {metadata_path}")

    print(f"Downloading {len(US_STATES_DATA)} US state flags into {out_dir}...")
    with ThreadPoolExecutor(max_workers=16) as executor:
        results = list(executor.map(lambda s: download_flag(s, out_dir), US_STATES_DATA))

    success = sum(1 for r in results if r[0])
    cached = sum(1 for r in results if r[2] == "Cached")
    downloaded = sum(1 for r in results if r[2] == "Downloaded")
    print(f"Download complete: {success}/{len(US_STATES_DATA)} flags ready ({cached} cached, {downloaded} newly downloaded).")

if __name__ == "__main__":
    main()
