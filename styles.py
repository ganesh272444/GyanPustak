RETRO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap');

:root {
    --neon-pink: #ff6ec7;
    --neon-cyan: #00fff7;
    --neon-yellow: #fff700;
    --neon-green: #39ff14;
    --dark-bg: #0a0a2e;
    --card-bg: #1a1a4e;
    --text: #e0e0ff;
}

.stApp {
    background: linear-gradient(135deg, #0a0a2e 0%, #1a0a3e 50%, #0a1a3e 100%);
    color: var(--text);
    font-family: 'VT323', monospace;
}

h1, h2, h3 {
    font-family: 'Press Start 2P', cursive !important;
    background: linear-gradient(90deg, var(--neon-pink), var(--neon-cyan), var(--neon-yellow));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: none;
    animation: glow-text 2s ease-in-out infinite alternate;
}

@keyframes glow-text {
    from { filter: brightness(1); }
    to { filter: brightness(1.3); }
}

div.stButton > button {
    font-family: 'VT323', monospace !important;
    font-size: 1.2rem !important;
    background: linear-gradient(145deg, #2a1a5e, #1a0a3e) !important;
    color: var(--neon-cyan) !important;
    border: 2px solid var(--neon-pink) !important;
    border-radius: 0px !important;
    padding: 0.5rem 2rem !important;
    box-shadow: 0 0 10px var(--neon-pink), inset 0 0 10px rgba(255,110,199,0.1) !important;
    transition: all 0.3s !important;
    text-transform: uppercase !important;
}

div.stButton > button:hover {
    box-shadow: 0 0 20px var(--neon-cyan), 0 0 40px var(--neon-cyan), inset 0 0 15px rgba(0,255,247,0.2) !important;
    color: var(--neon-yellow) !important;
    border-color: var(--neon-cyan) !important;
    transform: scale(1.02);
}

.retro-card {
    background: linear-gradient(145deg, #1a1a4e, #2a1a6e);
    border: 2px solid var(--neon-pink);
    border-radius: 0;
    padding: 1.5rem;
    margin: 0.8rem 0;
    box-shadow: 0 0 15px rgba(255,110,199,0.3), inset 0 0 30px rgba(0,0,0,0.5);
    position: relative;
    overflow: hidden;
}

.retro-card::before {
    content: '';
    position: absolute;
    top: 0; left: -100%;
    width: 100%; height: 2px;
    background: linear-gradient(90deg, transparent, var(--neon-cyan), transparent);
    animation: scan-line 3s linear infinite;
}

@keyframes scan-line {
    to { left: 100%; }
}

.retro-card h4 {
    font-family: 'Press Start 2P', cursive !important;
    font-size: 0.8rem !important;
    color: var(--neon-yellow) !important;
    -webkit-text-fill-color: var(--neon-yellow) !important;
    margin-bottom: 0.5rem;
}

.retro-card p {
    font-family: 'VT323', monospace !important;
    font-size: 1.2rem !important;
    color: var(--text) !important;
    margin: 0.2rem 0;
}

.retro-badge {
    display: inline-block;
    padding: 0.2rem 0.8rem;
    font-family: 'VT323', monospace;
    font-size: 1rem;
    border: 1px solid var(--neon-green);
    color: var(--neon-green);
    background: rgba(57,255,20,0.1);
    margin: 0.2rem;
}

.retro-badge-warn {
    border-color: var(--neon-yellow);
    color: var(--neon-yellow);
    background: rgba(255,247,0,0.1);
}

.retro-badge-danger {
    border-color: #ff3333;
    color: #ff3333;
    background: rgba(255,51,51,0.1);
}

.retro-header {
    text-align: center;
    padding: 1rem 0;
    border-bottom: 2px solid var(--neon-pink);
    margin-bottom: 2rem;
}

.retro-header h1 {
    font-size: 1.5rem !important;
}

.price-tag {
    font-family: 'Press Start 2P', cursive;
    font-size: 1rem;
    color: var(--neon-green);
    text-shadow: 0 0 10px var(--neon-green);
}

.stock-tag {
    font-family: 'VT323', monospace;
    font-size: 1.1rem;
    color: var(--neon-yellow);
}

div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0a2e, #1a0a3e, #0a0a2e) !important;
    border-right: 2px solid var(--neon-pink) !important;
}

div[data-testid="stSidebar"] .stRadio label {
    font-family: 'VT323', monospace !important;
    font-size: 1.3rem !important;
    color: var(--neon-cyan) !important;
}

.stSelectbox label, .stTextInput label, .stTextArea label, .stDateInput label, .stNumberInput label {
    font-family: 'VT323', monospace !important;
    font-size: 1.2rem !important;
    color: var(--neon-pink) !important;
}

input, textarea, select {
    font-family: 'VT323', monospace !important;
    background: #0a0a2e !important;
    color: var(--neon-cyan) !important;
    border: 1px solid var(--neon-pink) !important;
}

.stDataFrame {
    border: 2px solid var(--neon-pink) !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1a1a4e, #2a1a6e);
    border: 1px solid var(--neon-cyan);
    padding: 1rem;
    box-shadow: 0 0 10px rgba(0,255,247,0.2);
}

div[data-testid="stMetric"] label {
    font-family: 'VT323', monospace !important;
    color: var(--neon-pink) !important;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    font-family: 'Press Start 2P', cursive !important;
    color: var(--neon-green) !important;
}

::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #0a0a2e; }
::-webkit-scrollbar-thumb { background: var(--neon-pink); }
::-webkit-scrollbar-thumb:hover { background: var(--neon-cyan); }

.crt-overlay {
    pointer-events: none;
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: repeating-linear-gradient(
        0deg, rgba(0,0,0,0.05) 0px,
        rgba(0,0,0,0.05) 1px,
        transparent 1px, transparent 3px
    );
    z-index: 9999;
}
</style>
<div class="crt-overlay"></div>
"""

def render_card(title, content_html):
    return f'<div class="retro-card"><h4>{title}</h4>{content_html}</div>'

def render_badge(text, variant=""):
    cls = "retro-badge"
    if variant == "warn":
        cls = "retro-badge retro-badge-warn"
    elif variant == "danger":
        cls = "retro-badge retro-badge-danger"
    return f'<span class="{cls}">{text}</span>'