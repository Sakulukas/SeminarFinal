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


