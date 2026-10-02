# Design System: Color Profile & Typography Specification
## Project: Vexillo (Flag Puzzle Game)
**Theme:** Cyber-Vexillology / Modern Slate Glassmorphism  
**Target:** High-contrast, vibrant, distraction-free gaming interface  

---

## 1. Design Philosophy
Flags are naturally colorful, bold, and distinct. To ensure the game board pops and remains visually stunning without visual clutter, the UI is built on a **Deep Slate Dark Theme** with **curated neon/pastel accents**, **frosted glass surfaces**, and **crisp geometric typography**.

---

## 2. Color Palette & Token Specification

### 2.1 Core Surfaces & Canvas (Dark Theme Default)
| Token Name | HEX | HSL | Usage |
| :--- | :--- | :--- | :--- |
| `--surface-canvas` | `#0B0F19` | `hsl(222, 38%, 7%)` | Primary background behind all elements |
| `--surface-card` | `#111827` | `hsl(222, 47%, 11%)` | Panels, game HUD container, modal backgrounds |
| `--surface-glass` | `rgba(17, 24, 39, 0.75)` | `hsla(222, 47%, 11%, 0.75)` | Frosted glass cards with `backdrop-filter: blur(16px)` |
| `--surface-tile` | `#1E293B` | `hsl(217, 33%, 17%)` | Puzzle tile backings and placeholder slots |
| `--border-subtle` | `rgba(255, 255, 255, 0.08)` | - | Neutral container borders and divider lines |
| `--border-active` | `rgba(99, 102, 241, 0.5)` | - | Focused inputs, active board borders |

### 2.2 Brand & Interactive Gradients
| Token Name | Value | Purpose |
| :--- | :--- | :--- |
| `--brand-primary` | `#6366F1` (`hsl(239, 84%, 67%)`) | Primary CTAs, active tab indicators, key actions |
| `--brand-glow` | `#38BDF8` (`hsl(199, 89%, 60%)`) | Neon cyan highlight for selected puzzle tiles |
| `--gradient-brand` | `linear-gradient(135deg, #6366F1 0%, #38BDF8 100%)` | Game headers, victory badges, primary buttons |
| `--gradient-surface` | `linear-gradient(180deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.8) 100%)` | Card gradients |

### 2.3 Semantic Feedback Colors
| State | HEX | HSL | Application |
| :--- | :--- | :--- | :--- |
| **Success / Matched** | `#10B981` | `hsl(158, 64%, 40%)` | Correct tile placement, victory badge, high score |
| **Warning / Hint** | `#F59E0B` | `hsl(38, 92%, 50%)` | Hints remaining, timer running low (< 15s) |
| **Danger / Mismatch** | `#EF4444` | `hsl(0, 84%, 60%)` | Wrong guess, reset confirmation, timer expired |
| **Info / Accent** | `#8B5CF6` | `hsl(258, 90%, 66%)` | Geographical stats, continent badges |

### 2.4 Text & Typography Colors
| Token Name | HEX | Purpose | Contrast Ratio vs `#0B0F19` |
| :--- | :--- | :--- | :--- |
| `--text-primary` | `#F8FAFC` | Main headings, title, active tile indices | 17.5:1 (AAA Pass) |
| `--text-secondary` | `#94A3B8` | Subtitles, instructions, secondary metrics | 8.2:1 (AAA Pass) |
| `--text-muted` | `#64748B` | Footers, disabled states, tile placeholder numbers | 4.8:1 (AA Pass) |
| `--text-accent` | `#38BDF8` | Dynamic counters, highlighted country names | 10.4:1 (AAA Pass) |

### 2.5 🧒 Toddlers & Kids Profile Palette (Playful & High Contrast)
When the user selects the **Toddlers & Kids** age profile, the interface shifts into a warm, cheerful, and encouraging visual style:

| Token Name | HEX | Purpose |
| :--- | :--- | :--- |
| `--kids-canvas` | `#13192B` | Warm midnight blue backdrop |
| `--kids-card` | `rgba(30, 41, 59, 0.85)` | Soft bubbly container cards with `border-radius: 20px` |
| `--kids-sunshine` | `#FBBF24` | Cheerful yellow for stars, reward badges, and praise |
| `--kids-bubblegum`| `#F43F5E` | Coral/Pink for the **"🔊 Say Country Name"** speaker button |
| `--kids-mint` | `#34D399` | Mint green for correct matches and celebration badges |
| `--kids-sky` | `#38BDF8` | Vibrant sky blue for tile selections |

---

## 3. Typography System

We use Google Fonts loaded dynamically into Streamlit for zero-friction cross-platform rendering.

### 3.1 Font Families
1. **Display & Headings:** `Outfit`, sans-serif
   - *Characteristics:* Geometric, friendly curves, bold presence. Ideal for titles, game logos, and victory dialogs.
2. **Body & Controls:** `Plus Jakarta Sans` or `Inter`, sans-serif
   - *Characteristics:* Ultra-clean neo-grotesque, optimized for UI microcopy, button labels, and dropdowns.
3. **Numbers, Timers & Coordinates:** `JetBrains Mono` or `Space Mono`, monospace
   - *Characteristics:* Tabular figures with uniform width, preventing jitter when timers and move counters tick.

### 3.2 Font Scale & Hierarchy
```css
/* Typography Scale */
--font-display-2xl : 2.5rem;   /* 40px - Hero Titles / Game Logo */
--font-display-xl  : 2.0rem;   /* 32px - Section Headings & Victory Banners */
--font-title-lg    : 1.5rem;   /* 24px - Puzzle Mode & Card Headers */
--font-title-md    : 1.25rem;  /* 20px - Sub-headers & Metric Values */
--font-body        : 1.0rem;   /* 16px - Standard UI text, options, inputs */
--font-caption     : 0.875rem; /* 14px - Tooltips, badges, stats labels */
--font-mono-digits : 1.125rem; /* 18px - Tabular Mono for Stopwatches & Moves */
```

### 3.3 Weights & Letter Spacing
- **Titles (Display):** Weight `700` (Bold) or `800` (ExtraBold), Letter-spacing `-0.02em`
- **Buttons & Tags:** Weight `600` (SemiBold), Letter-spacing `0.01em` (Uppercase options `0.05em`)
- **Body:** Weight `400` (Regular) / `500` (Medium), Line-height `1.6`
- **Numeric HUD:** Weight `700` (Bold), Letter-spacing `0.04em`

---

## 4. UI Component Styling Guidelines

### 4.1 Puzzle Tile States
```css
/* Idle Tile */
.puzzle-tile {
    border-radius: 8px;
    border: 2px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
    cursor: pointer;
}

/* Hover Tile */
.puzzle-tile:hover {
    transform: translateY(-2px) scale(1.02);
    border-color: rgba(99, 102, 241, 0.8);
    box-shadow: 0 8px 20px rgba(99, 102, 241, 0.25);
}

/* Selected Tile (Ready for Swap) */
.puzzle-tile-selected {
    outline: 3px solid #38BDF8;
    outline-offset: 2px;
    animation: pulse-glow 1.5s infinite alternate;
}

/* Correctly Positioned Tile (Subtle Confirmation Glow) */
.puzzle-tile-correct {
    border-color: #10B981 !important;
}
```

### 4.2 Streamlit Configuration Profile (`.streamlit/config.toml`)
```toml
[theme]
primaryColor = "#6366F1"
backgroundColor = "#0B0F19"
secondaryBackgroundColor = "#111827"
textColor = "#F8FAFC"
font = "sans serif"

[server]
headless = true
enableCORS = false
```

### 4.3 Keyframe Micro-animations
- **Pulse Glow:** Subtle breathing cyan ring on selected tile.
- **Victory Bounce:** Gentle scale bounce on puzzle completion.
- **Shake Error:** Quick horizontal shake for invalid moves.
