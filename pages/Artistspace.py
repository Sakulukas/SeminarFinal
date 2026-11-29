import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from ui import card, render_header
import streamlit as st 
from genres import genre_of_tag, pick_artists, ARTIST
from api_call import get_artist_info
#the goal of this page is the creation of a 3d space that is similar to a probability density cloud (see electron3d.py on github repo). Each song gets a rating in the
#three categories and will then get a vector attached that. the coordinates of your songs will show you trends in your song choices as well as 
#show you songs thta are similar to it. This will be done by estimating the euklidian distance between songs 

st.set_page_config(page_title="Song Space", page_icon= "🌌", layout="wide")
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


st.title("Your Song Space")
st.caption("3D coordinate system, where every dot is a song and similar songs are close to each other")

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