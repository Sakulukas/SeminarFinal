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
    st.info("No songs found in this dataset.") #probably not needed, add bcs why not
    st.stop()

with card("top_songs"):
    st.subheader("Top Songs")
    years = sorted(plays["ts"].dt.year.unique().tolist())
    if st.session_state.get("top_songs_since") not in [None, *years]:  # new upload with other years
        del st.session_state["top_songs_since"]
    year = st.selectbox("Period", years, format_func=lambda y: f"Since {y}", key="top_songs_since")

    data = since_year(plays, year)
    fig = plot_top_songs(top_songs(data))
    fig.update_layout(width=None, autosize=True)
    st.plotly_chart(style_fig(fig), width="stretch", theme=None, key="top_songs_chart")
    st.caption(f"Ranked by number of plays, "
               f"from {data['ts'].min():%d %b %Y} to {data['ts'].max():%d %b %Y}.")

with card("total_time"):
    minutes = music["sec_played"].sum() / 60
    st.subheader("Your total listening time")
    st.metric("Minutes listened", f"{minutes:,.0f}")
    st.caption(f"You've listened to {minutes / 60:,.0f} hours, or {minutes / 1440:,.1f} days of music, "
               f"from {music['ts'].min():%d %b %Y} to {music['ts'].max():%d %b %Y}. ")