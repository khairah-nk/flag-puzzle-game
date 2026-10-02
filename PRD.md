# Product Requirements Document (PRD)
## Project: Vexillo - The Modern Flag Puzzle Game
**Platform:** Python & Streamlit  
**Status:** Planning / Ready for Implementation  
**Version:** 1.0.0  

---

## 1. Executive Summary & Vision
**Vexillo** is an interactive, visually stunning flag puzzle game built using **Python and Streamlit**. It turns world geography and vexillology (the study of flags) into an addictive, educational, and brain-teasing experience. 

The application offers three dedicated editions:
- **🌍 World Flags Edition:** 250 sovereign nations and territories with continental filters.
- **🇲🇾 Malaysian State Flags Edition:** Complete dedicated edition featuring all 13 Malaysian states, Federal Territories, and Jalur Gemilang (17 flags).
- **🇺🇸 US States Edition:** Complete dedicated edition featuring all 50 US States (Alabama to Wyoming), state capitals, nicknames, and the United States Stars and Stripes national flag (51 flags).
- **Total Local Catalog:** **318 Flags** with full offline caching and audio voice pronunciation.

---

## 2. Core Target Audience & Age Group Profiles

The game features two distinct, tailored **Age Profiles** selectable at any time:

### 🧒 Profile A: Toddlers & Kids (Ages 3–9)
- **Primary Goal:** Sensory play, shape & color recognition, early geographical curiosity, and vocabulary building.
- **Puzzle Sizing (Minimum 4 Pieces):** 
  - **4 Pieces ($2 \times 2$ Grid):** Minimum piece size for kids. Four corner quadrants for fun matching.
  - **6 Pieces ($2 \times 3$ Grid):** Early elementary challenge.
  - **9 Pieces ($3 \times 3$ Grid):** Advanced kid challenge.
- **Audio Pronunciation:** Big interactive **"🔊 Say Country Name"** button that clearly speaks the country name aloud using natural text-to-speech.
- **Fun Flag Story / Kid Description:** Whimsical, visual-first descriptions that relate flag patterns to everyday fun things (e.g., pancakes, stars, superhero crosses, animals).
- **UI Feel:** Large touch-friendly buttons, gentle audio chimes, celebratory confetti, no stressful countdown timers.

### 🧑 Profile B: Adults & Enthusiasts (Ages 10+)
- **Primary Goal:** Cognitive challenge, vexillological trivia, pattern matching, and speed mastery.
- **Puzzle Sizing:** Flexible piece selector: **4 pieces ($2 \times 2$)**, **6 pieces ($2 \times 3$)**, **9 pieces ($3 \times 3$)**, **16 pieces ($4 \times 4$)**, **25 pieces ($5 \times 5$)**.
- **Content:** Rich vexillological facts, official capital cities, regional maps, historical context.
- **Mechanics:** Precision stopwatch, move efficiency tracking, global daily seed, high-score leaderboards.
- **UI Feel:** Sleek dark glassmorphism, compact HUD, minimalist aesthetic.

---

## 3. Game Modes & Mechanics

### Mode 1: Flag Grid Swap Puzzle (Primary Puzzle Mode)
- **Dynamic Slicing Engine:** Using Python's `Pillow` (PIL), flag images are split based on player preference (Minimum 4 Pieces):
  - **4 Pieces:** $2 \times 2$ grid (Minimum piece count).
  - **6 Pieces:** $2 \times 3$ or $3 \times 2$ grid.
  - **9 Pieces:** $3 \times 3$ grid.
  - **16 Pieces:** $4 \times 4$ grid.
  - **25 Pieces:** $5 \times 5$ grid.
- **Piece Chooser Control:** A simple slider in the sidebar allowing instant adjustment of the number of pieces.
- **Drag & Drop & Tile Swapping:** Players can either drag-and-drop tiles onto each other or tap tiles to swap positions.
- **Audio Pronunciation:** A prominent **"🔊 Hear Country Name"** button powered by the browser's Web Speech API (`window.speechSynthesis`) for zero-latency, realistic voice readout.
- **Toddler Flag Explorer Card:** When Kids mode is active, display a cheerful card with the "Fun Flag Story" (e.g., *"Japan has a bright red morning sun like a warm strawberry pancake in fluffy white snow!"*).

### Mode 2: Mystery Flag Reveal (Scratch & Guess)
- Flag concealed behind scratchable/clickable tiles.
- In Kids mode: Free reveals with audio clues and phonetic hints.
- In Adult mode: Score penalties per reveal with capital/continent trivia questions.

### Mode 3: Daily Flag Challenge
- One synchronized flag per calendar day with persistent solve streaks.

---

## 4. Key Functional Requirements

| Category | Requirement | Description |
| :--- | :--- | :--- |
| **Profile Engine** | Age Group Switcher | Toggle between **Toddlers & Kids** and **Adult** modes, dynamically reconfiguring UI styles, piece options, and trivia text. |
| **Puzzle Slicer** | Flexible Piece Slicer | Slices flags into 2 pieces (halves), 4, 6, 9, 16, or 25 pieces using PIL coordinates `(left, top, right, bottom)`. |
| **Audio Engine** | Voice Pronunciation | Streamlit HTML/JS component leveraging the Web Speech API (`speechSynthesis.speak`) to pronounce country names in clear English or localized accents. |
| **Content Engine** | Toddler Fun Descriptions | Database of whimsical, imaginative flag descriptions connecting colors, symbols, and shapes to kid-friendly analogies. |
| **Asset Engine** | Offline Flag Library | 250+ high-resolution PNG & SVG flags stored locally in `resources/flags/`. |
| **Metadata Engine**| Country Data Store | JSON catalog in `resources/countries.json` containing ISO codes, country names, capitals, continents, standard facts, and toddler fun stories. |
| **Scoring & Timer** | Adaptive HUD | Timers and move counters visible for Adults; positive reinforcement and stars/confetti for Kids. |

---

## 5. System Architecture & Tech Stack

### Tech Stack
- **Runtime:** Python 3.10+
- **Application Framework:** Streamlit (`>= 1.35.0`)
- **Image Manipulation:** Pillow (`PIL`)
- **Data & Computation:** Pandas, NumPy
- **Styling:** Custom Vanilla CSS injected via `st.markdown(unsafe_allow_html=True)` and `.streamlit/config.toml`
- **Assets:** High-resolution flag dataset (SVG & 512px PNGs from FlagCDN / open-source MIT repos)

### Proposed Project Directory Structure
```
flag-puzzle-game/
├── PRD.md                          # Product Requirements Document
├── DESIGN_SYSTEM.md                # Color palette, typography, UI components guide
├── app.py                          # Streamlit main entrypoint
├── .streamlit/
│   └── config.toml                 # Streamlit theme & server configuration
├── styles/
│   └── main.css                    # Custom CSS styling (glassmorphism, animations)
├── src/
│   ├── __init__.py
│   ├── config.py                   # Game constants, paths, and settings
│   ├── engine/
│   │   ├── __init__.py
│   │   ├── puzzle_core.py          # Grid slicing, scrambling, swap verification
│   │   └── scoring.py              # Score calculation & streak evaluation
│   ├── data/
│   │   ├── __init__.py
│   │   └── country_loader.py       # Reads country metadata and filters
│   └── ui/
│       ├── __init__.py
│       ├── components.py           # Custom cards, badges, timers, tile renderers
│       └── views.py                # View layouts (Home, Play, Gallery, Stats)
├── scripts/
│   └── download_flags.py           # Automated utility to download & curate flag assets
├── resources/
│   ├── countries.json              # Country metadata (names, continents, capitals)
│   └── flags/                      # Local flag assets (PNGs & SVGs)
└── data/
    └── user_stats.json             # Local player records and achievements
```

---

## 6. UI / UX Layout & Flow

1. **Top Bar / Header:**
   - App Logo & Title ("VEXILLO")
   - Game Mode Selector (Tabs or Pills: *Tile Swap*, *Mystery Reveal*, *Daily Challenge*, *Flag Dex*)
   - Region & Difficulty Filter (All, Europe, Africa, Asia, Americas, Oceania)
   - Live Session Stats (Current Streak, High Score, Moves, Timer)

2. **Main Gameplay Arena:**
   - **Left / Center Column:** The Puzzle Board ($N \times N$ interactive clickable grid).
   - **Right Column (Sidebar/HUD):**
     - Target flag preview (hidden or toggleable blur based on difficulty)
     - Clues & Hints Drawer (Country Continent, Capital, Fun Fact)
     - Control buttons: *Reset Board*, *Give Up*, *New Flag*, *Toggle Tile Numbers*

3. **Victory Screen Modal / Banner:**
   - High-contrast celebratory card with confetti
   - Solved flag display with official country name and coat of arms / fun fact
   - Stats summary: Total time, total moves, accuracy rating, and "Next Flag" button

---

## 7. Roadmap & Phased Execution

- **Phase 1: Foundation & Assets (Current)**
  - PRD & Design System specification.
  - Setup asset acquisition pipeline (flag downloader script & country dataset).
- **Phase 2: Core Game Engine**
  - Implement image splitter (`puzzle_core.py`) with PIL.
  - State management for tile swapping and solution verification.
- **Phase 3: Streamlit UI & Visual Design System**
  - Inject custom modern CSS (dark theme, glassmorphism, responsive tiles).
  - Build interactive board components and controls.
- **Phase 4: Game Modes & Polish**
  - Mystery Reveal mode, difficulty settings, and scoring system.
  - Sound effects / celebratory animations and local stats storage.
