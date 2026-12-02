#this file is a copy of artist space because I need the functions of that file to import elsewhere
#and page functions can sometimes be messy to export

import numpy as np
from urllib.parse import quote
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from ui import card, render_header
import streamlit as st 
from genres import genre_of_tag, pick_artists, ARTIST
from api_call import get_artist_info, get_similar_artists
from name_matching import minutes_by_variant, minutes_listened
#the goal of this page is the creation of a 3d space that is similar to a probability density cloud (see electron3d.py on github repo). Each song gets a rating in the
#three categories and will then get a vector attached that. the coordinates of your songs will show you trends in your song choices as well as 
#show you songs thta are similar to it. This will be done by estimating the euklidian distance between songs 

st.set_page_config(page_title="Artist Space", page_icon= "🌌", layout="wide")
render_header()

Scores = {
    "Metal":                    (9, 3, 6),
    "Punk & Emo":               (9, 4, 4),
    "Rock":                     (7, 6, 5),
    "Indie & Alternative":      (5, 5, 6),
    "K-Pop & J-Pop":            (7, 8, 3),
    "Pop":                      (6, 8, 3),
    "Hip-Hop & Rap":            (7, 5, 5),
    "R&B & Soul":               (4, 6, 6),
    "Funk & Disco":             (7, 9, 3),
    "Jazz":                     (4, 6, 8),
    "Blues":                    (4, 3, 7),
    "Classical":                (3, 5, 9),
    "Soundtrack & Musical":     (5, 6, 7),
    "Folk & Singer-Songwriter": (3, 5, 8),
    "Country":                  (5, 6, 4),
    "Latin":                    (7, 8, 3),
    "Reggae & Dancehall":       (5, 8, 4),
    "Afrobeats & Amapiano":     (6, 8, 3),
    "House":                    (7, 7, 3),
    "Techno & Trance":          (8, 6, 4),
    "Drum & Bass and Dubstep":  (9, 5, 3),
    "Electronic (other)":       (7, 6, 4),
    "Ambient & Lo-fi":          (2, 5, 6),
    "Schlager & Volksmusik":    (6, 9, 1),
    "Christian & Gospel":       (5, 8, 6),
} #made using consensus online as we don't listen to all these genres so might be a bit biased but hard to be unbiased 

DIMS =["arousal", "valence", "depth"] #three dimensions that every song can be categorized in as per Greenberg et al. 2016


def artist_point(tags):
    genres = [genre_of_tag(t) for t in tags]
    known = [Scores[g] for g in genres if g in Scores]
    if not known:
        return None
    return tuple(round(sum(v)/ len(known), 1) for v in zip(*known) )

@st.cache_data(show_spinner="Loading your data")
def build_artist_space(plays):
    chosen, covered = pick_artists(plays)
    minutes = plays.groupby(ARTIST)["sec_played"].sum()/60

    rows = []
    for artist in chosen:
        point = artist_point(get_artist_info(artist))
        if point is not None:
            a, v, d = point
            rows.append({"artist": artist, "arousal": a, "valence": v, "depth": d,
                         "minutes": round(minutes[artist])
                         })

    df = pd.DataFrame(rows)

    if df.empty:
        return df, covered, len(chosen)
    
    rng = np.random.default_rng(0)

    for dim in DIMS:
        df[dim] = (df[dim] + rng.normal(0, 0.2, len(df))).clip(1, 10).round(2) #this is here so that artist don't sit untop of each other when they are similar
    return df, covered, len(chosen)


if "plays" not in st.session_state:
    st.warning("Load some data on the main page first")
    st.stop()

artists, covered, n_looked_up = build_artist_space(st.session_state.plays)
if artists.empty:
    st.info("No genre found in the lookup")
    st.stop()

st.caption(f"{len(artists)} of your top {n_looked_up} artists"
           f"({covered: .0%} of your listening time). Artists without genre tag are left out.")







#this is the ssimiong finder using 
def find_similar(df: pd.DataFrame, artist: str, k: int = 5) -> pd.DataFrame:
    """The k artists closest to `artist` in 3D space (Euclidean distance)."""
    target = df.loc[df["artist"] == artist, DIMS].to_numpy()        # shape (1, 3)
    distances = np.linalg.norm(df[DIMS].to_numpy() - target, axis=1)
    return (
        df.assign(distance=distances.round(2))
        .query("artist != @artist")                                 # not itself
        .nsmallest(k, "distance")
    )


st.title("Your Artist Space")
st.caption("Find artists similar to each other")

controls_col, plot_col = st.columns([1, 3]) #create columns
 
with controls_col, card("controls"):
    selected = st.selectbox("Pick an artist", artists["artist"])
    k = st.slider("How many similar artists?", 1, 10, 5)
    #show_cloud = st.toggle("Show density cloud") #this is a later idea that I haven't done the function to yet 

similar = find_similar(artists, selected, k)
selected_row = artists[artists["artist"] == selected]


#this is the skeleton where every function is defined, but now these functions have to be created in a figure on streamlit

fig = go.Figure()

fig.add_trace(go.Scatter3d(
    x=artists["arousal"], y=artists["valence"], z=artists["depth"],
    mode="markers",
    marker=dict(size=4, color="#9AA0A6", opacity=0.5),
    text=artists["artist"],
    hovertemplate="%{text}<br>Arousal %{x} · Valence %{y} · Depth %{z}<extra></extra>",
    name="All artists",
)) #adds songs to the figure and the hovertemplate command will show song name and artist when you hover over a dot

fig.add_trace(go.Scatter3d(
    x=similar["arousal"], y=similar["valence"], z=similar["depth"],
    mode="markers",
    marker=dict(size=7, color="#ea5a4f"),
    text=similar["artist"],
    hovertemplate="%{text}<extra>similar</extra>",
    name="Similar",
)) #this will show the songs deemed similar according to the euclidian distance

fig.add_trace(go.Scatter3d(
    x=selected_row["arousal"], y=selected_row["valence"], z=selected_row["depth"],
    mode="markers",
    marker=dict(size=11, color="#E8B931", symbol="diamond"),
    text=selected_row["artist"],
    hovertemplate="%{text}<extra>selected</extra>",
    name="Selected",
)) #this will show the selected song and will make it differ from the others (colour etc.)

axis = dict(range=[1, 10]) #range of DIM is 1 to 10
fig.update_layout(
    scene=dict(
        xaxis=dict(title="Arousal", **axis), #these rows name the different axes 
        yaxis=dict(title="Valence", **axis),
        zaxis=dict(title="Depth", **axis),
    ),
    height=650,
    margin=dict(l=0, r=0, t=0, b=0),
    paper_bgcolor="rgba(0,0,0,0)",   #this makes it transparent so that my theme can overwrite it 
    legend=dict(orientation="h", y=1.02),
)

#the following lines make it so that it follows the same scheme as the other pages on the website
with plot_col, card("plot"):
    st.plotly_chart(fig, use_container_width=True) 
 
with card("similar_table"):
    st.subheader(f"Artists similar to {selected}")
    st.dataframe(similar[["artist", "minutes", "distance", *DIMS]], hide_index=True)


# Discover: artists similar to one of yours that are (almost) new to you
# ─────────────────────────────────────────────
NEW_MAX_MINUTES = 50 #"new to you" = less than this many minutes in your history
N_NEW = 3            #how many new artists to show


def discover_new_artists(artist, minutes_per_artist, n=N_NEW, max_minutes=NEW_MAX_MINUTES):
    """The n most similar artists on Last.fm that you listened to for less than max_minutes."""
    known = minutes_by_variant(minutes_per_artist) #Last.fm and Spotify may write names differently
    rows = []
    for candidate in get_similar_artists(artist): #Last.fm returns the most similar first
        mins = minutes_listened(candidate["name"], known)
        if mins >= max_minutes:
            continue #you already know this artist
        point = artist_point(get_artist_info(candidate["name"]))
        if point is None:
            continue #no genre tags, so it cannot be placed in the space
        a, v, d = point
        rows.append({"artist": candidate["name"], "match": candidate["match"], "minutes": round(mins),
                     "arousal": a, "valence": v, "depth": d, 
                     "url": "https://open.spotify.com/search/" + quote(candidate["name"])})
        if len(rows) == n:
            break
    new = pd.DataFrame(rows)
    if not new.empty: #small shift, so new artists with the same genres do not hide behind the selected one
        rng = np.random.default_rng(1)
        for dim in DIMS:
            new[dim] = (new[dim] + rng.normal(0, 0.3, len(new))).clip(1, 10).round(2)
    return new


st.divider()
st.title("Discover new artists")
st.caption(f"Pick one of your artists to see the {N_NEW} most similar artists"
           f"you don't yet know, based on what other people listen to.")

minutes_per_artist = st.session_state.plays.groupby(ARTIST)["sec_played"].sum() / 60 #all your artists, not only the top ones

discover_controls, discover_plot = st.columns([1, 3])
with discover_controls, card("discover_controls"):
    seed = st.selectbox("Start from", artists["artist"], key="discover_seed")

with st.spinner("Asking Last.fm for similar artists..."):
    new_artists = discover_new_artists(seed, minutes_per_artist)

if new_artists.empty:
    st.info(f"Last.fm has no similar artists for {seed} that are new to you and have genre tags.")
else:
    seed_row = artists[artists["artist"] == seed]
    fig_new = go.Figure()
    fig_new.add_trace(go.Scatter3d(
        x=artists["arousal"], y=artists["valence"], z=artists["depth"],
        mode="markers", marker=dict(size=3, color="#9AA0A6", opacity=0.3),
        text=artists["artist"], hovertemplate="%{text}<extra>your artist</extra>", name="Your artists",
    )) #your own artists, faint, for orientation
    for _, row in new_artists.iterrows(): #a line from the selected artist to each new one
        fig_new.add_trace(go.Scatter3d(
            x=[seed_row["arousal"].iloc[0], row["arousal"]],
            y=[seed_row["valence"].iloc[0], row["valence"]],
            z=[seed_row["depth"].iloc[0], row["depth"]],
            mode="lines", line=dict(color="#ea5a4f", width=3), hoverinfo="skip", showlegend=False,
        ))
    fig_new.add_trace(go.Scatter3d(
        x=new_artists["arousal"], y=new_artists["valence"], z=new_artists["depth"],
        mode="markers+text", marker=dict(size=8, color="#ea5a4f"),
        text=new_artists["artist"], textposition="top center",
        customdata=(new_artists["match"] * 100).round(), 
        hovertemplate="%{text}<br>%{customdata}% similar on Last.fm<extra>new to you</extra>",
        name="New to you",
    ))
    fig_new.add_trace(go.Scatter3d(
        x=seed_row["arousal"], y=seed_row["valence"], z=seed_row["depth"],
        mode="markers", marker=dict(size=11, color="#E8B931", symbol="diamond"),
        text=seed_row["artist"], hovertemplate="%{text}<extra>selected</extra>", name="Selected",
    ))
    fig_new.update_layout(
        scene=dict(xaxis=dict(title="Arousal", range=[1, 10]),
                   yaxis=dict(title="Valence", range=[1, 10]),
                   zaxis=dict(title="Depth", range=[1, 10])),
        height=550, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)", legend=dict(orientation="h", y=1.02),
    )
    with discover_plot, card("discover_plot"):
        st.plotly_chart(fig_new, width="stretch", key="discover_chart")

    with card("discover_table"):
        st.subheader(f"New artists similar to {seed}")
        table = new_artists.assign(match=(new_artists["match"] * 100).round().astype(int))
        st.dataframe(
            table[["artist", "match", "minutes", "url"]],
            column_config={
                "artist": "Artist",
                "match": st.column_config.NumberColumn("Relative similarity", format="%d %%",
                                                       help="100% = Last.fm's most similar artist to your pick. " \
                                                       "The closest ones you already know are skipped, " \
                                                       "relative similarity refers to similarity relative to the most similar pick."),
                "minutes": "Minutes you listened",
                "url": st.column_config.LinkColumn("Listen on Spotify", display_text="Open in Spotify"),
            },
            hide_index=True,
        )
        st.caption("Similarity comes from Last.fm (based on which artists the same people listen to). "
                   "The position in the space comes from the genre tags, so it can differ from the similarity.")