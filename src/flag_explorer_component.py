"""
src/flag_explorer_component.py
Interactive Flag Explorer & Audio Atlas component.
Allows users to browse all 130 flags (World & Malaysia), search in real-time,
and click any flag to hear its country name spoken aloud.
Fully responsive across iPad (5x3 layout), tablets, laptops, and mobile screens.
"""

import json
from typing import List, Dict

def render_flag_explorer(
    entries: List[Dict],
    is_kids: bool = True,
    active_edition: str = "all"
) -> str:
    """
    Renders the interactive Flag Explorer & Audio Atlas HTML/JS component.
    """
    entries_json = json.dumps(entries)
    is_kids_json = "true" if is_kids else "false"
    active_edition_json = json.dumps(active_edition)
    total_count = len(entries)
    my_count = len([e for e in entries if e.get("code", "").startswith("my_")])
    usa_count = len([e for e in entries if e.get("code", "").startswith("us_")])
    world_count = total_count - my_count - usa_count

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800;900&family=Plus+Jakarta+Sans:wght@500;600;700&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
        <style>
            :root {{
                --primary: { "#FBBF24" if is_kids else "#6366F1" };
                --accent: { "#F43F5E" if is_kids else "#38BDF8" };
                --success: #10B981;
                --bg-dark: #0B0F19;
                --bg-card: rgba(30, 41, 59, 0.75);
                --bg-card-hover: rgba(51, 65, 85, 0.85);
                --text-main: #F8FAFC;
                --text-sub: #94A3B8;
                --font-display: 'Outfit', sans-serif;
                --font-body: 'Plus Jakarta Sans', sans-serif;
                --font-mono: 'JetBrains Mono', monospace;
            }}

            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                user-select: none;
                -webkit-user-select: none;
                -webkit-tap-highlight-color: transparent;
            }}

            /* Custom Sleek Scrollbar */
            ::-webkit-scrollbar {{
                width: 8px;
                height: 8px;
            }}
            ::-webkit-scrollbar-track {{
                background: rgba(15, 23, 42, 0.6);
            }}
            ::-webkit-scrollbar-thumb {{
                background: rgba(251, 191, 36, 0.35);
                border-radius: 9999px;
            }}
            ::-webkit-scrollbar-thumb:hover {{
                background: rgba(251, 191, 36, 0.65);
            }}

            body {{
                background-color: transparent;
                font-family: var(--font-body);
                color: var(--text-main);
                padding: 4px 8px 60px 8px;
                overflow-x: hidden;
            }}

            /* Header HUD & Controls */
            .explorer-header {{
                width: 100%;
                max-width: 1320px;
                margin: 0 auto 12px auto;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }}

            /* Instruction & Speech Banner */
            .speech-banner {{
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
                border: 1.5px solid rgba(251, 191, 36, 0.4);
                border-radius: 14px;
                padding: 10px 16px;
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                justify-content: space-between;
                gap: 10px;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
            }}

            .banner-text {{
                display: flex;
                align-items: center;
                gap: 8px;
                font-size: 0.98rem;
                font-weight: 700;
                color: #F8FAFC;
            }}

            .banner-text span.icon {{
                font-size: 1.35rem;
                animation: gentle-bounce 1.5s infinite;
            }}

            @keyframes gentle-bounce {{
                0%, 100% {{ transform: translateY(0); }}
                50% {{ transform: translateY(-3px); }}
            }}

            .random-speak-btn {{
                background: linear-gradient(135deg, #F43F5E 0%, #FB7185 100%);
                color: #FFFFFF;
                font-family: var(--font-display);
                font-weight: 800;
                font-size: 0.88rem;
                border: none;
                border-radius: 9999px;
                padding: 6px 16px;
                cursor: pointer;
                display: inline-flex;
                align-items: center;
                gap: 6px;
                box-shadow: 0 4px 12px rgba(244, 63, 94, 0.35);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
                white-space: nowrap;
            }}

            .random-speak-btn:hover {{
                transform: translateY(-2px) scale(1.03);
                box-shadow: 0 6px 16px rgba(244, 63, 94, 0.55);
            }}

            .random-speak-btn:active {{
                transform: scale(0.97);
            }}

            /* Controls: Search, Edition Filters, Grid Density */
            .controls-row {{
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                justify-content: space-between;
                gap: 10px;
            }}

            .search-box {{
                position: relative;
                flex: 1 1 240px;
                max-width: 420px;
                min-width: 200px;
            }}

            .search-input {{
                width: 100%;
                background: rgba(15, 23, 42, 0.85);
                border: 2px solid rgba(255, 255, 255, 0.14);
                border-radius: 12px;
                padding: 8px 34px 8px 36px;
                color: #F8FAFC;
                font-family: var(--font-body);
                font-size: 0.92rem;
                font-weight: 600;
                outline: none;
                transition: border-color 0.2s ease, box-shadow 0.2s ease;
            }}

            .search-input:focus {{
                border-color: #FBBF24;
                box-shadow: 0 0 14px rgba(251, 191, 36, 0.35);
            }}

            .search-icon {{
                position: absolute;
                left: 12px;
                top: 50%;
                transform: translateY(-50%);
                font-size: 1rem;
                pointer-events: none;
                opacity: 0.7;
            }}

            .clear-search-btn {{
                position: absolute;
                right: 10px;
                top: 50%;
                transform: translateY(-50%);
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 0.95rem;
                cursor: pointer;
                display: none;
            }}

            .clear-search-btn:hover {{
                color: #F8FAFC;
            }}

            /* Filter Tabs and Density Selector Group */
            .filters-and-density {{
                display: flex;
                flex-wrap: wrap;
                gap: 10px;
                align-items: center;
            }}

            .filter-pills {{
                display: flex;
                flex-wrap: wrap;
                gap: 6px;
                align-items: center;
            }}

            .filter-pill {{
                background: rgba(30, 41, 59, 0.65);
                border: 1.5px solid rgba(255, 255, 255, 0.12);
                border-radius: 9999px;
                padding: 5px 12px;
                font-size: 0.84rem;
                font-weight: 700;
                color: #CBD5E1;
                cursor: pointer;
                transition: all 0.18s ease;
                display: inline-flex;
                align-items: center;
                gap: 5px;
            }}

            .filter-pill:hover {{
                background: rgba(51, 65, 85, 0.85);
                color: #FFFFFF;
                transform: translateY(-1px);
            }}

            .filter-pill.active {{
                background: #FBBF24;
                color: #0F172A;
                border-color: #FBBF24;
                box-shadow: 0 3px 12px rgba(251, 191, 36, 0.4);
            }}

            .count-badge {{
                font-size: 0.76rem;
                opacity: 0.85;
                font-family: var(--font-mono);
            }}

            /* Layout Density Switcher */
            .density-group {{
                display: inline-flex;
                align-items: center;
                gap: 3px;
                background: rgba(15, 23, 42, 0.7);
                padding: 3px 6px;
                border-radius: 9999px;
                border: 1px solid rgba(255, 255, 255, 0.12);
            }}

            .density-label {{
                font-size: 0.72rem;
                font-weight: 800;
                color: #94A3B8;
                margin-right: 2px;
                margin-left: 4px;
                font-family: var(--font-mono);
            }}

            .density-pill {{
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 0.78rem;
                font-weight: 700;
                padding: 4px 8px;
                border-radius: 9999px;
                cursor: pointer;
                transition: all 0.15s ease;
            }}

            .density-pill:hover {{
                color: #F8FAFC;
                background: rgba(255, 255, 255, 0.08);
            }}

            .density-pill.active {{
                background: rgba(251, 191, 36, 0.25);
                color: #FBBF24;
                border: 1px solid rgba(251, 191, 36, 0.5);
                font-weight: 800;
            }}

            /* ========================================================
               RESPONSIVE FLAGS GRID
               Optimized for iPad (5 x 3 layout), Tablets, & Phones
               ======================================================== */
            .flags-grid {{
                width: 100%;
                max-width: 1320px;
                margin: 0 auto;
                display: grid;
                grid-template-columns: repeat(5, minmax(0, 1fr));
                gap: 10px;
            }}

            /* Ultra-wide Displays (>= 1400px): 6 columns */
            @media (min-width: 1400px) {{
                .flags-grid:not([data-cols]) {{
                    grid-template-columns: repeat(6, minmax(0, 1fr));
                    gap: 12px;
                }}
                .flag-img-wrapper {{
                    height: 84px;
                }}
            }}

            /* iPad Landscape, Laptops, Standard Desktops (1024px - 1399px):
               EXACTLY 5 COLUMNS (5 x 3 density) */
            @media (min-width: 1024px) and (max-width: 1399px) {{
                .flags-grid:not([data-cols]) {{
                    grid-template-columns: repeat(5, minmax(0, 1fr));
                    gap: 10px;
                }}
                .flag-img-wrapper {{
                    height: 78px;
                }}
            }}

            /* iPad Portrait & 10" Tablets (720px - 1023px):
               EXACTLY 5 COLUMNS (5 x 3 density tailored for iPad portrait) */
            @media (min-width: 720px) and (max-width: 1023px) {{
                .flags-grid:not([data-cols]) {{
                    grid-template-columns: repeat(5, minmax(0, 1fr));
                    gap: 8px;
                }}
                .flag-card {{
                    padding: 8px 6px;
                }}
                .flag-img-wrapper {{
                    height: 70px;
                    margin-bottom: 6px;
                }}
                .flag-name {{
                    font-size: 0.86rem;
                }}
                .flag-sub {{
                    font-size: 0.70rem;
                    margin-bottom: 6px;
                }}
                .speak-action-btn, .puzzle-action-btn {{
                    font-size: 0.70rem;
                    padding: 4px 2px;
                }}
            }}

            /* Small Tablets & Large Phones in Landscape (500px - 719px): 3 columns */
            @media (min-width: 500px) and (max-width: 719px) {{
                .flags-grid:not([data-cols]) {{
                    grid-template-columns: repeat(3, minmax(0, 1fr));
                    gap: 10px;
                }}
                .flag-img-wrapper {{
                    height: 82px;
                }}
            }}

            /* Mobile Phones (< 500px): 2 columns */
            @media (max-width: 499px) {{
                .flags-grid:not([data-cols]) {{
                    grid-template-columns: repeat(2, minmax(0, 1fr));
                    gap: 8px;
                }}
                .flag-card {{
                    padding: 8px;
                }}
                .flag-img-wrapper {{
                    height: 72px;
                }}
                .flag-name {{
                    font-size: 0.88rem;
                }}
                .flag-sub {{
                    font-size: 0.72rem;
                }}
            }}

            /* User Forced Column Densities (Overrides Auto) */
            .flags-grid[data-cols="3"] {{
                grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            }}
            .flags-grid[data-cols="4"] {{
                grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
            }}
            .flags-grid[data-cols="5"] {{
                grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
            }}
            .flags-grid[data-cols="6"] {{
                grid-template-columns: repeat(6, minmax(0, 1fr)) !important;
            }}

            /* Flag Card */
            .flag-card {{
                background: var(--bg-card);
                border: 1.5px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
                padding: 10px 8px;
                display: flex;
                flex-direction: column;
                align-items: center;
                text-align: center;
                cursor: pointer;
                position: relative;
                overflow: hidden;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
                transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.18s ease, border-color 0.18s ease;
                min-width: 0;
            }}

            .flag-card:hover {{
                transform: translateY(-4px) scale(1.02);
                border-color: rgba(251, 191, 36, 0.55);
                box-shadow: 0 10px 24px rgba(0, 0, 0, 0.45), 0 0 16px rgba(251, 191, 36, 0.2);
                background: var(--bg-card-hover);
            }}

            .flag-card:active {{
                transform: scale(0.97);
            }}

            .flag-card.speaking {{
                border-color: #10B981 !important;
                box-shadow: 0 0 25px rgba(16, 185, 129, 0.6), 0 8px 25px rgba(0, 0, 0, 0.4) !important;
                animation: pulse-border 1s infinite alternate;
            }}

            @keyframes pulse-border {{
                0% {{ transform: translateY(-4px) scale(1.02); border-color: #10B981; }}
                100% {{ transform: translateY(-5px) scale(1.035); border-color: #38BDF8; }}
            }}

            /* Flag Image Container */
            .flag-img-wrapper {{
                width: 100%;
                height: 78px;
                background: rgba(15, 23, 42, 0.7);
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 4px;
                margin-bottom: 8px;
                overflow: hidden;
                position: relative;
            }}

            .flag-img {{
                max-width: 100%;
                max-height: 100%;
                object-fit: contain;
                border-radius: 3px;
                filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.45));
                transition: transform 0.2s ease;
            }}

            .flag-card:hover .flag-img {{
                transform: scale(1.04);
            }}

            /* Speaker Sound Indicator Overlay */
            .speaker-indicator {{
                position: absolute;
                top: 6px;
                right: 6px;
                background: rgba(15, 23, 42, 0.85);
                border: 1px solid rgba(251, 191, 36, 0.5);
                border-radius: 50%;
                width: 26px;
                height: 26px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 0.8rem;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4);
                transition: transform 0.15s ease, background 0.15s ease;
                z-index: 2;
            }}

            .flag-card:hover .speaker-indicator {{
                transform: scale(1.12);
                background: #FBBF24;
                color: #0F172A;
            }}

            /* Details */
            .flag-name {{
                font-family: var(--font-display);
                font-weight: 800;
                font-size: 0.92rem;
                color: #F8FAFC;
                margin-bottom: 2px;
                line-height: 1.2;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                width: 100%;
            }}

            .flag-sub {{
                font-size: 0.74rem;
                color: var(--text-sub);
                margin-bottom: 8px;
                line-height: 1.2;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
                width: 100%;
            }}

            /* Action Buttons inside Card */
            .card-actions {{
                width: 100%;
                display: flex;
                gap: 5px;
                margin-top: auto;
            }}

            .speak-action-btn {{
                flex: 1;
                background: rgba(251, 191, 36, 0.15);
                border: 1px solid rgba(251, 191, 36, 0.4);
                color: #FBBF24;
                font-family: var(--font-display);
                font-weight: 700;
                font-size: 0.74rem;
                border-radius: 7px;
                padding: 5px 3px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 3px;
                transition: background 0.15s ease, color 0.15s ease;
                touch-action: manipulation;
            }}

            .speak-action-btn:hover {{
                background: #FBBF24;
                color: #0F172A;
            }}

            .puzzle-action-btn {{
                flex: 1;
                background: rgba(56, 189, 248, 0.15);
                border: 1px solid rgba(56, 189, 248, 0.4);
                color: #38BDF8;
                font-family: var(--font-display);
                font-weight: 700;
                font-size: 0.74rem;
                border-radius: 7px;
                padding: 5px 3px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 3px;
                transition: background 0.15s ease, color 0.15s ease;
                touch-action: manipulation;
            }}

            .puzzle-action-btn:hover {{
                background: #38BDF8;
                color: #0F172A;
            }}

            /* Empty Search Results Message */
            .empty-state {{
                grid-column: 1 / -1;
                text-align: center;
                padding: 48px 16px;
                background: rgba(30, 41, 59, 0.5);
                border-radius: 16px;
                border: 1px dashed rgba(255, 255, 255, 0.15);
            }}

            .empty-state .icon {{
                font-size: 3rem;
                margin-bottom: 12px;
            }}

            .empty-state h3 {{
                font-size: 1.25rem;
                color: #F8FAFC;
                margin-bottom: 6px;
            }}

            .empty-state p {{
                color: #94A3B8;
                font-size: 0.9rem;
            }}
        </style>
    </head>
    <body>
        <div class="explorer-header">
            <!-- Speech Hint Banner -->
            <div class="speech-banner">
                <div class="banner-text">
                    <span class="icon">🔊</span>
                    <span>Tap any flag card to hear its country name pronounced!</span>
                </div>
                <button class="random-speak-btn" onclick="speakRandomFlag()">
                    <span>🎲</span> Hear Random Flag
                </button>
            </div>

            <!-- Controls: Search & Filters -->
            <div class="controls-row">
                <div class="search-box">
                    <span class="search-icon">🔍</span>
                    <input type="text" class="search-input" id="search-input" placeholder="Search country, state, or capital..." autocomplete="off">
                    <button class="clear-search-btn" id="clear-search" onclick="clearSearch()">✕</button>
                </div>

                <div class="filters-and-density">
                    <div class="filter-pills" id="filter-pills">
                        <button class="filter-pill active" data-filter="all" onclick="setFilter('all')">
                            <span>🌟 All Flags</span>
                            <span class="count-badge" id="count-all">{total_count}</span>
                        </button>
                        <button class="filter-pill" data-filter="world" onclick="setFilter('world')">
                            <span>🌍 World Flags</span>
                            <span class="count-badge" id="count-world">{world_count}</span>
                        </button>
                        <button class="filter-pill" data-filter="usa" onclick="setFilter('usa')">
                            <span>🇺🇸 US States</span>
                            <span class="count-badge" id="count-usa">{usa_count}</span>
                        </button>
                        <button class="filter-pill" data-filter="malaysia" onclick="setFilter('malaysia')">
                            <span>🇲🇾 Malaysian States</span>
                            <span class="count-badge" id="count-my">{my_count}</span>
                        </button>
                    </div>

                    <!-- Density View Switcher (iPad 5x3 friendly) -->
                    <div class="density-group" id="density-group">
                        <span class="density-label">Grid:</span>
                        <button class="density-pill active" data-density="auto" onclick="setGridDensity('auto')" title="Responsive 5×3 on iPad">
                            <span>⚡ Auto</span>
                        </button>
                        <button class="density-pill" data-density="5" onclick="setGridDensity('5')" title="5 Columns (iPad 5×3)">
                            <span>5 Cols</span>
                        </button>
                        <button class="density-pill" data-density="4" onclick="setGridDensity('4')" title="4 Columns (Spacious)">
                            <span>4 Cols</span>
                        </button>
                        <button class="density-pill" data-density="6" onclick="setGridDensity('6')" title="6 Columns (Compact)">
                            <span>6 Cols</span>
                        </button>
                    </div>
                </div>
            </div>
        </div>

        <!-- Cards Grid -->
        <div class="flags-grid" id="flags-grid">
            <!-- Cards rendered dynamically via JS -->
        </div>

        <script>
            const allEntries = {entries_json};
            const isKids = {is_kids_json};
            let currentFilter = {active_edition_json} || "all";
            let searchQuery = "";
            let speakingTimeout = null;

            // Audio Context for Chimes
            let audioCtx = null;
            function playChime(freq = 523.25) {{
                try {{
                    const AudioContext = window.AudioContext || window.webkitAudioContext;
                    if (!audioCtx) audioCtx = new AudioContext();
                    if (audioCtx.state === 'suspended') audioCtx.resume();
                    const osc = audioCtx.createOscillator();
                    const gain = audioCtx.createGain();
                    osc.type = 'sine';
                    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
                    gain.gain.setValueAtTime(0.08, audioCtx.currentTime);
                    gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.15);
                    osc.connect(gain);
                    gain.connect(audioCtx.destination);
                    osc.start();
                    osc.stop(audioCtx.currentTime + 0.15);
                }} catch (e) {{}}
            }}

            function speakCountryName(name, cardEl) {{
                playChime(659.25);
                if ('speechSynthesis' in window) {{
                    window.speechSynthesis.cancel();
                    const utterance = new SpeechSynthesisUtterance(name);
                    utterance.rate = isKids ? 0.88 : 1.0;
                    utterance.pitch = isKids ? 1.15 : 1.0;

                    if (cardEl) {{
                        document.querySelectorAll('.flag-card').forEach(c => c.classList.remove('speaking'));
                        cardEl.classList.add('speaking');
                        utterance.onend = () => cardEl.classList.remove('speaking');
                        utterance.onerror = () => cardEl.classList.remove('speaking');
                    }}

                    window.speechSynthesis.speak(utterance);
                }}
            }}

            function speakRandomFlag() {{
                const visibleCards = document.querySelectorAll('.flag-card');
                if (visibleCards.length === 0) return;
                const randomCard = visibleCards[Math.floor(Math.random() * visibleCards.length)];
                const name = randomCard.getAttribute('data-name');
                randomCard.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                speakCountryName(name, randomCard);
            }}

            function playPuzzle(code, edition, event) {{
                if (event) event.stopPropagation();
                playChime(783.99);

                try {{
                    if (window.parent && window.parent.document) {{
                        const url = new URL(window.parent.location.href);
                        url.searchParams.set('code', code);
                        url.searchParams.set('edition', edition);
                        url.searchParams.set('page', 'puzzle');
                        const script = window.parent.document.createElement('script');
                        script.textContent = "window.location.href = " + JSON.stringify(url.toString()) + ";";
                        window.parent.document.body.appendChild(script);
                        return;
                    }}
                }} catch (e) {{
                    console.warn("Parent navigation attempt:", e);
                }}

                // Fallback for direct window
                try {{
                    const url = new URL(window.location.href);
                    url.searchParams.set('code', code);
                    url.searchParams.set('edition', edition);
                    url.searchParams.set('page', 'puzzle');
                    window.location.href = url.toString();
                }} catch (e) {{}}
            }}

            function setGridDensity(density) {{
                const grid = document.getElementById('flags-grid');
                try {{
                    localStorage.setItem('vexillo_grid_density', density);
                }} catch(e) {{}}

                document.querySelectorAll('.density-pill').forEach(btn => {{
                    if (btn.getAttribute('data-density') === density) {{
                        btn.classList.add('active');
                    }} else {{
                        btn.classList.remove('active');
                    }}
                }});

                if (density === 'auto') {{
                    grid.removeAttribute('data-cols');
                }} else {{
                    grid.setAttribute('data-cols', density);
                }}
            }}

            function renderCards() {{
                const grid = document.getElementById('flags-grid');
                grid.innerHTML = '';

                const q = searchQuery.toLowerCase().trim();

                const filtered = allEntries.filter(entry => {{
                    // Filter check
                    if (currentFilter === 'malaysia' && !entry.code.startsWith('my_')) return false;
                    if (currentFilter === 'usa' && !entry.code.startsWith('us_')) return false;
                    if (currentFilter === 'world' && (entry.code.startsWith('my_') || entry.code.startsWith('us_'))) return false;

                    // Search check
                    if (q) {{
                        const name = (entry.name || '').toLowerCase();
                        const capital = (entry.capital || '').toLowerCase();
                        const continent = (entry.continent || '').toLowerCase();
                        const nickname = (entry.nickname || '').toLowerCase();
                        return name.includes(q) || capital.includes(q) || continent.includes(q) || nickname.includes(q);
                    }}
                    return true;
                }});

                if (filtered.length === 0) {{
                    grid.innerHTML = `
                        <div class="empty-state">
                            <div class="icon">🔍</div>
                            <h3>No flags found</h3>
                            <p>Try searching for a different country, US state, or clear your search.</p>
                        </div>
                    `;
                    return;
                }}

                filtered.forEach(entry => {{
                    const isMalaysia = entry.code.startsWith('my_');
                    const isUsa = entry.code.startsWith('us_');
                    const edition = isMalaysia ? 'malaysia' : (isUsa ? 'usa' : 'world');
                    const subtitle = entry.nickname ? `${{entry.capital}} • ${{entry.nickname}}` : `${{entry.capital ? entry.capital + ' • ' : ''}}${{entry.continent || (isMalaysia ? 'Malaysia' : (isUsa ? 'USA' : ''))}}`;

                    const card = document.createElement('div');
                    card.className = 'flag-card';
                    card.setAttribute('data-name', entry.name);
                    card.setAttribute('data-code', entry.code);

                    card.innerHTML = `
                        <div class="speaker-indicator" title="Say Name">🔊</div>
                        <div class="flag-img-wrapper">
                            <img class="flag-img" src="${{entry.flag_b64}}" alt="${{entry.name}}" loading="lazy">
                        </div>
                        <div class="flag-name">${{entry.name}}</div>
                        <div class="flag-sub">${{subtitle}}</div>
                        <div class="card-actions">
                            <button class="speak-action-btn" onclick="event.stopPropagation(); speakCountryName('${{entry.name}}', this.closest('.flag-card'))">
                                <span>🔊</span> Say
                            </button>
                            <button class="puzzle-action-btn" onclick="playPuzzle('${{entry.code}}', '${{edition}}', event)">
                                <span>🧩</span> Solve
                            </button>
                        </div>
                    `;

                    card.addEventListener('click', () => {{
                        speakCountryName(entry.name, card);
                    }});

                    grid.appendChild(card);
                }});
            }}

            function setFilter(filterType) {{
                currentFilter = filterType;
                document.querySelectorAll('.filter-pill').forEach(btn => {{
                    if (btn.getAttribute('data-filter') === filterType) {{
                        btn.classList.add('active');
                    }} else {{
                        btn.classList.remove('active');
                    }}
                }});
                renderCards();
            }}

            function clearSearch() {{
                const input = document.getElementById('search-input');
                input.value = '';
                searchQuery = '';
                document.getElementById('clear-search').style.display = 'none';
                renderCards();
            }}

            // Search input listener
            const searchInput = document.getElementById('search-input');
            searchInput.addEventListener('input', (e) => {{
                searchQuery = e.target.value;
                document.getElementById('clear-search').style.display = searchQuery ? 'block' : 'none';
                renderCards();
            }});

            // Initial render
            window.addEventListener('load', () => {{
                // Restore saved density or default to auto (5 columns on iPad)
                let savedDensity = 'auto';
                try {{
                    savedDensity = localStorage.getItem('vexillo_grid_density') || 'auto';
                }} catch(e) {{}}
                setGridDensity(savedDensity);

                // Update counts
                const myCount = allEntries.filter(e => e.code.startsWith('my_')).length;
                const usaCount = allEntries.filter(e => e.code.startsWith('us_')).length;
                const worldCount = allEntries.filter(e => !e.code.startsWith('my_') && !e.code.startsWith('us_')).length;
                document.getElementById('count-all').innerText = allEntries.length;
                document.getElementById('count-my').innerText = myCount;
                if (document.getElementById('count-usa')) document.getElementById('count-usa').innerText = usaCount;
                document.getElementById('count-world').innerText = worldCount;

                renderCards();
            }});
        </script>
    </body>
    </html>
    """
    return html
