"""
src/puzzle_engine.py
Core flag puzzle image slicing, state management, and country data loading.
"""

import os
import json
import base64
import random
from io import BytesIO
from typing import Dict, List, Tuple, Optional
from PIL import Image

from src.config import (
    COUNTRIES_JSON, FLAGS_DIR,
    MALAYSIA_JSON, FLAGS_MALAYSIA_DIR,
    USA_JSON, FLAGS_USA_DIR,
    EDITION_WORLD, EDITION_MALAYSIA, EDITION_USA
)

class CountryCatalog:
    def __init__(self, world_path: str = COUNTRIES_JSON, malaysia_path: str = MALAYSIA_JSON, usa_path: str = USA_JSON):
        self.world_path = world_path
        self.malaysia_path = malaysia_path
        self.usa_path = usa_path
        self.world_countries: List[Dict] = []
        self.malaysia_states: List[Dict] = []
        self.usa_states: List[Dict] = []
        self.all_entries: List[Dict] = []
        self.load()

    def load(self):
        self.world_countries = []
        if os.path.exists(self.world_path):
            with open(self.world_path, "r", encoding="utf-8") as f:
                self.world_countries = json.load(f)

        self.malaysia_states = []
        if os.path.exists(self.malaysia_path):
            with open(self.malaysia_path, "r", encoding="utf-8") as f:
                self.malaysia_states = json.load(f)

        self.usa_states = []
        if os.path.exists(self.usa_path):
            with open(self.usa_path, "r", encoding="utf-8") as f:
                self.usa_states = json.load(f)

        self.all_entries = self.world_countries + self.malaysia_states + self.usa_states

    def get_by_edition(self, edition: str, continent: str = "All Continents") -> List[Dict]:
        if edition == EDITION_MALAYSIA:
            return self.malaysia_states
        if edition == EDITION_USA:
            return self.usa_states
        
        # World Edition
        if continent == "All Continents":
            return self.world_countries
        return [c for c in self.world_countries if continent.lower() in c.get("continent", "").lower()]

    def get_by_code(self, code: str) -> Optional[Dict]:
        for c in self.all_entries:
            if c.get("code") == code:
                return c
        return None

    def get_flag_path(self, code: str) -> str:
        if code.startswith("my_"):
            return os.path.join(FLAGS_MALAYSIA_DIR, f"{code}.png")
        if code.startswith("us_"):
            return os.path.join(FLAGS_USA_DIR, f"{code}.png")
        return os.path.join(FLAGS_DIR, f"{code}.png")

    def get_random_entry(self, edition: str, continent: str = "All Continents", exclude_code: Optional[str] = None) -> Dict:
        pool = self.get_by_edition(edition, continent)
        if exclude_code and len(pool) > 1:
            pool = [c for c in pool if c.get("code") != exclude_code]
        if not pool:
            pool = self.all_entries
        return random.choice(pool)

    def get_all_entries_with_base64(self) -> List[Dict]:
        """
        Returns all catalog entries with cached base64 flag image strings for smooth web rendering.
        """
        if hasattr(self, "_cached_entries_b64") and self._cached_entries_b64:
            return self._cached_entries_b64

        results = []
        for c in self.all_entries:
            p = self.get_flag_path(c["code"])
            if os.path.exists(p):
                with open(p, "rb") as f:
                    b64 = "data:image/png;base64," + base64.b64encode(f.read()).decode("utf-8")
                    item = dict(c)
                    item["flag_b64"] = b64
                    results.append(item)
        self._cached_entries_b64 = results
        return results


class FlagPuzzleSlicer:
    """
    Slices flag images into customizable pieces (e.g. 2 halves, 4, 6, 9, 16, 25 pieces)
    and produces base64 image representations for smooth rendering.
    """
    
    @staticmethod
    def slice_flag(flag_path: str, rows: int, cols: int) -> Tuple[List[str], str, str, float]:
        """
        Slices a flag image into rows x cols pieces with zero gap edge alignment.
        Returns:
            pieces_base64: List of base64 PNG data URLs corresponding to indices 0..(rows*cols - 1)
            full_flag_base64: The entire original image as a base64 data URL
            aspect_ratio_str: CSS aspect ratio string (e.g. '960 / 480' or '640 / 427')
            aspect_ratio_val: Float value of width / height (e.g. 2.0 or 1.5)
        """
        img = Image.open(flag_path).convert("RGBA")
        width, height = img.size

        # Save full image base64
        full_buffer = BytesIO()
        img.save(full_buffer, format="PNG")
        full_flag_b64 = "data:image/png;base64," + base64.b64encode(full_buffer.getvalue()).decode("utf-8")

        pieces_b64 = []
        for r in range(rows):
            for c in range(cols):
                x0 = round(c * width / cols)
                y0 = round(r * height / rows)
                x1 = round((c + 1) * width / cols)
                y1 = round((r + 1) * height / rows)
                box = (x0, y0, x1, y1)
                piece = img.crop(box)
                
                buf = BytesIO()
                piece.save(buf, format="PNG")
                b64_str = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")
                pieces_b64.append(b64_str)

        aspect_ratio_val = float(width) / float(height)
        aspect_ratio_str = f"{width} / {height}"
        return pieces_b64, full_flag_b64, aspect_ratio_str, aspect_ratio_val

    @staticmethod
    def generate_scrambled_indices(num_pieces: int) -> List[int]:
        """
        Generates a scrambled permutation of [0..num_pieces - 1].
        Guarantees that the scrambled puzzle is NOT initially in solved order.
        """
        indices = list(range(num_pieces))
        if num_pieces == 2:
            return [1, 0]  # Simply swapped halves

        for _ in range(50):
            random.shuffle(indices)
            # Ensure not solved already and at least 2 elements are out of place
            if indices != list(range(num_pieces)):
                return indices
        
        # Fallback manual swap of first two elements
        indices = list(range(num_pieces))
        indices[0], indices[1] = indices[1], indices[0]
        return indices
