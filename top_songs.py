import streamlit as st
from ui import card, render_header, style_fig
from visualization.plot_top_songs import plot_top_songs, prepare_songs, since_year, top_songs
"""still have to write plot_top_songs, creating this first bcs easier, can see what exactly has to be done. Does not work without otther doc."""
st.set_page_config(page_title="Top Songs", page_icon="🎶", layout="wide")
render_header()

if "plays" not in st.session_state:
    st.warning("Load some data on the home page first.")
    st.stop()

plays = prepare_songs(st.session_state.plays, plays_only=True) #does not count songs below 30 seconds of listening time
music = prepare_songs(st.session_state.df, plays_only=False) #everything user has listened to

if plays.empty:
    st.info("No songs found in this data.") #probably not needed, add bcs why not
    st.stop()

