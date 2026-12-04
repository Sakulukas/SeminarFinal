import streamlit as st
import numpy as np
import pandas as pd 

from taste import build_artist_space, DIMS, Scores, artist_point

Types = {
    "The Dreamer": {"point": (2, 8, 2), "emoji": "😴", "text": "Daydreaming your way to Uni"},
    "The Thinker": {"point": (3, 5, 9), "emoji": "🤔", "text": "Profound taste for deep conversations"},
    "The Rebel": {"point": (9, 4, 6), "emoji": "👩‍🎤", "text": "Intense, loud and authentic"},
    "The Sunshine": {"point": (6, 9, 3), "emoji": "🌞", "text": "Brings a smile to everybody's face"},
    "The Wanderer": {"point": (3, 6, 4), "emoji": "🥾", "text": "Calm background music for long trips"},
    "High Perfomer": {"point": (9, 9, 9), "emoji": "🤑", "text": "Couldn't choose just one dimension to max out"},
    "The Star": {"point": (4, 5, 6), "emoji": "🌟", "text": "Hopeful and always searching for the positive things"},
    "The Regent": {"point": (6, 1, 7), "emoji": "👑", "text": "Controls his playlists with an iron grip"},
    "The Lover": {"point": (7, 8, 2), "emoji": "💘", "text": "Romanticises even the longest study days"}
}

def nearest_type(point):
    best_name, best_dist = None, float("inf")
    for name, info in Types.items():
        dist = np.linalg.norm(np.array(info["point"]) - point)
        if dist < best_dist:
            best_name, best_dist = name, dist
    return best_name, Types[best_name]

Questions = [
    ("What's your favourite drink?", {
        "El Tony Mate": (2, 1, 1),
        "Coffee": (1, -1, 2),
        "Water": (-2, 0, 1),
        "Beer": (1, 2, -2),
    }),
    ("What's your favourite weather?", {
        "Rainy": (-1, -2, 2),
        "Sunny": (1, 2, 0),
        "Thunderstorm": (1, -2, 1),
        "Foggy": (-2, -1, 2)
    }),
    ("What's your favourite Sport to watch?", {
        "Football": (1, 1, -1),
        "Basketball": (2, 1, 0),
        "Chess": (-2, -1, 3),
        "Darts": (-1, 2, -1)
    }),
    ("What's your favourite chip brand?", {
        "Pringles": (1, 1, -1),
        "Zweifel": (0, 2, 1),
        "Tyrrell's": (0, 1, 2),
        "Dorito": (2, 1, -2)
    }),
    ("What's your dream vacation spot?", {
        "Las Vegas": (3, -1, -3),
        "Beijing": (1, 1, 1),
        "Casablanca": (1, 2, 1),
        "Tbilisi": (-1, 2, 2)
    })]

