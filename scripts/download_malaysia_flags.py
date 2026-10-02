#!/usr/bin/env python3
"""
scripts/download_malaysia_flags.py
Downloads high-resolution Malaysian state and federal territory flags
and compiles metadata for the Malaysian State Flag Edition.
"""

import os
import json
import time
import requests

MALAYSIA_STATES = [
    {
        "code": "my_jhr",
        "name": "Johor",
        "capital": "Johor Bahru",
        "title": "File:Flag of Johor.svg",
        "kid_story": "A royal midnight-blue flag with a bright red canton holding a white crescent moon and star of courage!"
    },
    {
        "code": "my_kdh",
        "name": "Kedah",
        "capital": "Alor Setar",
        "title": "File:Flag of Kedah.svg",
        "kid_story": "A brave red flag with a golden shield, a yellow crescent, and a ring of rice stalks for the rice bowl of Malaysia!"
    },
    {
        "code": "my_ktn",
        "name": "Kelantan",
        "capital": "Kota Bharu",
        "title": "File:Flag of Kelantan.svg",
        "kid_story": "A bright cherry-red banner with a white royal crescent, star, and two speared daggers of royal honor!"
    },
    {
        "code": "my_mlk",
        "name": "Melaka",
        "capital": "Bandar Melaka",
        "title": "File:Flag of Malacca.svg",
        "kid_story": "Top blue, bottom red, and a bright yellow crescent and star like a smiling moon over historic Melaka!"
    },
    {
        "code": "my_nsn",
        "name": "Negeri Sembilan",
        "capital": "Seremban",
        "title": "File:Flag of Negeri Sembilan.svg",
        "kid_story": "A sunny yellow flag with a diagonal corner split into royal black and brave red triangles!"
    },
    {
        "code": "my_phg",
        "name": "Pahang",
        "capital": "Kuantan",
        "title": "File:Flag of Pahang.svg",
        "kid_story": "Two bold horizontal halves: snowy pure white on top and majestic charcoal black on bottom!"
    },
    {
        "code": "my_prk",
        "name": "Perak",
        "capital": "Ipoh",
        "title": "File:Flag of Perak.svg",
        "kid_story": "Three royal tri-stripes: white, yellow, and black representing the Sultan, Raja Muda, and Raja Di-Hilir!"
    },
    {
        "code": "my_pls",
        "name": "Perlis",
        "capital": "Kangar",
        "title": "File:Flag of Perlis.svg",
        "kid_story": "Two joyful horizontal stripes: bright sunflower yellow on top and deep sea-blue on bottom!"
    },
    {
        "code": "my_png",
        "name": "Pulau Pinang",
        "capital": "George Town",
        "title": "File:Flag of Penang.svg",
        "kid_story": "Three ocean stripes (cyan, white, yellow) with a tropical green betel nut palm tree right in the middle!"
    },
    {
        "code": "my_sbh",
        "name": "Sabah",
        "capital": "Kota Kinabalu",
        "title": "File:Flag of Sabah.svg",
        "kid_story": "Zircon blue, white, and chilli red stripes with a silhouetted royal silhouette of majestic Mount Kinabalu!"
    },
    {
        "code": "my_swk",
        "name": "Sarawak",
        "capital": "Kuching",
        "title": "File:Flag of Sarawak.svg",
        "kid_story": "Golden yellow field with red and black diagonal cross-stripes and a shining nine-pointed yellow star!"
    },
    {
        "code": "my_sgr",
        "name": "Selangor",
        "capital": "Shah Alam",
        "title": "File:Flag of Selangor.svg",
        "kid_story": "Four checkered quadrants of yellow and red, with a bright white crescent and five-pointed star of peace!"
    },
    {
        "code": "my_trg",
        "name": "Terengganu",
        "capital": "Kuala Terengganu",
        "title": "File:Flag of Terengganu.svg",
        "kid_story": "A snowy white border framing a deep black night sky holding a shiny white crescent moon and star!"
    },
    {
        "code": "my_kul",
        "name": "Kuala Lumpur",
        "capital": "Kuala Lumpur",
        "title": "File:Flag of Kuala Lumpur, Malaysia.svg",
        "kid_story": "Bold red, white, and blue stripes with a golden fourteen-pointed star and crescent glowing over the twin towers city!"
    },
    {
        "code": "my_pjy",
        "name": "Putrajaya",
        "capital": "Putrajaya",
        "title": "File:Flag of Putrajaya.svg",
        "kid_story": "Turquoise blue sides framing a golden yellow center with the Malaysian royal crest and golden crescent star!"
    },
    {
        "code": "my_lbn",
        "name": "Labuan",
        "capital": "Victoria",
        "title": "File:Flag of Labuan.svg",
        "kid_story": "Three bold horizontal bars of red, white, and blue with a glowing golden crescent moon and fourteen-pointed star!"
    },
    {
        "code": "my_msia",
        "name": "Malaysia (Jalur Gemilang)",
        "capital": "Kuala Lumpur",
        "title": "File:Flag of Malaysia.svg",
        "kid_story": "The glorious Jalur Gemilang! 14 red and white stripes of unity with a royal blue canton and golden crescent and 14-pointed star!"
    }
]

API_URL = "https://commons.wikimedia.org/w/api.php"
HEADERS = {'User-Agent': 'VexilloFlagGame/2.0 (educational puzzle app; contact: info@vexillogame.local)'}

def fetch_flag(state, output_dir):
    code = state["code"]
    title = state["title"]
    target_path = os.path.join(output_dir, f"{code}.png")

    if os.path.exists(target_path) and os.path.getsize(target_path) > 1000:
        return True, code, "Cached"

    params = {
        "action": "query",
        "titles": title,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": "640",
        "format": "json"
    }

    try:
        r = requests.get(API_URL, params=params, headers=HEADERS, timeout=12)
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        thumb_url = None
        for pid, page in pages.items():
            if "imageinfo" in page and len(page["imageinfo"]) > 0:
                thumb_url = page["imageinfo"][0].get("thumburl")
                break

        if not thumb_url:
            return False, code, f"No thumburl in API response for {title}"

        img_resp = requests.get(thumb_url, headers=HEADERS, timeout=15)
        if img_resp.status_code == 200 and len(img_resp.content) > 100:
            with open(target_path, "wb") as f:
                f.write(img_resp.content)
            return True, code, "Downloaded"
        return False, code, f"HTTP {img_resp.status_code}"
    except Exception as e:
        return False, code, str(e)

def main():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(project_root, "resources", "flags_malaysia")
    os.makedirs(out_dir, exist_ok=True)

    metadata_path = os.path.join(project_root, "resources", "malaysia_states.json")
    clean_metadata = []
    for s in MALAYSIA_STATES:
        clean_metadata.append({
            "code": s["code"],
            "name": s["name"],
            "capital": s["capital"],
            "continent": "Malaysia (State Edition)",
            "difficulty": 1,
            "kid_story": s["kid_story"]
        })

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(clean_metadata, f, indent=2, ensure_ascii=False)
    print(f"Saved Malaysian state metadata to: {metadata_path}")

    print(f"Downloading {len(MALAYSIA_STATES)} Malaysian state flags...")
    success = 0
    for s in MALAYSIA_STATES:
        ok, code, msg = fetch_flag(s, out_dir)
        if ok:
            success += 1
            print(f"  [OK] {s['name']} ({code}): {msg}")
        else:
            print(f"  [FAIL] {s['name']} ({code}): {msg}")
        time.sleep(0.15)  # Be polite to Wikimedia API

    print(f"Finished: {success}/{len(MALAYSIA_STATES)} Malaysian state flags ready in {out_dir}")

if __name__ == "__main__":
    main()
