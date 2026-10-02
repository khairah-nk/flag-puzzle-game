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
            }}

            body {{
                background-color: transparent;
                font-family: var(--font-body);
                color: var(--text-main);
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: flex-start;
                padding: 4px 8px 16px 8px;
                overflow-x: hidden;
                overflow-y: auto;
            }}

            /* Top HUD Bar */
            .hud-bar {{
                width: 100%;
                max-width: 660px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 12px;
                margin-bottom: 8px;
            }}

            /* Audio Speech Button */
            .speech-btn {{
                background: linear-gradient(135deg, #F43F5E 0%, #FB7185 100%);
                color: #FFFFFF;
                font-family: var(--font-display);
                font-weight: 700;
                font-size: { "1.05rem" if is_kids else "0.92rem" };
                border: none;
                border-radius: 9999px;
                padding: { "9px 20px" if is_kids else "7px 16px" };
                cursor: pointer;
                display: inline-flex;
                align-items: center;
                gap: 8px;
                box-shadow: 0 4px 14px rgba(244, 63, 94, 0.4);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }}

            .speech-btn:hover {{
                transform: translateY(-2px) scale(1.03);
                box-shadow: 0 6px 20px rgba(244, 63, 94, 0.6);
            }}

            .speech-btn:active {{
                transform: translateY(0) scale(0.98);
            }}

            .speech-btn.speaking {{
                animation: pulse-ring 1s infinite;
            }}

            @keyframes pulse-ring {{
                0% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.7); }}
                70% {{ box-shadow: 0 0 0 12px rgba(244, 63, 94, 0); }}
                100% {{ box-shadow: 0 0 0 0 rgba(244, 63, 94, 0); }}
            }}

            /* Moves Pill */
            .moves-pill {{
                background: { "rgba(251, 191, 36, 0.15)" if is_kids else "rgba(99, 102, 241, 0.15)" };
                border: 1px solid { "rgba(251, 191, 36, 0.35)" if is_kids else "rgba(99, 102, 241, 0.3)" };
                color: { "#FBBF24" if is_kids else "#A5B4FC" };
                font-family: var(--font-mono);
                font-weight: 700;
                padding: 6px 14px;
                border-radius: 9999px;
                font-size: 0.9rem;
                display: flex;
                align-items: center;
                gap: 6px;
            }}

            /* Kids: Target Goal Flag & Story Container */
            .goal-showcase {{
                width: 100%;
                max-width: 660px;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%);
                border: 2px solid #FBBF24;
                border-radius: 16px;
                padding: 8px 12px;
                margin-bottom: 10px;
                display: flex;
                align-items: center;
                gap: 12px;
                box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3);
            }}

            .goal-flag-thumb {{
                width: 110px;
                height: 70px;
                object-fit: contain;
                background: rgba(0, 0, 0, 0.3);
                border-radius: 8px;
                border: 2px solid rgba(255, 255, 255, 0.3);
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.4);
                flex-shrink: 0;
            }}

            .goal-info {{
                flex: 1;
            }}

            .goal-tag {{
                font-family: var(--font-display);
                color: #FBBF24;
                font-weight: 800;
                font-size: 0.85rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin-bottom: 2px;
            }}

            .goal-story {{
                font-size: 0.92rem;
                line-height: 1.35;
                color: #F8FAFC;
                font-weight: 500;
            }}

            /* ========================================================
               MAIN PUZZLE ARENA & DANCING ANIMATIONS
               ======================================================== */
            .arena-row {{
                position: relative;
                width: 100%;
                max-width: 730px;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 16px;
                margin: 4px 0 8px 0;
            }}

            .nav-arrow-btn {{
                width: 54px;
                height: 54px;
                min-width: 54px;
                min-height: 54px;
                border-radius: 50%;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.98));
                border: 2.5px solid rgba(251, 191, 36, 0.6);
                color: #FBBF24;
                font-size: 1.6rem;
                font-weight: 900;
                line-height: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5), 0 0 16px rgba(251, 191, 36, 0.25);
                transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, border-color 0.2s ease, background 0.2s ease;
                flex-shrink: 0;
                user-select: none;
                -webkit-user-select: none;
            }}

            .nav-arrow-btn:hover {{
                transform: scale(1.16);
                border-color: #FBBF24;
                background: linear-gradient(135deg, #1E293B, #334155);
                box-shadow: 0 12px 28px rgba(0, 0, 0, 0.6), 0 0 25px rgba(251, 191, 36, 0.65);
                color: #FFFFFF;
            }}

            .nav-arrow-btn:active {{
                transform: scale(0.92);
            }}

            .puzzle-arena {{
                position: relative;
                width: 100%;
                max-width: 580px;
                aspect-ratio: {aspect_ratio};
                background: { "rgba(15, 23, 42, 0.7)" if is_kids else "#0F172A" };
                border: 3px solid { "rgba(251, 191, 36, 0.5)" if is_kids else "rgba(255, 255, 255, 0.12)" };
                border-radius: { "18px" if is_kids else "14px" };
                padding: { "8px" if is_kids else "8px" };
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
                display: grid;
                grid-template-rows: repeat({rows}, 1fr);
                grid-template-columns: repeat({cols}, 1fr);
                gap: { "8px" if is_kids else "6px" };
                overflow: hidden;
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
                border-radius: { "12px" if is_kids else "8px" };
                border: 2px solid rgba(255, 255, 255, 0.18);
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
                cursor: grab;
                transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.18s ease, box-shadow 0.18s ease, opacity 0.15s ease, border-radius 0.3s ease;
                display: flex;
                align-items: center;
                justify-content: center;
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
                box-shadow: 0 8px 20px rgba(56, 189, 248, 0.35);
                z-index: 5;
            }}

            .puzzle-tile.dragging {{
                opacity: 0.6;
                transform: scale(0.96) rotate(-2deg);
                border: 3px dashed var(--primary) !important;
                cursor: grabbing;
                z-index: 15;
            }}

            .puzzle-tile.drag-over {{
                border-color: #38BDF8 !important;
                border-width: 4px !important;
                outline: 3px solid rgba(56, 189, 248, 0.6);
                transform: scale(1.05);
                box-shadow: 0 10px 25px rgba(56, 189, 248, 0.5);
                z-index: 10;
            }}

            .puzzle-tile.selected {{
                border-color: #38BDF8 !important;
                border-width: 4px !important;
                outline: 3px solid rgba(56, 189, 248, 0.5);
                transform: scale(1.04) translateY(-3px);
                box-shadow: 0 10px 25px rgba(56, 189, 248, 0.5);
                z-index: 10;
                animation: gentle-wobble 0.8s ease-in-out infinite alternate;
            }}

            @keyframes gentle-wobble {{
                0% {{ transform: scale(1.04) translateY(-3px) rotate(-0.5deg); }}
                100% {{ transform: scale(1.04) translateY(-3px) rotate(0.5deg); }}
            }}

            /* ========================================================
               CELEBRATION BANNER (Placed BELOW flag, does NOT block it)
               ======================================================== */
            .victory-banner {{
                width: 100%;
                max-width: 580px;
                background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.98) 100%);
                border: 2px solid #10B981;
                border-radius: 14px;
                padding: 10px 16px;
                margin-top: 10px;
                display: none;
                flex-direction: column;
                align-items: center;
                gap: 6px;
                text-align: center;
                box-shadow: 0 8px 24px rgba(16, 185, 129, 0.3);
                animation: pop-in 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
            }}

            .victory-banner.show {{
                display: flex;
            }}

            @keyframes pop-in {{
                0% {{ opacity: 0; transform: translateY(12px) scale(0.95); }}
                100% {{ opacity: 1; transform: translateY(0px) scale(1); }}
            }}

            .victory-title {{
                font-family: var(--font-display);
                color: #FBBF24;
                font-size: { "1.35rem" if is_kids else "1.2rem" };
                font-weight: 900;
                display: flex;
                align-items: center;
                gap: 8px;
            }}

            .victory-subtitle {{
                font-size: 0.92rem;
                color: #F8FAFC;
                font-weight: 600;
            }}

            .victory-actions {{
                display: flex;
                gap: 10px;
                margin-top: 4px;
                flex-wrap: wrap;
                justify-content: center;
            }}

            .victory-btn {{
                background: #FFFFFF;
                color: #0F172A;
                font-family: var(--font-display);
                font-weight: 800;
                font-size: 0.9rem;
                padding: 7px 18px;
                border-radius: 9999px;
                border: none;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
                transition: transform 0.15s ease;
            }}

            .victory-btn:hover {{
                transform: translateY(-2px) scale(1.04);
            }}

            /* Bottom Normal Controls */
            .bottom-bar {{
                width: 100%;
                max-width: 660px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-top: 10px;
                gap: 12px;
            }}

            .action-btn {{
                background: rgba(255, 255, 255, 0.08);
                color: var(--text-main);
                font-family: var(--font-body);
                font-weight: 600;
                font-size: 0.88rem;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 8px;
                padding: 7px 14px;
                cursor: pointer;
                transition: all 0.2s ease;
                display: inline-flex;
                align-items: center;
                gap: 6px;
            }}

            .action-btn:hover {{
                background: rgba(255, 255, 255, 0.16);
            }}

            /* Adult Peek Box */
            .peek-container {{
                display: none;
                margin-top: 8px;
                text-align: center;
            }}

            .peek-container.visible {{
                display: block;
            }}

            .peek-flag-img {{
                max-width: 200px;
                border-radius: 8px;
                border: 2px solid rgba(255, 255, 255, 0.2);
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

        <!-- Top HUD -->
        <div class="hud-bar">
            <!-- Big Speech Button -->
            <button class="speech-btn" id="say-name-btn" onclick="speakCountryName()">
                <span>🔊</span>
                <span>Say "{country_name}"</span>
            </button>

            <!-- Moves & Timer -->
            <div style="display: flex; gap: 8px;">
                <div class="moves-pill">
                    <span>🎯</span>
                    <span id="moves-label">Moves: 0</span>
                </div>
                { f'<div class="moves-pill"><span>⏱️</span><span id="timer-label">0:00</span></div>' if not is_kids else '' }
            </div>
        </div>

        <!-- Kids: Permanently Visible Goal Flag & Whimsical Story -->
        { f'''
        <div class="goal-showcase">
            <img class="goal-flag-thumb" src="{full_flag_b64}" alt="{country_name}">
            <div class="goal-info">
                <div class="goal-tag">🎯 Goal: Match this flag!</div>
                <div class="goal-story">{kid_story}</div>
            </div>
        </div>
        ''' if is_kids else '' }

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

        <!-- Joyful Celebration Banner (Placed Below Flag, Flag is 100% visible!) -->
        <div class="victory-banner" id="victory-banner">
            <div class="victory-title">
                <span>⭐</span>
                <span>{ "LOOK! THE FLAG IS DANCING FOR YOU!" if is_kids else "PUZZLE SOLVED!" }</span>
                <span>⭐</span>
            </div>
            <div class="victory-subtitle">
                { f"You solved the flag of <b>{country_name}</b>! Great job!" if is_kids else f"Country: <b>{country_name}</b> | Capital: <b>{capital}</b>" }
            </div>
            <div class="victory-actions">
                <button class="victory-btn" onclick="speakCountryName()">
                    🔊 Say "{country_name}" Again
                </button>
                <button class="victory-btn" style="background: #F43F5E; color: white;" onclick="scramblePuzzle()">
                    🔄 Scramble & Play Again
                </button>
            </div>
        </div>

        <!-- Bottom Controls -->
        <div class="bottom-bar">
            <button class="action-btn" onclick="scramblePuzzle()">
                <span>🔀</span> Scramble / Reset
            </button>
            { '' if is_kids else f'''
            <button class="action-btn" onclick="togglePeek()">
                <span>👁️</span> <span id="peek-btn-text">Peek Target Flag</span>
            </button>
            ''' }
        </div>

        { '' if is_kids else f'''
        <div class="peek-container" id="peek-box">
            <img class="peek-flag-img" src="{full_flag_b64}" alt="{country_name}">
        </div>
        ''' }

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

            // State
            let currentBoard = [...originalScramble];
            let selectedTileSlot = null;
            let moves = 0;
            let isSolved = false;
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

            function swapSlots(slotA, slotB) {{
                if (slotA === slotB || isSolved) return;
                playChime(587.33, 'sine', 0.15);
                const temp = currentBoard[slotA];
                currentBoard[slotA] = currentBoard[slotB];
                currentBoard[slotB] = temp;
                selectedTileSlot = null;
                moves++;
                document.getElementById('moves-label').innerText = `Moves: ${{moves}}`;
                renderBoard();
                checkWinCondition(true);
            }}

            function renderBoard() {{
                const arena = document.getElementById('puzzle-arena');
                const oldTiles = arena.querySelectorAll('.puzzle-tile');
                oldTiles.forEach(t => t.remove());

                for (let slot = 0; slot < currentBoard.length; slot++) {{
                    const pieceIndex = currentBoard[slot];
                    const tileEl = document.createElement('div');
                    tileEl.className = 'puzzle-tile';
                    tileEl.style.backgroundImage = `url("${{pieces[pieceIndex]}}")`;
                    tileEl.setAttribute('data-slot', slot);
                    tileEl.setAttribute('draggable', 'true');

                    // Drag & Drop
                    tileEl.addEventListener('dragstart', (e) => {{
                        if (isSolved) {{ e.preventDefault(); return; }}
                        dragSourceSlot = slot;
                        e.dataTransfer.effectAllowed = 'move';
                        e.dataTransfer.setData('text/plain', slot);
                        tileEl.classList.add('dragging');
                    }});

                    tileEl.addEventListener('dragend', () => {{
                        tileEl.classList.remove('dragging');
                        document.querySelectorAll('.puzzle-tile').forEach(t => t.classList.remove('drag-over'));
                        dragSourceSlot = null;
                    }});

                    tileEl.addEventListener('dragover', (e) => {{
                        e.preventDefault();
                        e.dataTransfer.dropEffect = 'move';
                        tileEl.classList.add('drag-over');
                    }});

                    tileEl.addEventListener('dragleave', () => {{
                        tileEl.classList.remove('drag-over');
                    }});

                    tileEl.addEventListener('drop', (e) => {{
                        e.preventDefault();
                        tileEl.classList.remove('drag-over');
                        const fromSlot = dragSourceSlot !== null ? dragSourceSlot : parseInt(e.dataTransfer.getData('text/plain'));
                        const toSlot = slot;
                        if (!isNaN(fromSlot) && fromSlot !== toSlot) {{
                            swapSlots(fromSlot, toSlot);
                        }}
                    }});

                    // Touch Drag & Drop
                    let touchMoved = false;
                    tileEl.addEventListener('touchstart', (e) => {{
                        if (isSolved) return;
                        dragSourceSlot = slot;
                        touchMoved = false;
                        tileEl.classList.add('dragging');
                    }}, {{ passive: true }});

                    tileEl.addEventListener('touchmove', (e) => {{
                        touchMoved = true;
                    }}, {{ passive: true }});

                    tileEl.addEventListener('touchend', (e) => {{
                        tileEl.classList.remove('dragging');
                        if (dragSourceSlot === null) return;
                        
                        if (touchMoved) {{
                            const touch = e.changedTouches[0];
                            const targetElement = document.elementFromPoint(touch.clientX, touch.clientY);
                            if (targetElement) {{
                                const destTile = targetElement.closest('.puzzle-tile');
                                if (destTile) {{
                                    const destSlot = parseInt(destTile.getAttribute('data-slot'));
                                    if (!isNaN(destSlot) && destSlot !== dragSourceSlot) {{
                                        swapSlots(dragSourceSlot, destSlot);
                                        dragSourceSlot = null;
                                        return;
                                    }}
                                }}
                            }}
                        }}
                        
                        if (!touchMoved) {{
                            onTileClick(slot);
                        }}
                        dragSourceSlot = null;
                    }});

                    // Click to swap
                    tileEl.addEventListener('click', () => onTileClick(slot));

                    arena.appendChild(tileEl);
                }}

                checkWinCondition(false);
            }}

            function onTileClick(slot) {{
                if (isSolved) return;

                if (selectedTileSlot === null) {{
                    selectedTileSlot = slot;
                    playChime(392, 'sine', 0.1);
                    updateTileSelection();
                }} else if (selectedTileSlot === slot) {{
                    selectedTileSlot = null;
                    playChime(329.6, 'sine', 0.08);
                    updateTileSelection();
                }} else {{
                    swapSlots(selectedTileSlot, slot);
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

                    const victoryBanner = document.getElementById('victory-banner');
                    if (victoryBanner) victoryBanner.classList.add('show');
                    
                    if (triggerCelebration) {{
                        playVictoryFanfare();
                        speakCountryName();
                        launchConfetti();
                    }}
                }}
            }}

            function scramblePuzzle() {{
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

            function togglePeek() {{
                const box = document.getElementById('peek-box');
                const btn = document.getElementById('peek-btn-text');
                if (!box || !btn) return;
                if (box.classList.contains('visible')) {{
                    box.classList.remove('visible');
                    btn.innerText = 'Peek Target Flag';
                }} else {{
                    box.classList.add('visible');
                    btn.innerText = 'Hide Target Flag';
                }}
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

            window.addEventListener('load', () => {{
                renderBoard();
                startTimer();
                if (isKids) {{
                    setTimeout(() => {{ speakCountryName(); }}, 500);
                }}
            }});
        </script>
    </body>
    </html>
    """
    return html
