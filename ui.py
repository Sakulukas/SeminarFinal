
#ui.py is here to overwrite confi.toml when it comes to sessionstate changes such as the chrsitmas mode I introduce below
#there are also things here concerning little design stuff like the coffee widget --> can be viewed as an add-on where you can
#produce little easter eggs and other fun stuff

#the css tmeplates can be found online as there are many designs available and its rigorous work to do by hand 
import streamlit as st
import random
from pathlib import Path
import pandas as pd
from html import escape

Members = ["Niels", "Lukas", "Tobias"]
example_path = Path(__file__).parent / "examples"
#Members = ["Tobias"]

@st.cache_data
def load_songs(name:str) -> pd.DataFrame:
    df = pd.read_csv(example_path / f"{name}.csv", usecols=["master_metadata_track_name", "master_metadata_album_artist_name"],)
    return df.dropna()

def make_coffee_text() -> str:
    name = random.choice(Members)
    song = load_songs(name).sample(1).iloc[0]
    title = escape(song["master_metadata_track_name"])
    artist = escape(song["master_metadata_album_artist_name"])
    return f"Song tip by {name}: {title} -- {artist}"




AUTUMN = {
   "accent": "#6C5CE7",
    "text": "#2B2A4C",
}

XMAS = {
    "bg": "#307E41",
    "sidebar": "#6B212C",
    "sidebar_text": "#F5ECE6",
    "text": "#F5ECE6",
    "accent": "#6B212C",
    "accent_hover": "#8A2D3A",
}

#header changes: if doesn't work replace visibility with background-color: rgba(255, 255, 255, 0.0) !important -- have to change this 
#Christmas theme ("Alternative 2"), applied as CSS on top of config.toml ── this is done with a css template 
XMAS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&display=swap');
/* page + top bar */
.stApp,
header[data-testid="stHeader"] {
    background-color: #307E41 !important;
}
 
/* main text */
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp label,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stMetricLabel"] {
    color: #000000 !important;
}
 
/* sidebar: dark red background, light text */
[data-testid="stSidebar"] {
    background: #8A2D3A !important;
}
[data-testid="stSidebar"] * {
    color: #F5ECE6 !important;
}
 
/* buttons */
.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background-color: #8A2D3A !important;
    color: #FFFFFF !important;
    border: none !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #8A2D3A !important;
    color: #FFFFFF !important;
}
.stButton > button p { color: #FFFFFF !important; }
 
.stApp a { color: #8A2D3A !important; }


.stApp h1 {
    font-family: 'Mountains of Christmas', cursive !important;
    font-size: 3rem !important;
}
[class*="st-key-card_"] {
    border: 2px solid #E8B931 !important;          
    position: relative;
}
[class*="st-key-card_"]:: after {
    content: "🎄";
    position: absolute; top: 0.5rem; right:0.7rem;
    font-size: 1.1rem
}

.lights{position: fixed; top: 0.6rem; left: 0; right: 0;
    z-index: 1000000;
    display: flex; justify-content: space-around;
    pointer-events: none;            
    z-index: 998;
}
.lights i{
    width:10px; height: 14px; border-radius:50%;
    background:#E8B931; color: #E8B931;
    box-shadow: 0 0 8px 2px currentColor;
    animation: blink 1.6s infinite alternate;
}
.lights i:nth-child(3n+1){background: #A4243B; color: #A4243B; animation-delay: .5s; } 
.lights i:nth-child(3n+2){background: #E8E8E8; color: #E8E8E8; animation-delay: 1s; }
@keyframes blink { to {opacity: 0.3;} }
</style>
"""
 #explanation of some css stuff: i:nth-child makes it so that the lightbulbs have alternating colours without much code (+1 starting with the frist, 
 #+2 starting with the second etc.)
# Hover tooltip for the coffee emoji 
TOOLTIP_CSS = """
<style>
.coffee {
    position: relative;
    display: inline-block;
    font-size: 1.6rem;
    line-height: 1;
    cursor: default;
}
.coffee .tip {
    visibility: hidden;
    opacity: 0;
    position: absolute;
    top: 130%;
    right: 0;
    width: 230px;
    padding: 0.6rem 0.8rem;
    border-radius: 0.5rem;
    background: #3B2A20;
    color: #FBF5EC !important;
    font-size: 0.85rem;
    line-height: 1.4;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    transition: opacity 0.2s ease;
    z-index: 1000;
}
.coffee:hover .tip { visibility: visible; opacity: 1; }
</style>
"""
 #used for the windows in analysis, so anything that is registered as st.key-card gets this design
CARD_CSS = """
<style>
[class*="st-key-card_"] {
    border: 1px solid rgba(0, 0, 0, 0.06);
    border-radius: 16px;
    padding: 1.1rem 1.3rem;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
[class*="st-key-card_"]:hover {
    /*transform: translateY(-2px); */
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.10);
}
[data-testid="stMetricValue"] { font-size: 2rem; font-weight: 700; }
 
/* slightly bigger, bolder tabs */
.stTabs [data-baseweb="tab"] p { font-size: 1.05rem; font-weight: 600; }
</style>
"""

BASE_CSS = """
<style>
.stApp {
    background: linear-gradient(135deg, #F3E8FF 0%, #E0E7FF 50%, #DBEAFE 100%) fixed;
}
header[data-testid="stHeader"] {
    background: transparent;            
}
</style>
"""

LIGHTS_HTML = "<div class='lights'>" + "<i></i>" * 30 + "</div>"
 

def card(name: str):
    """A styled 'window'. Use as:  with card("top_artists"): ..."""
    return st.container(key=f"card_{name}")
 
 
def _init_state() -> None:
    if "xmas" not in st.session_state:
        st.session_state.xmas = False
 
 
def _sync_toggle() -> None:
    # Widget keys are wiped on page change, so it keeps the value in 'xmas' too
    st.session_state.xmas = st.session_state._xmas_toggle
    st.session_state.snow_burst = st.session_state.xmas

def is_xmas() -> bool:
    return st.session_state.get("xmas", False)

def render_header() -> None:
    _init_state()


    if "coffee_text" not in st.session_state:
        st.session_state.coffee_text = make_coffee_text()
 
    css = TOOLTIP_CSS + CARD_CSS + BASE_CSS + (XMAS_CSS if is_xmas() else "")
    st.markdown(css, unsafe_allow_html=True)

    if is_xmas():
        st.markdown(LIGHTS_HTML, unsafe_allow_html=True)

    if st.session_state.pop("snow_burst",False):
            st.snow()
 
    _, coffee_col, toggle_col = st.columns([10, 1, 2], vertical_alignment="center")
 
    with coffee_col:
        st.markdown(
            f'<div class="coffee">☕<span class="tip">{st.session_state.coffee_text}</span></div>',
            unsafe_allow_html=True,
        )
 
    with toggle_col:
        st.toggle(
            "🎄 Christmas",
            value=st.session_state.xmas,
            key="_xmas_toggle",
            on_change=_sync_toggle,
        )

def accent() -> str:
    return XMAS["accent"] if is_xmas() else AUTUMN["accent"]


def style_fig(fig):
    text = XMAS["text"] if is_xmas() else AUTUMN["text"]
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",   # transparent → shows the card behind it
        plot_bgcolor="rgba(0,0,0,0)",
        font_color=text,
        colorway=[accent(), "#E8B931", "#5B7B7A", "#9AA0A6"],  # colours for the lines/bars
    )
    return fig