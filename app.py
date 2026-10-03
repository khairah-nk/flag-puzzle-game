"""
app.py
Main entrypoint for Vexillo - The Flag Puzzle Game.
Features:
- Show / Hide Sidebar toggle (Custom in-app button + styled native collapse controls)
- World Flags Edition (113 countries)
- Malaysian State Flag Edition (13 states + Federal Territories + Jalur Gemilang)
- Player Profiles (Kids vs Adult)
- Minimum 4 puzzle pieces (2x2 grid)
- Drag and Drop + Touch drag
- Dancing flag celebration on solve (100% visible, never covered)
- Audio pronunciation via Web Speech API
- Previous / Next navigation
"""

import os
import importlib
import streamlit as st
import streamlit.components.v1 as components

from src.config import (
    PROFILE_KIDS,
    PROFILE_ADULT,
    PIECE_OPTIONS_KIDS,
    PIECE_OPTIONS_ADULT,
    CONTINENTS,
    EDITION_WORLD,
    EDITION_MALAYSIA,
    EDITION_USA,
    THEME_CSS_PATH
)
import src.puzzle_engine
import src.board_component
import src.flag_explorer_component
importlib.reload(src.puzzle_engine)
importlib.reload(src.board_component)
importlib.reload(src.flag_explorer_component)

from src.puzzle_engine import CountryCatalog, FlagPuzzleSlicer
from src.board_component import render_puzzle_board
from src.flag_explorer_component import render_flag_explorer

# Streamlit Page Config
st.set_page_config(
    page_title="Vexillo — Flag Puzzle Game & Explorer",
    page_icon="🚩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load and inject custom styling
if os.path.exists(THEME_CSS_PATH):
    with open(THEME_CSS_PATH, "r", encoding="utf-8") as f:
        custom_css = f.read()
    st.markdown(f"<style>{custom_css}</style>", unsafe_allow_html=True)

# Initialize Catalog early for query params & session state resolution
catalog = CountryCatalog()

def set_active_flag(code: str):
    entry = catalog.get_by_code(code)
    if entry:
        st.session_state.current_code = code
        st.session_state._last_url_code = code
        st.session_state.scramble_seed += 1
        st.query_params["code"] = code
        if code.startswith("my_"):
            st.session_state.edition = EDITION_MALAYSIA
            st.session_state._last_url_edition = "malaysia"
            st.query_params["edition"] = "malaysia"
        elif code.startswith("us_"):
            st.session_state.edition = EDITION_USA
            st.session_state._last_url_edition = "usa"
            st.query_params["edition"] = "usa"
        else:
            st.session_state.edition = EDITION_WORLD
            st.session_state._last_url_edition = "world"
            st.query_params["edition"] = "world"
            # Reset continent filter to All Continents if the country is outside current filter
            curr_cont = st.session_state.get("continent", "All Continents")
            if curr_cont != "All Continents" and curr_cont.lower() not in entry.get("continent", "").lower():
                st.session_state.continent = "All Continents"

def set_page(page_name: str):
    st.session_state.current_page = page_name
    st.session_state._last_url_page = page_name
    st.query_params["page"] = page_name

# Session State Initialization (Must run before CSS check)
if "show_sidebar" not in st.session_state:
    st.session_state.show_sidebar = True

# 1. Page Navigation Sync
if "_last_url_page" not in st.session_state:
    init_page = st.query_params.get("page", "puzzle")
    if init_page not in ["puzzle", "explorer"]:
        init_page = "puzzle"
    st.session_state.current_page = init_page
    st.session_state._last_url_page = init_page
    st.query_params["page"] = init_page
else:
    qp_page = st.query_params.get("page")
    if qp_page in ["puzzle", "explorer"] and qp_page != st.session_state._last_url_page:
        st.session_state.current_page = qp_page
        st.session_state._last_url_page = qp_page

# 2. Edition Sync
if "_last_url_edition" not in st.session_state:
    init_ed = st.query_params.get("edition", "world").lower()
    if init_ed in ["malaysia", "my", EDITION_MALAYSIA.lower()]:
        st.session_state.edition = EDITION_MALAYSIA
        st.session_state._last_url_edition = "malaysia"
    elif init_ed in ["usa", "us", EDITION_USA.lower()]:
        st.session_state.edition = EDITION_USA
        st.session_state._last_url_edition = "usa"
    else:
        st.session_state.edition = EDITION_WORLD
        st.session_state._last_url_edition = "world"
else:
    qp_ed = st.query_params.get("edition")
    if qp_ed:
        qp_ed_lower = qp_ed.lower()
        if qp_ed_lower != st.session_state._last_url_edition:
            if qp_ed_lower in ["malaysia", "my", EDITION_MALAYSIA.lower()]:
                st.session_state.edition = EDITION_MALAYSIA
                st.session_state._last_url_edition = "malaysia"
            elif qp_ed_lower in ["usa", "us", EDITION_USA.lower()]:
                st.session_state.edition = EDITION_USA
                st.session_state._last_url_edition = "usa"
            else:
                st.session_state.edition = EDITION_WORLD
                st.session_state._last_url_edition = "world"

if "continent" not in st.session_state:
    st.session_state.continent = "All Continents"

if "scramble_seed" not in st.session_state:
    st.session_state.scramble_seed = 0

# 3. Flag Code Sync
if "_last_url_code" not in st.session_state:
    init_code = st.query_params.get("code")
    if not init_code or not catalog.get_by_code(init_code):
        if st.session_state.edition == EDITION_MALAYSIA:
            init_code = "my_msia"
        elif st.session_state.edition == EDITION_USA:
            init_code = "us_ca"
        else:
            init_code = "jp"
    st.session_state.current_code = init_code
    st.session_state._last_url_code = init_code
    st.query_params["code"] = init_code
else:
    qp_code = st.query_params.get("code")
    if qp_code and catalog.get_by_code(qp_code) and qp_code != st.session_state._last_url_code:
        set_active_flag(qp_code)

if "age_profile" not in st.session_state:
    st.session_state.age_profile = PROFILE_KIDS

is_kids = (st.session_state.age_profile == PROFILE_KIDS)

# Determine piece options based on age profile (minimum pieces: 4)
piece_options_dict = PIECE_OPTIONS_KIDS if is_kids else PIECE_OPTIONS_ADULT
default_pieces = 4 if is_kids else 9

if "num_pieces" not in st.session_state or st.session_state.num_pieces not in piece_options_dict or st.session_state.num_pieces < 4:
    st.session_state.num_pieces = default_pieces

# Custom styling overrides including Sidebar Show/Hide support
sidebar_visibility_css = "" if st.session_state.show_sidebar else """
    section[data-testid="stSidebar"] {
        display: none !important;
    }
"""

container_max_w = "1400px" if st.session_state.current_page == "explorer" else "1120px"

st.markdown(f"""
<style>
    {sidebar_visibility_css}

    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 2.2rem !important;
        pointer-events: none !important;
    }}
    header[data-testid="stHeader"] * {{
        pointer-events: none !important;
    }}
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] a {{
        pointer-events: auto !important;
    }}
    footer {{
        display: none !important;
    }}
    .block-container {{
        padding-top: 0.35rem !important;
        padding-bottom: 0.8rem !important;
        max-width: {container_max_w} !important;
    }}
    section[data-testid="stSidebar"] {{
        border-right: 1px solid rgba(255, 255, 255, 0.08);
        width: 320px !important;
        min-width: 320px !important;
        background: #0B1120 !important;
    }}
    section[data-testid="stSidebar"] .block-container {{
        padding-top: 0.85rem !important;
        padding-bottom: 0.8rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        gap: 0.75rem !important;
    }}
    
    /* Clean, well-spaced sidebar labels - preventing any overlap with dropdowns */
    section[data-testid="stSidebar"] [data-testid="stSelectbox"] {{
        margin-bottom: 0.2rem !important;
    }}
    section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] {{
        display: flex !important;
        align-items: center !important;
        min-height: 1.35rem !important;
        margin-top: 0.15rem !important;
        margin-bottom: 0.45rem !important;
        padding: 0 !important;
    }}
    section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p {{
        font-size: 0.75rem !important;
        font-weight: 700 !important;
        color: #94A3B8 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        margin: 0 !important;
        line-height: 1.3 !important;
    }}
    
    /* Completely hide native Streamlit collapsedControl & sidebar header to remove raw icon ligature wording */
    [data-testid="collapsedControl"],
    [data-testid="stSidebarHeader"],
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapsedControl"],
    button[data-testid="stBaseButton-header"] {{
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        width: 0 !important;
        height: 0 !important;
        overflow: hidden !important;
        position: absolute !important;
        top: -9999px !important;
        left: -9999px !important;
    }}

    /* Floating Arrow Out (Show Sidebar) Button */
    div.st-key-btn_expand_sidebar {{
        position: fixed !important;
        top: 14px !important;
        left: 14px !important;
        z-index: 1000000 !important;
        width: 40px !important;
        height: 40px !important;
        pointer-events: auto !important;
    }}
    div.st-key-btn_expand_sidebar button {{
        width: 40px !important;
        height: 40px !important;
        min-width: 40px !important;
        min-height: 40px !important;
        border-radius: 10px !important;
        background: linear-gradient(135deg, #1E293B, #0F172A) !important;
        border: 1.5px solid rgba(251, 191, 36, 0.75) !important;
        color: #FBBF24 !important;
        font-size: 1.15rem !important;
        font-weight: 900 !important;
        line-height: 1 !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5), 0 0 12px rgba(251, 191, 36, 0.35) !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 0 !important;
        cursor: pointer !important;
        pointer-events: auto !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease !important;
    }}
    div.st-key-btn_expand_sidebar button:hover {{
        transform: scale(1.08) !important;
        background: linear-gradient(135deg, #334155, #1E293B) !important;
        border-color: #FBBF24 !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 20px rgba(251, 191, 36, 0.6) !important;
    }}
    div.st-key-btn_expand_sidebar button:active {{
        transform: scale(0.95) !important;
    }}

    /* Arrow In (Hide Sidebar) Button */
    div.st-key-sb_close_btn {{
        display: flex !important;
        justify-content: flex-end !important;
    }}
    div.st-key-sb_close_btn button {{
        background: linear-gradient(135deg, #1E293B, #0F172A) !important;
        border: 1.5px solid rgba(251, 191, 36, 0.65) !important;
        color: #FBBF24 !important;
        font-size: 1.15rem !important;
        font-weight: 900 !important;
        border-radius: 10px !important;
        padding: 0 !important;
        width: 38px !important;
        height: 38px !important;
        min-height: 38px !important;
        min-width: 38px !important;
        line-height: 1 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.4), 0 0 10px rgba(251, 191, 36, 0.2) !important;
        transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease !important;
        cursor: pointer !important;
    }}
    div.st-key-sb_close_btn button:hover {{
        transform: scale(1.08) !important;
        background: #F59E0B !important;
        color: #0F172A !important;
        border-color: #F59E0B !important;
        box-shadow: 0 4px 16px rgba(251, 191, 36, 0.5) !important;
    }}
    div.st-key-sb_close_btn button:active {{
        transform: scale(0.95) !important;
    }}

    /* Sidebar Selectbox & Input Uniform Clean Styling */
    section[data-testid="stSidebar"] div[data-baseweb="select"] {{
        width: 100% !important;
        margin-top: 0 !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
        background: #1E293B !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 10px !important;
        min-height: 42px !important;
        height: auto !important;
        padding-left: 8px !important;
        padding-right: 6px !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        color: #F8FAFC !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25) !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] span {{
        white-space: nowrap !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        color: #F8FAFC !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div:hover {{
        border-color: #38BDF8 !important;
        box-shadow: 0 4px 12px rgba(56, 189, 248, 0.2) !important;
    }}
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div:focus-within {{
        border-color: #FBBF24 !important;
        box-shadow: 0 0 0 2px rgba(251, 191, 36, 0.35) !important;
    }}
    section[data-testid="stSidebar"] .st-key-sb_rand_btn button {{
        background: linear-gradient(135deg, #1E293B, #334155) !important;
        border: 1px solid rgba(251, 191, 36, 0.5) !important;
        color: #FBBF24 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        min-height: 40px !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.3) !important;
        transition: transform 0.15s ease, background 0.15s ease, box-shadow 0.15s ease !important;
    }}
    section[data-testid="stSidebar"] .st-key-sb_rand_btn button:hover {{
        transform: translateY(-1px) !important;
        background: linear-gradient(135deg, #334155, #475569) !important;
        border-color: #FBBF24 !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 18px rgba(251, 191, 36, 0.4) !important;
    }}

    /* Buttons */
    div[data-testid="stButton"] > button {{
        border-radius: 12px !important;
        font-weight: 700 !important;
        transition: transform 0.15s ease !important;
    }}
    div[data-testid="stButton"] > button:hover {{
        transform: translateY(-2px);
    }}

    .edition-pill {{
        display: inline-block;
        background: rgba(251, 191, 36, 0.15);
        color: #FBBF24;
        border: 1px solid rgba(251, 191, 36, 0.4);
        border-radius: 20px;
        padding: 3px 10px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-bottom: 4px;
    }}

    /* Stealth Navigation Bridge: Scoped exactly to bridge keys without touching any other widgets */
    .st-key-nav_prev_bridge,
    .st-key-nav_next_bridge {{
        display: none !important;
        position: fixed !important;
        top: -9999px !important;
        left: -9999px !important;
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        overflow: hidden !important;
        pointer-events: none !important;
    }}

    /* Responsive adjustments for iPad & Tablets */
    @media (max-width: 1024px) {{
        .block-container {{
            padding-top: 0.2rem !important;
            padding-bottom: 0.5rem !important;
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
        }}
        section[data-testid="stSidebar"] {{
            width: 300px !important;
            min-width: 300px !important;
        }}
    }}
    @media (max-width: 768px) {{
        section[data-testid="stSidebar"] {{
            transform: none !important;
            position: fixed !important;
            top: 0 !important;
            bottom: 0 !important;
            left: 0 !important;
            z-index: 999999 !important;
            box-shadow: 4px 0 25px rgba(0, 0, 0, 0.85) !important;
        }}
        [data-testid="stMain"],
        section.main {{
            margin-left: 0 !important;
            width: 100% !important;
            max-width: 100% !important;
        }}
    }}
    iframe[title="st.iframe"] {{
        width: 100% !important;
        max-width: 100% !important;
        border: none !important;
        display: block !important;
    }}
</style>
""", unsafe_allow_html=True)

# ==========================================
# FLOATING ARROW OUT BUTTON (When Sidebar is Hidden)
# ==========================================
if not st.session_state.show_sidebar:
    if st.button("▶", key="btn_expand_sidebar"):
        st.session_state.show_sidebar = True
        st.rerun()

# ==========================================
# SIDEBAR CONTROLS
# ==========================================
if st.session_state.show_sidebar:
    with st.sidebar:
        # Header with Logo & Arrow In Button (Hide Sidebar)
        col_sb_title, col_sb_close = st.columns([3.6, 1.4], vertical_alignment="center")
        with col_sb_title:
            st.markdown("""
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 1.4rem;">🚩</span>
                    <div>
                        <h2 style="font-size: 1.1rem; font-weight: 800; margin: 0; line-height: 1.1; color: #F8FAFC; letter-spacing: -0.01em;">VEXILLO</h2>
                        <p style="font-size: 0.68rem; color: #94A3B8; margin: 0; font-weight: 500;">Flag Puzzle & Atlas</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        with col_sb_close:
            if st.button("◀", key="sb_close_btn"):
                st.session_state.show_sidebar = False
                st.rerun()

        st.markdown("<div style='height: 1px; background: rgba(255, 255, 255, 0.08); margin: 8px 0 16px 0;'></div>", unsafe_allow_html=True)

        # 1. FLAG EDITION
        edition_options = [EDITION_WORLD, EDITION_MALAYSIA, EDITION_USA]
        ed_idx = 0
        if st.session_state.edition == EDITION_MALAYSIA:
            ed_idx = 1
        elif st.session_state.edition == EDITION_USA:
            ed_idx = 2

        selected_edition = st.selectbox(
            "🏆 Flag Edition",
            options=edition_options,
            index=ed_idx,
            key="sb_edition_select"
        )

        if selected_edition != st.session_state.edition:
            st.session_state.edition = selected_edition
            if selected_edition == EDITION_MALAYSIA:
                set_active_flag("my_msia")
            elif selected_edition == EDITION_USA:
                set_active_flag("us_ca")
            else:
                set_active_flag("jp")
            st.rerun()

        # 2. PROFILE & DIFFICULTY (Two clean, balanced columns)
        prof_col1, prof_col2 = st.columns(2)
        with prof_col1:
            selected_profile = st.selectbox(
                "👤 Mode",
                options=[PROFILE_KIDS, PROFILE_ADULT],
                index=0 if st.session_state.age_profile == PROFILE_KIDS else 1,
                format_func=lambda x: "👶 Toddler" if x == PROFILE_KIDS else "🧑 Adult",
                key="sb_profile_select"
            )
            if selected_profile != st.session_state.age_profile:
                st.session_state.age_profile = selected_profile
                st.session_state.num_pieces = 4 if selected_profile == PROFILE_KIDS else 9
                st.rerun()

        is_kids = (st.session_state.age_profile == PROFILE_KIDS)
        piece_options_dict = PIECE_OPTIONS_KIDS if is_kids else PIECE_OPTIONS_ADULT
        piece_keys = list(piece_options_dict.keys())
        if st.session_state.num_pieces not in piece_keys:
            st.session_state.num_pieces = piece_keys[0]

        with prof_col2:
            piece_idx = piece_keys.index(st.session_state.num_pieces)
            chosen_piece_count = st.selectbox(
                "🧩 Pieces",
                options=piece_keys,
                index=piece_idx,
                format_func=lambda x: f"{x} Pieces",
                key="sb_pieces_select"
            )
            if chosen_piece_count != st.session_state.num_pieces:
                st.session_state.num_pieces = chosen_piece_count
                st.rerun()

        # 3. REGION & FLAG SELECTION (Full-width rows so text is never truncated)
        active_pool = catalog.get_by_edition(st.session_state.edition, st.session_state.continent)

        if st.session_state.edition == EDITION_WORLD:
            chosen_continent = st.selectbox(
                "🌍 World Region",
                options=CONTINENTS,
                index=CONTINENTS.index(st.session_state.continent) if st.session_state.continent in CONTINENTS else 0,
                key="sb_continent_select"
            )
            if chosen_continent != st.session_state.continent:
                st.session_state.continent = chosen_continent
                countries_in_region = catalog.get_by_edition(EDITION_WORLD, chosen_continent)
                if countries_in_region:
                    st.session_state.current_code = countries_in_region[0]["code"]
                st.rerun()
            active_pool = catalog.get_by_edition(EDITION_WORLD, st.session_state.continent)

        pool_names = [f"{c['name']}" for c in active_pool]
        pool_codes = [c['code'] for c in active_pool]
        curr_entry = catalog.get_by_code(st.session_state.current_code)
        curr_name = curr_entry["name"] if curr_entry else (pool_names[0] if pool_names else "")
        curr_idx = pool_names.index(curr_name) if curr_name in pool_names else 0

        picker_label = "🎌 State Flag" if st.session_state.edition in [EDITION_MALAYSIA, EDITION_USA] else "🎌 Country Flag"
        chosen_entry_name = st.selectbox(
            picker_label,
            options=pool_names,
            index=curr_idx,
            key=f"sb_country_{st.session_state.current_code}"
        )
        if chosen_entry_name != curr_name and chosen_entry_name in pool_names:
            new_code = pool_codes[pool_names.index(chosen_entry_name)]
            set_active_flag(new_code)
            st.rerun()

        # 4. RANDOM FLAG BUTTON
        st.markdown("<div style='height: 2px;'></div>", unsafe_allow_html=True)
        if st.button("🎲 Random Flag", key="sb_rand_btn", use_container_width=True):
            rand_c = catalog.get_random_entry(
                st.session_state.edition,
                st.session_state.continent,
                exclude_code=st.session_state.current_code
            )
            set_active_flag(rand_c["code"])
            st.rerun()

# ==========================================
# MAIN INTERFACE & NAVIGATION BAR
# ==========================================
# Clean Centered Top Page Switcher
top_col_sp1, top_col_nav, top_col_sp2 = st.columns([1.5, 3.4, 1.5])
with top_col_nav:
    nav_c1, nav_c2 = st.columns(2)
    is_puz = (st.session_state.current_page == "puzzle")
    with nav_c1:
        if st.button("🧩 Flag Puzzle", key="top_nav_puzzle", use_container_width=True, type="primary" if is_puz else "secondary"):
            if not is_puz:
                set_page("puzzle")
                st.rerun()
    with nav_c2:
        if st.button("📖 View All Flags", key="top_nav_atlas", use_container_width=True, type="primary" if not is_puz else "secondary"):
            if is_puz:
                set_page("explorer")
                st.rerun()

st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

if st.session_state.current_page == "explorer":
    # ==========================================
    # FLAG EXPLORER & AUDIO ATLAS PAGE
    # ==========================================
    all_catalog_entries = catalog.get_all_entries_with_base64()

    st.markdown(f"""
        <div style="text-align: center; margin: 4px 0 12px 0;">
            <span class="edition-pill">🔊 Interactive Voice Atlas</span>
            <h1 style="font-size: 2.1rem; font-weight: 800; margin: 0; color: #F8FAFC; letter-spacing: -0.02em;">
                Flag Explorer & Voice Atlas
            </h1>
            <p style="color: #94A3B8; font-size: 0.92rem; margin-top: 4px;">
                Explore all {len(all_catalog_entries)} world, Malaysian, and US state flags. Click any flag card to hear its country or state name spoken aloud!
            </p>
        </div>
    """, unsafe_allow_html=True)

    active_ed = "all"
    if st.session_state.edition == EDITION_MALAYSIA:
        active_ed = "malaysia"
    elif st.session_state.edition == EDITION_USA:
        active_ed = "usa"

    explorer_html = render_flag_explorer(
        entries=all_catalog_entries,
        is_kids=is_kids,
        active_edition=active_ed
    )
    components.html(explorer_html, height=880, scrolling=True)

else:
    # ==========================================
    # FLAG PUZZLE GAME PAGE
    # ==========================================
    country_data = catalog.get_by_code(st.session_state.current_code)
    if not country_data:
        st.error("Flag asset not found.")
        st.stop()

    country_name = country_data.get("name", "Unknown")
    flag_path = catalog.get_flag_path(country_data["code"])

    # Slice flag
    grid_cfg = piece_options_dict[st.session_state.num_pieces]
    rows = grid_cfg["rows"]
    cols = grid_cfg["cols"]
    total_pieces = rows * cols

    try:
        pieces_b64, full_flag_b64, aspect_ratio_str, aspect_ratio_val = FlagPuzzleSlicer.slice_flag(flag_path, rows, cols)
        scrambled_indices = FlagPuzzleSlicer.generate_scrambled_indices(total_pieces)
    except Exception as e:
        st.error(f"Error loading flag: {e}")
        st.stop()

    # Compute index for previous / next navigation
    active_pool = catalog.get_by_edition(st.session_state.edition, st.session_state.continent)
    pool_codes = [c['code'] for c in active_pool]
    if st.session_state.current_code in pool_codes:
        active_idx = pool_codes.index(st.session_state.current_code)
    else:
        active_idx = 0
    total_active = max(1, len(pool_codes))

    prev_idx = (active_idx - 1) % total_active
    next_idx = (active_idx + 1) % total_active
    prev_code = pool_codes[prev_idx]
    next_code = pool_codes[next_idx]

    if st.session_state.edition == EDITION_MALAYSIA:
        edition_badge = "🇲🇾 Malaysian States Edition"
    elif st.session_state.edition == EDITION_USA:
        edition_badge = "🇺🇸 US States Edition"
    else:
        edition_badge = "🌍 World Flags Edition"
    st.markdown(f"""
        <div style="text-align: center; margin-bottom: 2px;">
            <span class="edition-pill">{edition_badge}</span>
            <h1 style="font-size: clamp(1.35rem, 2.5vw, 1.85rem); font-weight: 800; margin: 0; color: #F8FAFC; letter-spacing: -0.02em;">
                {country_name}
            </h1>
            <p style="color: #94A3B8; font-size: clamp(0.74rem, 1.2vw, 0.84rem); margin: 0;">
                {country_data.get('capital', '')} • {st.session_state.num_pieces} Pieces • Drag & Drop to Solve
            </p>
        </div>
    """, unsafe_allow_html=True)

    # PUZZLE BOARD WITH DIRECTLY CENTERED SIDE ARROWS
    board_height = 560 if is_kids else 530
    board_html = render_puzzle_board(
        country=country_data,
        pieces_b64=pieces_b64,
        full_flag_b64=full_flag_b64,
        rows=rows,
        cols=cols,
        is_kids=is_kids,
        scrambled_indices=scrambled_indices,
        height=board_height,
        aspect_ratio=aspect_ratio_str,
        prev_code=prev_code,
        next_code=next_code
    )
    board_html_fresh = f"<!-- update_{st.session_state.current_code}_{st.session_state.scramble_seed}_{st.session_state.edition} -->\n" + board_html
    components.html(board_html_fresh, height=board_height, scrolling=False)

    # Invisible Navigation Bridge (enables instantaneous in-memory rerun without browser page reload)
    _c_prev, _c_next = st.columns(2)
    with _c_prev:
        if st.button("PREV_FLAG_BRIDGE", key="nav_prev_bridge"):
            set_active_flag(prev_code)
            st.rerun()
    with _c_next:
        if st.button("NEXT_FLAG_BRIDGE", key="nav_next_bridge"):
            set_active_flag(next_code)
            st.rerun()

    # For Adult Profile: Optional Details
    if not is_kids:
        with st.expander("📚 Regional Details", expanded=False):
            c1, c2, c3 = st.columns(3)
            c1.markdown(f"**🏛️ Capital City:** {country_data.get('capital', 'N/A')}")
            c2.markdown(f"**🌍 Region:** {country_data.get('continent', 'N/A')}")
            c3.markdown(f"**🏷️ Code:** `{country_data.get('code', '').upper()}`")
