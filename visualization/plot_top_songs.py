import math
from contextlib import nullcontext

import pandas as pd 
import plotly.express as px
import streamlit as st

from visualization.analysis_data import ARTIST, TZ

TRACK = "master_metadata_track_name"


def prepare_songs(frame, plays_only=True):
    """only keeps songs that are counted as plays, 
    keeps title of songs and creates a copy s.t. original dataset not affected."""
    data = frame[["ts", TRACK, ARTIST, "sec_played"]].copy() 
    times = pd.to_datetime(data["ts"], errors="coerce")
    if times.dt.tz is None:  # cleaned input uses swiss time
        times = times.dt.tz_localize(TZ, ambiguous="NaT", nonexistent="NaT")
    else:
        times = times.dt.tz_convert(TZ)
    data["ts"] = times
    data["sec_played"] = pd.to_numeric(data["sec_played"], errors="coerce")
    data = data.dropna(subset=["ts", TRACK, ARTIST, "sec_played"])
    data = data.loc[data["sec_played"].map(math.isfinite)]
    cutoff = data["sec_played"].ge(30) if plays_only else data["sec_played"].gt(0)
    return data.loc[cutoff].sort_values("ts").reset_index(drop=True)


def since_year(data, year):
    """All plays from 1 January of `year` until the end of the data."""
    return data.loc[data["ts"].dt.year >= int(year)].copy()


def _shorten(text, max_len=32):
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def top_songs(data, n=10):
    """The n most played songs. A song = title + artist, so two songs with the same title stay apart."""
    songs = (
        data.groupby([TRACK, ARTIST])
        .agg(plays=("ts", "size"), minutes=("sec_played", lambda s: s.sum() / 60))
        .reset_index()
        .sort_values(["plays", "minutes"], ascending=False)  # most plays first, ties: more minutes
        .head(n)
        .reset_index(drop=True)
    )
    songs["label"] = [f"{i}. {_shorten(t)} – {_shorten(a, 24)}"  # the rank also keeps labels unique
                      for i, (t, a) in enumerate(zip(songs[TRACK], songs[ARTIST]), start=1)]
    return songs


def plot_top_songs(songs):
    """Horizontal bar chart in the same style as plot_top_artists. Expects the table from top_songs()."""
    chart = songs.iloc[::-1]  # Plotly draws the first row at the bottom, so reverse to put #1 on top
    fig = px.bar(
        chart,
        x="plays",
        y="label",
        color="label",
        color_discrete_sequence=px.colors.qualitative.Plotly,
        orientation="h",
        title="Your Top 10 Songs",
        labels={"plays": "Number of plays", "label": "Song"},
        custom_data=[TRACK, ARTIST, "minutes"],
        template="plotly_white",
    )
    fig.update_layout(
        height=450,
        bargap=0.55,
        showlegend=False,
        font=dict(family="Arial", size=13, color="#333333"),
        margin=dict(l=20, r=30, t=60, b=50),
        yaxis=dict(categoryorder="array", categoryarray=list(chart["label"]), title=None, automargin=True),
        xaxis=dict(title="Number of plays", gridcolor="#EEEEEE", zeroline=False),
    )
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="%{customdata[0]}<br>by %{customdata[1]}<br>"
                      "%{x} plays · %{customdata[2]:.0f} minutes<extra></extra>",
    )
    fig.update_xaxes(showline=True, linecolor="#333333", linewidth=1, ticks="outside")
    fig.update_yaxes(showline=True, linecolor="#333333", linewidth=1, ticks="outside")
    return fig

def render_top_songs(df_plays, df_music=None, style_figure=None, card_factory=None):
    """Top songs (with a "since year" selection) and the total listening time, as cards on the Analysis page."""
    style = style_figure or (lambda fig: fig)
    card = card_factory or (lambda name: nullcontext())

    plays = prepare_songs(df_plays, plays_only=True)  #does not count songs below 30 seconds of listening time
    music = prepare_songs(df_music if df_music is not None else df_plays, plays_only=False)  #everything user has listened to

    if not music.empty:
            with card("total_time"):
                minutes = music["sec_played"].sum() / 60
                st.subheader("Your total listening time")
                st.metric("Minutes listened", f"{minutes:,.0f}")
                st.caption(f"You've listened to {minutes / 60:,.0f} hours, or {minutes / 1440:,.1f} days of music, "
                           f"from {music['ts'].min():%d %b %Y} to {music['ts'].max():%d %b %Y}. ")
                
    with card("top_songs"):
        st.subheader("Top Songs")
        if plays.empty:
            st.info("No songs found in this dataset.")  #no st.stop() here: it would also stop the rest of the Analysis page
        else:
            years = sorted(plays["ts"].dt.year.unique().tolist())
            if st.session_state.get("top_songs_since") not in [None, *years]:  #new upload with other years
                del st.session_state["top_songs_since"]
            year = st.selectbox("Period", years, format_func=lambda y: f"Since {y}", key="top_songs_since")

            data = since_year(plays, year)
            fig = plot_top_songs(top_songs(data))
            fig.update_layout(width=None, autosize=True)
            st.plotly_chart(style(fig), width="stretch", theme=None, key="top_songs_chart")
            st.caption(f"Ranked by number of plays, "
                       f"from {data['ts'].min():%d %b %Y} to {data['ts'].max():%d %b %Y}.")

    