import math

import pandas as pd 
import plotly.express as px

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
