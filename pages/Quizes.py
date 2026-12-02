import streamlit as st 
import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt
from ui import render_header, card
from taste import build_artist_space, DIMS
from genre_quiz import nearest_type, Questions




st.set_page_config(page_title="Spotifydle", page_icon="🎧", layout="wide")
render_header()

if "plays" not in st.session_state:
    st. warning("Load some data on the main page first")
    st.stop()

artists,_,_ = build_artist_space(st.session_state.plays)


if st.button("Welcome celebration"):
    st.balloons()

@st.dialog("🎵 Your Music Type!")
def show_results(point):
    name, info = nearest_type(point)
    st.subheader(f"{info['emoji']} {name}")
    st.write(info["text"])
    st.caption(f"Arousal {point[0]:.1f} · Valence {point[1]:.1f} · Depth {point[2]:.1f}")

st.title("What's your music type?")
with card("quiz"), st.form("quiz_form"):
    favs = st.multiselect("Pick up to 3 favourite artists", artists["artist"], max_selections=3)
    answers = [st.radio(q, list(options), index=None) for q, options in Questions]
    submitted = st.form_submit_button("Show my type!")

if submitted: 
    if not favs or None in answers:
        st.warning("Please answer the questions")
    else: 
        base = artists.loc[artists["artist"].isin(favs), DIMS].mean().to_numpy()
        nudge = np.sum([Questions[i][1][a] for i, a in enumerate(answers)], axis=0)
        point = np.clip(base + 0.5 * nudge, 1, 10)
        show_results(point)






@st.dialog("Celebrity Taste-alike")
def celebrity_window():
    st.write("This celebrity listens to the same music as you!")

if st.button("Reveal the Celebrity"):
    celebrity_window()