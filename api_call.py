import time
import requests
import streamlit as st

API_URL = "https://ws.audioscrobbler.com/2.0/"

class LastfmError(Exception):
    """in case something goes wrong with api call that is not "artist not found" """

@st.cache_data(ttl="7d", show_spinner=False) #makes artists only fetched once/wk
def _fetch_top_tags(artist, api_key):
    """Return top tags of a certain artist. If API has no info, returns empty list"""
    time.sleep(0.2)
    params = {
        "method" : "artist.gettoptags",
        "artist": artist,
        "api_key": api_key,
        "format": "json",
        "autocorrect": 1, #still finds misspelled names (not if gibberish)
    }
    
    response = requests.get(API_URL, params=params, timeout=10)
    data = response.json()
    if "error" in data: #if for ex. artist isnt found
        if data["error"] == 6:
            return []
        raise LastfmError(f"error {data['error']}: {data.get('message')}")
    response.raise_for_status()
    return [tag["name"].lower() for tag in data["toptags"]["tag"][:5]]


def get_artist_info(artist):
    try:
        api_key = st.secrets["LASTFM_API_KEY"]
    except Exception:
        return []
    try:
        return _fetch_top_tags(artist, api_key)
    except (requests.RequestException, ValueError, LastfmError) as error:
        print(f"Last.fm lookup failed for {artist!r}: {error}")
        return []

@st.cache_data(ttl="7d", show_spinner=False) #similar artists are also only fetched once/wk
def _fetch_similar(artist, api_key, limit):
    """Similar artists from Last.fm, most similar first. errors are raised, so they are not cached"""
    time.sleep(0.2)
    params = {
        "method": "artist.getsimilar",
        "artist": artist,
        "api_key": api_key,
        "format": "json",
        "autocorrect": 1,
        "limit": limit,
    }
    response = requests.get(API_URL, params=params, timeout=10)
    data = response.json()
    if "error" in data:
        if data["error"] == 6: #artist not found: a real answer, may be cached
            return []
        raise LastfmError(f"error {data['error']}: {data.get('message')}")
    response.raise_for_status()
    return [{"name": a["name"], "match": float(a["match"]), "url": a.get("url", "")}
            for a in data["similarartists"]["artist"]]


def get_similar_artists(artist, limit=30):
    """Returns [{"name", "match" (0-1), "url"}, ...]. Empty list if the API has nothing or is not reachable"""
    try:
        api_key = st.secrets["LASTFM_API_KEY"]
    except Exception:
        return []
    try:
        return _fetch_similar(artist, api_key, limit)
    except (requests.RequestException, ValueError, KeyError, LastfmError) as error:
        print(f"Last.fm similar-artist lookup failed for {artist!r}: {error}")
        return []