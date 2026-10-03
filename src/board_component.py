"""
src/board_component.py
Interactive HTML5 / CSS / JavaScript puzzle board component for Streamlit.
Features:
- Never blocks the solved flag: the completed flag is 100% visible!
- Joyful "Dancing Flag" animation when solved (bouncy wave dance with glowing halo).
- Seamless tile merging on victory (borders vanish so the flag becomes whole).
- Drag-and-drop & touch drag support.
- Audio pronunciation via Web Speech API.
- Non-intrusive celebration banner placed beneath the dancing flag.
"""

import json

def render_puzzle_board(
    country: dict,
    pieces_b64: list,
    full_flag_b64: str,
    rows: int,
    cols: int,
    is_kids: bool,
    scrambled_indices: list,
    height: int = 700,
    aspect_ratio: str = "3 / 2",
    prev_code: str = "",
    next_code: str = "",
    *args,
    **kwargs
) -> str:
    """
    Renders the interactive flag puzzle HTML/JS canvas component.
    """
    total_pieces = rows * cols
    country_name = country.get("name", "Unknown")
    capital = country.get("capital", "N/A")
    continent = country.get("continent", "N/A")
    kid_story = country.get("kid_story", f"Explore the colorful flag of {country_name}!")

    pieces_json = json.dumps(pieces_b64)
    scrambled_json = json.dumps(scrambled_indices)
    country_name_json = json.dumps(country_name)
    is_kids_json = "true" if is_kids else "false"
    prev_code_json = json.dumps(prev_code)
    next_code_json = json.dumps(next_code)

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
                --text-main: #F8FAFC;
                --text-sub: { "#CBD5E1" if is_kids else "#94A3B8" };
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
                -webkit-touch-callout: none;
            }}

            html, body {{
                width: 100%;
                height: 100%;
                overflow: hidden;
                overscroll-behavior: none;
                -webkit-overflow-scrolling: touch;
            }}

            body {{
                background-color: transparent;
                font-family: var(--font-body);
                color: var(--text-main);
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: flex-start;
                padding: 2px 6px 8px 6px;
            }}

            /* ========================================================
               COMPACT TOOLBAR ABOVE PUZZLE
               (Target flag preview, pronunciation, and moves counter)
               ======================================================== */
            .puzzle-toolbar {{
                width: 100%;
                max-width: min(100%, 640px);
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 9999px;
                padding: 4px 14px 4px 5px;
                margin-bottom: 8px;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
                backdrop-filter: blur(8px);
                -webkit-backdrop-filter: blur(8px);
                box-sizing: border-box;
            }}

            /* Compact Target Flag Reference Preview - SLIGHTLY BIGGER AS REQUESTED */
            .target-flag-card {{
                display: inline-flex;
                align-items: center;
                gap: 8px;
                background: rgba(15, 23, 42, 0.8);
                border: 1.5px solid rgba(251, 191, 36, 0.5);
                border-radius: 9999px;
                padding: 3px 12px 3px 3px;
                cursor: pointer;
                transition: transform 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
                flex-shrink: 0;
                touch-action: manipulation;
            }}

            .target-flag-card:hover {{
                transform: translateY(-1px) scale(1.03);
                border-color: #FBBF24;
                box-shadow: 0 4px 14px rgba(251, 191, 36, 0.4);
            }}

            .target-flag-thumb {{
                width: 52px;
                height: 34px;
                object-fit: cover;
                background: rgba(0, 0, 0, 0.4);
                border-radius: 6px;
                border: 1.5px solid rgba(255, 255, 255, 0.35);
                display: block;
                flex-shrink: 0;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4);
            }}

            .target-flag-label {{
                font-family: var(--font-display);
                color: #FBBF24;
                font-weight: 800;
                font-size: 0.82rem;
                letter-spacing: 0.02em;
                white-space: nowrap;
                user-select: none;
            }}

            /* Audio Speech Button */
            .speech-btn {{
                background: linear-gradient(135deg, #F43F5E 0%, #FB7185 100%);
                color: #FFFFFF;
                font-family: var(--font-display);
                font-weight: 700;
                font-size: 0.82rem;
                border: none;
                border-radius: 9999px;
                padding: 5px 13px;
                cursor: pointer;
                display: inline-flex;
                align-items: center;
                gap: 5px;
                box-shadow: 0 3px 10px rgba(244, 63, 94, 0.35);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
                touch-action: manipulation;
                white-space: nowrap;
                flex-shrink: 0;
            }}

            .speech-btn:hover {{
                transform: translateY(-1px) scale(1.02);
                box-shadow: 0 5px 16px rgba(244, 63, 94, 0.55);
            }}

            .speech-btn:active {{
                transform: translateY(0) scale(0.97);
            }}

            .speech-btn.speaking {{
                animation: pulse-ring 1s infinite;
            }}

            @keyframes pulse-ring {{
                0% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.7); }}
                70% {{ box-shadow: 0 0 0 10px rgba(244, 63, 94, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0); }}
            }}

            /* Moves & Timer Pill */
            .hud-stats {{
                display: flex;
                align-items: center;
                gap: 6px;
                flex-shrink: 0;
            }}

            .moves-pill {{
                background: { "rgba(251, 191, 36, 0.15)" if is_kids else "rgba(99, 102, 241, 0.15)" };
                border: 1px solid { "rgba(251, 191, 36, 0.35)" if is_kids else "rgba(99, 102, 241, 0.3)" };
                color: { "#FBBF24" if is_kids else "#A5B4FC" };
                font-family: var(--font-mono);
                font-weight: 700;
                padding: 4px 10px;
                border-radius: 9999px;
                font-size: 0.76rem;
                display: flex;
                align-items: center;
                gap: 5px;
                white-space: nowrap;
            }}

            /* ========================================================
               MAIN PUZZLE ARENA & DANCING ANIMATIONS
               ======================================================== */
            .arena-row {{
                position: relative;
                width: 100%;
                max-width: min(100%, 760px);
                display: flex;
                align-items: center;
                justify-content: center;
                gap: clamp(8px, 2vw, 18px);
                margin: 2px 0 8px 0;
                box-sizing: border-box;
                padding: 0 2px;
            }}

            .nav-arrow-btn {{
                width: clamp(36px, 4.2vw, 44px);
                height: clamp(36px, 4.2vw, 44px);
                min-width: clamp(36px, 4.2vw, 44px);
                min-height: clamp(36px, 4.2vw, 44px);
                border-radius: 50%;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.98));
                border: 2px solid rgba(251, 191, 36, 0.6);
                color: #FBBF24;
                font-size: clamp(1.15rem, 1.6vw, 1.35rem);
                font-weight: 900;
                line-height: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5), 0 0 12px rgba(251, 191, 36, 0.25);
                transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, border-color 0.2s ease, background 0.2s ease;
                flex-shrink: 0;
                user-select: none;
                -webkit-user-select: none;
                touch-action: manipulation;
            }}

            .nav-arrow-btn:hover {{
                transform: scale(1.12);
                border-color: #FBBF24;
                background: linear-gradient(135deg, #1E293B, #334155);
                box-shadow: 0 10px 24px rgba(0, 0, 0, 0.6), 0 0 20px rgba(251, 191, 36, 0.65);
                color: #FFFFFF;
            }}

            .nav-arrow-btn:active {{
                transform: scale(0.92);
            }}

            .puzzle-arena {{
                position: relative;
                flex: 0 1 620px;
                width: 100%;
                max-width: 620px;
                aspect-ratio: {aspect_ratio};
                background: { "rgba(15, 23, 42, 0.7)" if is_kids else "#0F172A" };
                border: 2.5px solid { "rgba(251, 191, 36, 0.5)" if is_kids else "rgba(255, 255, 255, 0.12)" };
                border-radius: { "16px" if is_kids else "12px" };
                padding: clamp(3px, 0.8vw, 7px);
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
                display: grid;
                grid-template-rows: repeat({rows}, 1fr);
                grid-template-columns: repeat({cols}, 1fr);
                gap: clamp(3px, 0.8vw, 7px);
                overflow: hidden;
                touch-action: none;
                overscroll-behavior: none;
                box-sizing: border-box;
                flex-shrink: 1;
                transition: gap 0.35s ease, border-color 0.35s ease, box-shadow 0.35s ease, transform 0.4s ease;
            }}

            /* Seamless Flag upon Solve */
            .puzzle-arena.solved {{
                gap: 0px !important;
                padding: 0px !important;
                border: 4px solid #FBBF24 !important;
                box-shadow: 0 0 25px rgba(251, 191, 36, 0.7), 0 0 45px rgba(244, 63, 94, 0.4);
                transform: translateY(0px) rotate(0deg) scale(1);
                transition: transform 0.4s ease, gap 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
            }}

            /* 4-Second Dancing Animation (4 energetic iterations of 1.0s = exactly 4.0s) */
            .puzzle-arena.dancing {{
                animation: flag-dance 1.0s cubic-bezier(0.45, 0.05, 0.55, 0.95) 4, rainbow-glow 4s linear 1 forwards;
            }}

            @keyframes flag-dance {{
                0% {{
                    transform: translateY(0px) rotate(0deg) scale(1);
                }}
                25% {{
                    transform: translateY(-8px) rotate(-3deg) scale(1.03) skewX(-2deg);
                }}
                50% {{
                    transform: translateY(2px) rotate(2.5deg) scale(1.02) skewX(2deg);
                }}
                75% {{
                    transform: translateY(-9px) rotate(-2deg) scale(1.03) skewX(-1.5deg);
                }}
                100% {{
                    transform: translateY(0px) rotate(0deg) scale(1);
                }}
            }}

            @keyframes rainbow-glow {{
                0% {{ filter: drop-shadow(0 0 12px rgba(251, 191, 36, 0.7)); }}
                33% {{ filter: drop-shadow(0 0 16px rgba(244, 63, 94, 0.7)); }}
                66% {{ filter: drop-shadow(0 0 16px rgba(56, 189, 248, 0.7)); }}
                100% {{ filter: drop-shadow(0 0 12px rgba(251, 191, 36, 0.7)); }}
            }}

            /* Tiles inside Arena */
            .puzzle-tile {{
                position: relative;
                width: 100%;
                height: 100%;
                background-size: 100% 100% !important;
                background-position: center;
                background-repeat: no-repeat;
                border-radius: { "10px" if is_kids else "7px" };
                border: 2px solid rgba(255, 255, 255, 0.18);
                box-shadow: 0 3px 6px rgba(0, 0, 0, 0.3);
                cursor: grab;
                transition: transform 0.22s cubic-bezier(0.34, 1.3, 0.64, 1), border-color 0.2s ease, box-shadow 0.2s ease, opacity 0.18s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                touch-action: none;
                -webkit-user-drag: element;
                user-select: none;
                -webkit-user-select: none;
                will-change: transform, box-shadow;
            }}

            /* When solved, tile borders disappear so the flag seamlessly unites */
            .puzzle-arena.solved .puzzle-tile {{
                border: none !important;
                border-radius: 0px !important;
                box-shadow: none !important;
                cursor: default !important;
            }}

            .puzzle-tile:hover {{
                transform: scale(1.025);
                border-color: var(--accent);
                box-shadow: 0 6px 16px rgba(56, 189, 248, 0.35);
                z-index: 5;
            }}

            .puzzle-tile.dragging {{
                opacity: 0.65;
                filter: brightness(1.08);
                border: 2.5px dashed var(--accent) !important;
                cursor: grabbing;
                z-index: 40;
            }}

            .puzzle-tile.drag-over {{
                border-color: #38BDF8 !important;
                border-width: 3px !important;
                outline: 3px solid rgba(56, 189, 248, 0.6);
                transform: scale(1.06) !important;
                box-shadow: 0 10px 24px rgba(56, 189, 248, 0.55) !important;
                z-index: 25;
            }}

            .puzzle-tile.selected {{
                border-color: #38BDF8 !important;
                border-width: 3.5px !important;
                outline: 3px solid rgba(56, 189, 248, 0.5);
                transform: scale(1.03) translateY(-2px);
                box-shadow: 0 8px 20px rgba(56, 189, 248, 0.5);
                z-index: 10;
                animation: gentle-wobble 0.8s ease-in-out infinite alternate;
            }}

            @keyframes gentle-wobble {{
                0% {{ transform: scale(1.03) translateY(-2px) rotate(-0.5deg); }}
                100% {{ transform: scale(1.03) translateY(-2px) rotate(0.5deg); }}
            }}

            /* ========================================================
               CELEBRATION BANNER (Placed BELOW flag, does NOT block it)
               ======================================================== */
            .victory-banner {{
                width: 100%;
                max-width: 440px;
                background: linear-gradient(135deg, rgba(16, 185, 129, 0.25) 0%, rgba(30, 41, 59, 0.96) 100%);
                border: 2px solid #10B981;
                border-radius: 12px;
                padding: 6px 14px;
                margin-top: 6px;
                display: none;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                gap: 2px;
                text-align: center;
                box-shadow: 0 4px 16px rgba(16, 185, 129, 0.35);
                animation: pop-in 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
            }}

            .victory-banner.show {{
                display: flex;
            }}

            @keyframes pop-in {{
                0% {{ opacity: 0; transform: translateY(6px) scale(0.96); }}
                100% {{ opacity: 1; transform: translateY(0px) scale(1); }}
            }}

            .victory-title {{
                font-family: var(--font-display);
                color: #FBBF24;
                font-size: { "1.2rem" if is_kids else "1.1rem" };
                font-weight: 900;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 6px;
                letter-spacing: 0.01em;
            }}

            .victory-subtitle {{
                font-size: 0.88rem;
                color: #F8FAFC;
                font-weight: 700;
            }}

            /* Consistently Positioned Scramble / Reset Below Puzzle */
            .bottom-bar {{
                width: 100%;
                max-width: 480px;
                display: flex;
                align-items: center;
                justify-content: center;
                margin-top: 8px;
                gap: 10px;
            }}

            .scramble-btn {{
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%);
                color: #FBBF24;
                font-family: var(--font-display);
                font-weight: 700;
                font-size: 0.85rem;
                border: 1.5px solid rgba(251, 191, 36, 0.45);
                border-radius: 10px;
                padding: 6px 20px;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35), 0 0 10px rgba(251, 191, 36, 0.15);
                transition: transform 0.18s ease, background 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
                display: inline-flex;
                align-items: center;
                gap: 7px;
                touch-action: manipulation;
            }}

            .scramble-btn:hover {{
                transform: translateY(-2px);
                background: linear-gradient(135deg, #334155, #1E293B);
                border-color: #FBBF24;
                color: #FFFFFF;
                box-shadow: 0 6px 20px rgba(251, 191, 36, 0.4);
            }}

            .scramble-btn:active {{
                transform: translateY(0) scale(0.97);
            }}

            /* Target Flag Full Resolution Lightbox Modal */
            .flag-modal {{
                display: none;
                position: fixed;
                inset: 0;
                background: rgba(11, 17, 32, 0.85);
                backdrop-filter: blur(8px);
                -webkit-backdrop-filter: blur(8px);
                z-index: 200;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }}

            .flag-modal.show {{
                display: flex;
            }}

            .flag-modal-content {{
                background: linear-gradient(135deg, #1E293B, #0F172A);
                border: 2px solid #FBBF24;
                border-radius: 16px;
                padding: 16px;
                max-width: 440px;
                width: 100%;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7), 0 0 25px rgba(251, 191, 36, 0.35);
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 12px;
            }}

            .flag-modal-header {{
                width: 100%;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }}

            .flag-modal-title {{
                font-family: var(--font-display);
                font-weight: 800;
                font-size: 0.95rem;
                color: #FBBF24;
            }}

            .flag-modal-close {{
                background: rgba(255, 255, 255, 0.1);
                border: none;
                color: #CBD5E1;
                font-size: 1.1rem;
                width: 28px;
                height: 28px;
                border-radius: 50%;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: background 0.15s ease, color 0.15s ease;
            }}

            .flag-modal-close:hover {{
                background: #F43F5E;
                color: #FFFFFF;
            }}

            .flag-modal-img {{
                max-width: 100%;
                max-height: 240px;
                border-radius: 10px;
                border: 1.5px solid rgba(255, 255, 255, 0.2);
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
                object-fit: contain;
            }}

            /* Responsive rules for mobile & tablet */
            @media (max-width: 560px) {{
                .puzzle-toolbar, .arena-row, .puzzle-arena, .victory-banner, .bottom-bar {{
                    max-width: 100% !important;
                }}
                .puzzle-toolbar {{
                    border-radius: 14px;
                    padding: 4px 8px;
                    gap: 5px;
                }}
                .target-flag-card {{
                    padding: 2px 8px 2px 2px;
                    gap: 6px;
                }}
                .target-flag-thumb {{
                    width: 44px;
                    height: 29px;
                    border-radius: 5px;
                }}
                .target-flag-label {{
                    font-size: 0.72rem;
                }}
                .speech-btn {{
                    font-size: 0.74rem;
                    padding: 4px 8px;
                    gap: 4px;
                }}
                .moves-pill {{
                    font-size: 0.7rem;
                    padding: 3px 6px;
                    gap: 3px;
                }}
                .arena-row {{
                    gap: 6px;
                    padding: 0 1px;
                }}
                .nav-arrow-btn {{
                    width: 36px;
                    height: 36px;
                    min-width: 36px;
                    min-height: 36px;
                    font-size: 1.1rem;
                }}
                .puzzle-arena {{
                    width: min(calc(100% - 84px), 360px);
                    gap: 3px !important;
                    padding: 3px !important;
                    border-radius: 10px !important;
                }}
                .puzzle-tile {{
                    border-radius: 6px !important;
                    border-width: 1.5px !important;
                }}
            }}

            /* Canvas Confetti */
            #confetti-canvas {{
                position: fixed;
                inset: 0;
                pointer-events: none;
                z-index: 100;
            }}
        </style>
    </head>
    <body>
        <canvas id="confetti-canvas"></canvas>

        <!-- Compact Unified Toolbar above Puzzle -->
        <div class="puzzle-toolbar">
            <!-- Compact Target Flag Reference Preview -->
            <div class="target-flag-card" onclick="openFlagModal()" title="Target flag (Click for full view)">
                <img class="target-flag-thumb" src="{full_flag_b64}" alt="{country_name}">
                <span class="target-flag-label">Target flag</span>
            </div>

            <!-- Pronunciation Button -->
            <button class="speech-btn" id="say-name-btn" onclick="speakCountryName()" title="Hear name pronunciation">
                <span>🔊</span>
                <span>Say "{country_name}"</span>
            </button>

            <!-- Moves Counter & Timer -->
            <div class="hud-stats">
                <div class="moves-pill">
                    <span>🎯</span>
                    <span id="moves-label">Moves: 0</span>
                </div>
                { f'<div class="moves-pill"><span>⏱️</span><span id="timer-label">0:00</span></div>' if not is_kids else '' }
            </div>
        </div>

        <!-- Main Puzzle Arena with Vertically Centered Side Arrows -->
        <div class="arena-row">
            <button class="nav-arrow-btn prev-arrow" onclick="navigateFlag(-1)" title="Previous Flag (◀)" aria-label="Previous Flag">
                ◀
            </button>
            <div class="puzzle-arena" id="puzzle-arena">
                <!-- Tiles rendered dynamically via JS -->
            </div>
            <button class="nav-arrow-btn next-arrow" onclick="navigateFlag(1)" title="Next Flag (▶)" aria-label="Next Flag">
                ▶
            </button>
        </div>

        <!-- Joyful Celebration Banner (Short & random praise, placed below flag, does not cover it) -->
        <div class="victory-banner" id="victory-banner">
            <div class="victory-title" id="victory-title">
                <span id="victory-title-text">⭐ Good job!</span>
            </div>
            <div class="victory-subtitle" id="victory-subtitle">
                {country_name}!
            </div>
        </div>

        <!-- Consistently Positioned Scramble / Reset below the puzzle -->
        <div class="bottom-bar" id="bottom-bar">
            <button class="scramble-btn" onclick="scramblePuzzle()" title="Shuffle puzzle pieces">
                <span>🔀</span> Scramble / Reset
            </button>
        </div>

        <!-- Target Flag Full Resolution Lightbox Modal -->
        <div id="flag-modal" class="flag-modal" onclick="closeFlagModal()">
            <div class="flag-modal-content" onclick="event.stopPropagation()">
                <div class="flag-modal-header">
                    <span class="flag-modal-title">🏁 Target Flag: {country_name}</span>
                    <button class="flag-modal-close" onclick="closeFlagModal()" aria-label="Close">✕</button>
                </div>
                <img class="flag-modal-img" src="{full_flag_b64}" alt="{country_name}">
            </div>
        </div>

        <script>
            const pieces = {pieces_json};
            const originalScramble = {scrambled_json};
            const countryName = {country_name_json};
            const isKids = {is_kids_json};
            const totalPieces = {total_pieces};
            const prevCode = {prev_code_json};
            const nextCode = {next_code_json};

            function navigateFlag(dir) {{
                playChime(440, 'sine', 0.1);
                const targetCode = dir === -1 ? prevCode : nextCode;
                if (!targetCode) return;

                // Priority 1: Instantaneous Streamlit in-memory update (NO browser page reload)
                try {{
                    if (window.parent && window.parent.document) {{
                        const targetTag = dir === -1 ? 'PREV_FLAG_BRIDGE' : 'NEXT_FLAG_BRIDGE';
                        const btns = window.parent.document.querySelectorAll('button');
                        for (let b of btns) {{
                            if (b.innerText && b.innerText.includes(targetTag)) {{
                                b.click();
                                return;
                            }}
                        }}
                    }}
                }} catch (e) {{
                    console.warn("Parent bridge click error:", e);
                }}

                // Priority 2: Script injection fallback (if bridge button is not yet rendered)
                try {{
                    if (window.parent && window.parent.document) {{
                        const url = new URL(window.parent.location.href);
                        url.searchParams.set('code', targetCode);
                        url.searchParams.set('page', 'puzzle');
                        const script = window.parent.document.createElement('script');
                        script.textContent = "window.location.href = " + JSON.stringify(url.toString()) + ";";
                        window.parent.document.body.appendChild(script);
                        return;
                    }}
                }} catch (e) {{
                    console.warn("Parent script navigation attempt:", e);
                }}

                // Fallback for direct window
                try {{
                    const url = new URL(window.location.href);
                    url.searchParams.set('code', targetCode);
                    url.searchParams.set('page', 'puzzle');
                    window.location.href = url.toString();
                }} catch (e) {{}}
            }}

            // Keyboard navigation (Left / Right arrow keys)
            window.addEventListener('keydown', (e) => {{
                if (e.key === 'ArrowLeft') navigateFlag(-1);
                if (e.key === 'ArrowRight') navigateFlag(1);
            }});
            try {{
                if (window.parent) {{
                    window.parent.addEventListener('keydown', (e) => {{
                        if (e.key === 'ArrowLeft') navigateFlag(-1);
                        if (e.key === 'ArrowRight') navigateFlag(1);
                    }});
                }}
            }} catch (e) {{}}

            // Audio Context
            let audioCtx = null;
            function getAudioContext() {{
                if (!audioCtx) {{
                    const AudioContext = window.AudioContext || window.webkitAudioContext;
                    audioCtx = new AudioContext();
                }}
                if (audioCtx.state === 'suspended') {{
                    audioCtx.resume();
                }}
                return audioCtx;
            }}

            function playChime(freq, type = 'sine', duration = 0.15) {{
                try {{
                    const ctx = getAudioContext();
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = type;
                    osc.frequency.setValueAtTime(freq, ctx.currentTime);
                    gain.gain.setValueAtTime(0.12, ctx.currentTime);
                    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + duration);
                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start();
                    osc.stop(ctx.currentTime + duration);
                }} catch (e) {{}}
            }}

            function playVictoryFanfare() {{
                try {{
                    const notes = [523.25, 659.25, 783.99, 1046.50];
                    notes.forEach((freq, idx) => {{
                        setTimeout(() => {{
                            playChime(freq, 'triangle', 0.4);
                        }}, idx * 120);
                    }});
                }} catch (e) {{}}
            }}

            function speakCountryName() {{
                if ('speechSynthesis' in window) {{
                    window.speechSynthesis.cancel();
                    const utterance = new SpeechSynthesisUtterance(countryName);
                    utterance.rate = isKids ? 0.85 : 1.0;
                    utterance.pitch = isKids ? 1.15 : 1.0;
                    
                    const btn = document.getElementById('say-name-btn');
                    btn.classList.add('speaking');
                    utterance.onend = () => btn.classList.remove('speaking');
                    utterance.onerror = () => btn.classList.remove('speaking');
                    window.speechSynthesis.speak(utterance);
                }}
            }}

            const praises = [
                {{ text: "⭐ Good job!", voice: "Good job!" }},
                {{ text: "🎉 Great job!", voice: "Great job!" }},
                {{ text: "🌟 Awesome!", voice: "Awesome!" }},
                {{ text: "⭐ Super job!", voice: "Super job!" }},
                {{ text: "🎉 You did it!", voice: "You did it!" }},
                {{ text: "🌟 Well done!", voice: "Well done!" }},
                {{ text: "⭐ Fantastic!", voice: "Fantastic!" }},
                {{ text: "🎉 High five!", voice: "High five!" }},
                {{ text: "🌟 Super star!", voice: "Super star!" }},
                {{ text: "🎈 Woohoo!", voice: "Woohoo!" }},
                {{ text: "🏆 Brilliant!", voice: "Brilliant!" }},
                {{ text: "✨ Amazing!", voice: "Amazing!" }},
                {{ text: "⭐ Way to go!", voice: "Way to go!" }}
            ];

            function speakVictoryPraise(praiseVoice) {{
                if ('speechSynthesis' in window) {{
                    window.speechSynthesis.cancel();
                    const text = `${{praiseVoice}} ${{countryName}}!`;
                    const utterance = new SpeechSynthesisUtterance(text);
                    utterance.rate = isKids ? 0.92 : 1.0;
                    utterance.pitch = isKids ? 1.2 : 1.0;
                    window.speechSynthesis.speak(utterance);
                }}
            }}

            // State
            let currentBoard = [...originalScramble];
            let selectedTileSlot = null;
            let moves = 0;
            let isSolved = false;
            let isSwapping = false;
            let timerSeconds = 0;
            let timerInterval = null;
            let dragSourceSlot = null;
            let danceTimeout = null;

            function startTimer() {{
                if (timerInterval) clearInterval(timerInterval);
                if (isKids) return;
                timerInterval = setInterval(() => {{
                    if (!isSolved) {{
                        timerSeconds++;
                        const mins = Math.floor(timerSeconds / 60);
                        const secs = timerSeconds % 60;
                        const el = document.getElementById('timer-label');
                        if (el) el.innerText = `${{mins}}:${{secs < 10 ? '0' : ''}}${{secs}}`;
                    }}
                }}, 1000);
            }}

            function swapSlots(slotA, slotB, isTouchDrag = false, startTileRect = null) {{
                if (slotA === slotB || isSolved || isSwapping) return;

                const arena = document.getElementById('puzzle-arena');
                if (!arena) return;

                const tileA = arena.querySelector(`.puzzle-tile[data-slot="${{slotA}}"]`);
                const tileB = arena.querySelector(`.puzzle-tile[data-slot="${{slotB}}"]`);

                if (!tileA || !tileB) {{
                    const temp = currentBoard[slotA];
                    currentBoard[slotA] = currentBoard[slotB];
                    currentBoard[slotB] = temp;
                    renderBoard();
                    checkWinCondition(true);
                    return;
                }}

                isSwapping = true;
                playChime(587.33, 'sine', 0.15);
                moves++;
                const movesEl = document.getElementById('moves-label');
                if (movesEl) movesEl.innerText = `Moves: ${{moves}}`;
                selectedTileSlot = null;

                // Clear highlights
                tileA.classList.remove('dragging', 'drag-over', 'selected');
                tileB.classList.remove('dragging', 'drag-over', 'selected');

                tileA.style.pointerEvents = 'none';
                tileB.style.pointerEvents = 'none';
                tileA.style.zIndex = '35';
                tileB.style.zIndex = '25';

                const rectB = tileB.getBoundingClientRect();
                const animDuration = 240;
                const cubicCurve = 'cubic-bezier(0.34, 1.25, 0.64, 1)';

                if (isTouchDrag && startTileRect) {{
                    // Touch drag: tileA glides from current finger position into tileB's slot
                    const targetDxA = rectB.left - startTileRect.left;
                    const targetDyA = rectB.top - startTileRect.top;
                    const targetDxB = startTileRect.left - rectB.left;
                    const targetDyB = startTileRect.top - rectB.top;

                    tileA.style.transition = `transform ${{animDuration}}ms ${{cubicCurve}}, box-shadow ${{animDuration}}ms ease`;
                    tileB.style.transition = `transform ${{animDuration}}ms ${{cubicCurve}}, box-shadow ${{animDuration}}ms ease`;

                    tileA.style.transform = `translate(${{targetDxA}}px, ${{targetDyA}}px) scale(1)`;
                    tileB.style.transform = `translate(${{targetDxB}}px, ${{targetDyB}}px) scale(0.96)`;
                    tileA.style.boxShadow = '0 12px 28px rgba(56, 189, 248, 0.55)';
                    tileB.style.boxShadow = '0 6px 16px rgba(0, 0, 0, 0.35)';
                }} else {{
                    // Desktop drop, click swap, or tap swap: slide across each other
                    const rectA = tileA.getBoundingClientRect();
                    const dx = rectB.left - rectA.left;
                    const dy = rectB.top - rectA.top;

                    tileA.style.transition = `transform ${{animDuration}}ms ${{cubicCurve}}, box-shadow ${{animDuration}}ms ease`;
                    tileB.style.transition = `transform ${{animDuration}}ms ${{cubicCurve}}, box-shadow ${{animDuration}}ms ease`;

                    tileA.style.transform = `translate(${{dx}}px, ${{dy}}px) scale(1.05)`;
                    tileB.style.transform = `translate(${{-dx}}px, ${{-dy}}px) scale(0.95)`;
                    tileA.style.boxShadow = '0 12px 28px rgba(56, 189, 248, 0.55)';
                    tileB.style.boxShadow = '0 6px 16px rgba(0, 0, 0, 0.35)';
                }}

                setTimeout(() => {{
                    const temp = currentBoard[slotA];
                    currentBoard[slotA] = currentBoard[slotB];
                    currentBoard[slotB] = temp;
                    renderBoard();
                    isSwapping = false;
                    checkWinCondition(true);
                }}, animDuration);
            }}

            function getTileSlotFromCoords(x, y) {{
                const el = document.elementFromPoint(x, y);
                if (el) {{
                    const tile = el.closest('.puzzle-tile');
                    if (tile) {{
                        const s = parseInt(tile.getAttribute('data-slot'), 10);
                        if (!isNaN(s)) return s;
                    }}
                }}
                // Fallback: If dropped/hovered in gap between tiles or near boundary
                const arena = document.getElementById('puzzle-arena');
                if (!arena) return null;
                const rect = arena.getBoundingClientRect();
                if (x >= rect.left - 40 && x <= rect.right + 40 &&
                    y >= rect.top - 40 && y <= rect.bottom + 40) {{
                    const tiles = arena.querySelectorAll('.puzzle-tile');
                    let closestSlot = null;
                    let minDist = Infinity;
                    tiles.forEach(tile => {{
                        const tr = tile.getBoundingClientRect();
                        const cx = tr.left + tr.width / 2;
                        const cy = tr.top + tr.height / 2;
                        const d = Math.hypot(cx - x, cy - y);
                        if (d < minDist) {{
                            minDist = d;
                            closestSlot = parseInt(tile.getAttribute('data-slot'), 10);
                        }}
                    }});
                    return closestSlot;
                }}
                return null;
            }}

            function renderBoard() {{
                const arena = document.getElementById('puzzle-arena');
                const oldTiles = arena.querySelectorAll('.puzzle-tile');
                oldTiles.forEach(t => t.remove());

                // Arena dragover / drop catch-all (for desktop drops in gaps between tiles)
                if (arena && !arena.dataset.dropBound) {{
                    arena.dataset.dropBound = "true";
                    arena.addEventListener('dragover', (e) => {{
                        e.preventDefault();
                        if (e.dataTransfer) e.dataTransfer.dropEffect = 'move';
                    }});
                    arena.addEventListener('drop', (e) => {{
                        e.preventDefault();
                        if (dragSourceSlot === null || isSwapping) return;
                        const destSlot = getTileSlotFromCoords(e.clientX, e.clientY);
                        const fromSlot = dragSourceSlot;
                        dragSourceSlot = null;
                        if (destSlot !== null && destSlot !== fromSlot) {{
                            swapSlots(fromSlot, destSlot, false);
                        }}
                    }});
                }}

                for (let slot = 0; slot < currentBoard.length; slot++) {{
                    const pieceIndex = currentBoard[slot];
                    const tileEl = document.createElement('div');
                    tileEl.className = 'puzzle-tile';
                    tileEl.style.backgroundImage = `url("${{pieces[pieceIndex]}}")`;
                    tileEl.setAttribute('data-slot', slot);
                    tileEl.setAttribute('draggable', 'true');

                    // ============================================
                    // HTML5 Native Drag & Drop (Desktop mouse)
                    // ============================================
                    tileEl.addEventListener('dragstart', (e) => {{
                        if (isSolved || isSwapping) {{ e.preventDefault(); return; }}
                        dragSourceSlot = slot;
                        e.dataTransfer.effectAllowed = 'move';
                        e.dataTransfer.setData('text/plain', String(slot));
                        tileEl.classList.add('dragging');
                    }});

                    tileEl.addEventListener('dragend', () => {{
                        tileEl.classList.remove('dragging');
                        document.querySelectorAll('.puzzle-tile').forEach(t => t.classList.remove('drag-over'));
                        dragSourceSlot = null;
                    }});

                    tileEl.addEventListener('dragover', (e) => {{
                        e.preventDefault();
                        if (e.dataTransfer) e.dataTransfer.dropEffect = 'move';
                        if (!isSwapping) {{
                            tileEl.classList.add('drag-over');
                        }}
                    }});

                    tileEl.addEventListener('dragleave', () => {{
                        tileEl.classList.remove('drag-over');
                    }});

                    tileEl.addEventListener('drop', (e) => {{
                        e.preventDefault();
                        tileEl.classList.remove('drag-over');
                        if (isSwapping) return;
                        const raw = e.dataTransfer ? e.dataTransfer.getData('text/plain') : null;
                        const fromSlot = dragSourceSlot !== null ? dragSourceSlot : parseInt(raw, 10);
                        const toSlot = slot;
                        dragSourceSlot = null;
                        if (!isNaN(fromSlot) && fromSlot !== toSlot) {{
                            swapSlots(fromSlot, toSlot, false);
                        }}
                    }});

                    // ============================================
                    // Touch Drag & Drop (iPad / Mobile / Tablet)
                    // ============================================
                    let touchMoved = false;
                    let touchStartX = 0;
                    let touchStartY = 0;
                    let startTileRect = null;

                    tileEl.addEventListener('touchstart', (e) => {{
                        if (isSolved || isSwapping) return;
                        dragSourceSlot = slot;
                        touchMoved = false;
                        const touch = e.touches[0];
                        touchStartX = touch.clientX;
                        touchStartY = touch.clientY;
                        startTileRect = tileEl.getBoundingClientRect();
                        tileEl.classList.add('dragging');
                    }}, {{ passive: true }});

                    tileEl.addEventListener('touchmove', (e) => {{
                        if (dragSourceSlot === null || isSwapping) return;
                        const touch = e.touches[0];
                        const dx = touch.clientX - touchStartX;
                        const dy = touch.clientY - touchStartY;
                        const dist = Math.hypot(dx, dy);

                        // Strict iPad scroll prevention when moving a puzzle piece
                        if (dist > 6 || touchMoved) {{
                            touchMoved = true;
                            if (e.cancelable) e.preventDefault();
                            e.stopPropagation();

                            // Silky smooth physical drag: piece follows finger in real-time
                            tileEl.style.transition = 'none';
                            tileEl.style.transform = `translate(${{dx}}px, ${{dy}}px) scale(1.06)`;
                            tileEl.style.zIndex = '50';
                            tileEl.style.boxShadow = '0 14px 30px rgba(0,0,0,0.5), 0 0 18px rgba(56,189,248,0.6)';
                            tileEl.style.pointerEvents = 'none'; // Enables elementFromPoint to find target underneath
                        }}

                        // High-precision hover target highlight
                        const hoveredSlot = getTileSlotFromCoords(touch.clientX, touch.clientY);
                        document.querySelectorAll('.puzzle-tile').forEach((t) => {{
                            const s = parseInt(t.getAttribute('data-slot'), 10);
                            if (hoveredSlot !== null && s === hoveredSlot && s !== dragSourceSlot) {{
                                t.classList.add('drag-over');
                            }} else {{
                                t.classList.remove('drag-over');
                            }}
                        }});
                    }}, {{ passive: false }});

                    tileEl.addEventListener('touchend', (e) => {{
                        tileEl.style.pointerEvents = '';
                        document.querySelectorAll('.puzzle-tile').forEach(t => t.classList.remove('drag-over'));
                        if (dragSourceSlot === null || isSwapping) return;

                        if (touchMoved) {{
                            if (e.cancelable) e.preventDefault();
                            const touch = e.changedTouches[0];
                            const destSlot = getTileSlotFromCoords(touch.clientX, touch.clientY);
                            if (destSlot !== null && destSlot !== dragSourceSlot) {{
                                const fromSlot = dragSourceSlot;
                                dragSourceSlot = null;
                                swapSlots(fromSlot, destSlot, true, startTileRect);
                                return;
                            }} else {{
                                // Cancelled or dropped on same slot: smooth spring return to origin
                                tileEl.style.transition = 'transform 0.22s cubic-bezier(0.34, 1.3, 0.64, 1), box-shadow 0.22s ease';
                                tileEl.style.transform = 'translate(0px, 0px) scale(1)';
                                tileEl.style.boxShadow = '';
                                setTimeout(() => {{
                                    tileEl.classList.remove('dragging');
                                    tileEl.style.zIndex = '';
                                    tileEl.style.transition = '';
                                }}, 220);
                            }}
                        }} else {{
                            // Quick tap to select/swap
                            tileEl.classList.remove('dragging');
                            tileEl.style.transform = '';
                            tileEl.style.zIndex = '';
                            if (e.cancelable) e.preventDefault();
                            onTileClick(slot);
                        }}
                        dragSourceSlot = null;
                    }}, {{ passive: false }});

                    tileEl.addEventListener('touchcancel', () => {{
                        tileEl.style.pointerEvents = '';
                        tileEl.style.transition = 'transform 0.2s ease';
                        tileEl.style.transform = 'translate(0px, 0px) scale(1)';
                        tileEl.style.boxShadow = '';
                        setTimeout(() => {{
                            tileEl.classList.remove('dragging');
                            tileEl.style.zIndex = '';
                            tileEl.style.transition = '';
                        }}, 200);
                        document.querySelectorAll('.puzzle-tile').forEach(t => t.classList.remove('drag-over'));
                        dragSourceSlot = null;
                        touchMoved = false;
                    }});

                    // ============================================
                    // Click to swap fallback (Desktop mouse clicks)
                    // ============================================
                    tileEl.addEventListener('click', () => {{
                        if (!touchMoved) {{
                            onTileClick(slot);
                        }}
                    }});

                    arena.appendChild(tileEl);
                }}

                checkWinCondition(false);
            }}

            function onTileClick(slot) {{
                if (isSolved || isSwapping) return;

                if (selectedTileSlot === null) {{
                    selectedTileSlot = slot;
                    playChime(392, 'sine', 0.1);
                    updateTileSelection();
                }} else if (selectedTileSlot === slot) {{
                    selectedTileSlot = null;
                    playChime(329.6, 'sine', 0.08);
                    updateTileSelection();
                }} else {{
                    const fromSlot = selectedTileSlot;
                    selectedTileSlot = null;
                    updateTileSelection();
                    swapSlots(fromSlot, slot, false);
                }}
            }}

            function updateTileSelection() {{
                const tiles = document.querySelectorAll('.puzzle-tile');
                tiles.forEach((tile, slot) => {{
                    if (slot === selectedTileSlot) {{
                        tile.classList.add('selected');
                    }} else {{
                        tile.classList.remove('selected');
                    }}
                }});
            }}

            function checkWinCondition(triggerCelebration = true) {{
                let solved = true;
                for (let i = 0; i < currentBoard.length; i++) {{
                    if (currentBoard[i] !== i) {{
                        solved = false;
                        break;
                    }}
                }}

                if (solved && !isSolved) {{
                    isSolved = true;
                    if (timerInterval) clearInterval(timerInterval);
                    
                    // Trigger the Dancing Flag animation & show banner below without covering the flag!
                    const arena = document.getElementById('puzzle-arena');
                    arena.classList.add('solved');
                    arena.classList.add('dancing');

                    // Stop dancing after exactly 4 seconds
                    if (danceTimeout) clearTimeout(danceTimeout);
                    danceTimeout = setTimeout(() => {{
                        if (arena) arena.classList.remove('dancing');
                    }}, 4000);

                    // Pick random short praise variation to keep kids focused
                    const randomPraise = praises[Math.floor(Math.random() * praises.length)];
                    const titleTextEl = document.getElementById('victory-title-text');
                    if (titleTextEl) {{
                        titleTextEl.innerText = randomPraise.text;
                    }}
                    const subtitleEl = document.getElementById('victory-subtitle');
                    if (subtitleEl) {{
                        subtitleEl.innerText = `${{countryName}}!`;
                    }}

                    const victoryBanner = document.getElementById('victory-banner');
                    if (victoryBanner) victoryBanner.classList.add('show');
                    
                    if (triggerCelebration) {{
                        playVictoryFanfare();
                        speakVictoryPraise(randomPraise.voice);
                        launchConfetti();
                    }}
                }}
            }}

            function scramblePuzzle() {{
                if (isSwapping) return;
                isSolved = false;
                selectedTileSlot = null;
                moves = 0;
                timerSeconds = 0;
                document.getElementById('moves-label').innerText = 'Moves: 0';
                const timerEl = document.getElementById('timer-label');
                if (timerEl) timerEl.innerText = '0:00';
                
                if (danceTimeout) clearTimeout(danceTimeout);

                // Remove solved and dancing animations & hide victory banner
                const arena = document.getElementById('puzzle-arena');
                if (arena) {{
                    arena.classList.remove('solved');
                    arena.classList.remove('dancing');
                }}

                const victoryBanner = document.getElementById('victory-banner');
                if (victoryBanner) victoryBanner.classList.remove('show');
                const bottomBar = document.getElementById('bottom-bar');
                if (bottomBar) bottomBar.style.display = 'flex';

                let indices = [...Array(totalPieces).keys()];
                for (let i = indices.length - 1; i > 0; i--) {{
                    const j = Math.floor(Math.random() * (i + 1));
                    [indices[i], indices[j]] = [indices[j], indices[i]];
                }}
                if (indices.every((val, idx) => val === idx)) {{
                    [indices[0], indices[1]] = [indices[1], indices[0]];
                }}
                currentBoard = indices;

                renderBoard();
                startTimer();
            }}

            function openFlagModal() {{
                const modal = document.getElementById('flag-modal');
                if (modal) modal.classList.add('show');
            }}

            function closeFlagModal() {{
                const modal = document.getElementById('flag-modal');
                if (modal) modal.classList.remove('show');
            }}

            function togglePeek() {{
                openFlagModal();
            }}

            // Confetti
            function launchConfetti() {{
                const canvas = document.getElementById('confetti-canvas');
                const ctx = canvas.getContext('2d');
                canvas.width = window.innerWidth;
                canvas.height = window.innerHeight;

                const particles = [];
                const colors = ['#FBBF24', '#F43F5E', '#38BDF8', '#10B981', '#FFFFFF'];

                for (let i = 0; i < 80; i++) {{
                    particles.push({{
                        x: canvas.width / 2,
                        y: canvas.height / 2,
                        vx: (Math.random() - 0.5) * 16,
                        vy: (Math.random() - 0.7) * 18,
                        size: Math.random() * 8 + 6,
                        color: colors[Math.floor(Math.random() * colors.length)],
                        rotation: Math.random() * 360,
                        vRot: (Math.random() - 0.5) * 10
                    }});
                }}

                let frames = 0;
                function animate() {{
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    particles.forEach(p => {{
                        p.x += p.vx;
                        p.y += p.vy;
                        p.vy += 0.4;
                        p.rotation += p.vRot;

                        ctx.save();
                        ctx.translate(p.x, p.y);
                        ctx.rotate((p.rotation * Math.PI) / 180);
                        ctx.fillStyle = p.color;
                        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size);
                        ctx.restore();
                    }});

                    frames++;
                    if (frames < 110) {{
                        requestAnimationFrame(animate);
                    }} else {{
                        ctx.clearRect(0, 0, canvas.width, canvas.height);
                    }}
                }}
                animate();
            }}

            // Prevent scrolling on touchmove inside iframe during active piece drag
            window.addEventListener('touchmove', (e) => {{
                if (dragSourceSlot !== null && e.cancelable) {{
                    e.preventDefault();
                }}
            }}, {{ passive: false }});

            function syncIframeHeight() {{
                try {{
                    const bottomBar = document.getElementById('bottom-bar');
                    let neededHeight = 500;
                    if (bottomBar) {{
                        const rect = bottomBar.getBoundingClientRect();
                        neededHeight = Math.ceil(rect.bottom + window.scrollY + 12);
                    }} else {{
                        neededHeight = Math.max(document.body.scrollHeight, document.body.offsetHeight);
                    }}
                    if (window.parent && window.parent.document) {{
                        const iframes = window.parent.document.querySelectorAll('iframe[title="st.iframe"]');
                        iframes.forEach(iframe => {{
                            if (iframe.contentWindow === window) {{
                                iframe.style.setProperty('height', `${{neededHeight}}px`, 'important');
                                if (iframe.parentElement) {{
                                    iframe.parentElement.style.setProperty('height', `${{neededHeight}}px`, 'important');
                                }}
                            }}
                        }});
                    }}
                }} catch (e) {{}}
            }}

            window.addEventListener('resize', syncIframeHeight);
            if (window.ResizeObserver) {{
                const ro = new ResizeObserver(() => syncIframeHeight());
                ro.observe(document.body);
            }}

            window.addEventListener('load', () => {{
                renderBoard();
                startTimer();
                setTimeout(syncIframeHeight, 80);
                setTimeout(syncIframeHeight, 350);
                if (isKids) {{
                    setTimeout(() => {{ speakCountryName(); }}, 500);
                }}
            }});
        </script>
    </body>
    </html>
    """
    return html
