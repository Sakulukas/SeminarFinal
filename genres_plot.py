from contextlib import nullcontext

import pandas as pd
import plotly.express as px
import streamlit as st

from api_call import get_artist_info
from genres import genre_shares, map_tags_to_genre, pick_artists


def render_genres(plays, style_figure=None, card_factory=None):
    style = style_figure or (lambda fig: fig)
    card = card_factory or (lambda name: nullcontext())

    with card("genres"):
        st.subheader("Genres over time")
        artists, covered = pick_artists(plays)
        saved = st.session_state.get("genres")

        if saved is None or saved["artists"] != artists:  # not loaded yet, or different data uploaded
            st.caption(f"Looks up your top {len(artists)} artists on Last.fm "
                       f"({covered:.0%} of your listening time). The first time takes about a minute.")
            if st.button("Load genres", key="load_genres"):
                progress = st.progress(0.0)
                genre_of = {}
                for i, artist in enumerate(artists, start=1):
                    genre_of[artist] = map_tags_to_genre(get_artist_info(artist))
                    progress.progress(i / len(artists), text=f"{i} of {len(artists)} artists")
                st.session_state.genres = {"artists": artists, "genre_of": genre_of}
                st.rerun()  # draw the page again, now with the chart
            return

        shares = genre_shares(plays, saved["genre_of"], max_genres=8)
        fig = px.area(shares, x="period", y="share", color="genre",
                      labels={"period": "Quarter", "share": "Share of listening time", "genre": "Genre"})
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(style(fig), width="stretch", theme=None, key="genre_chart")
        st.caption(f"Genre data from Last.fm. Each artist counts as one genre. "
                   f"Based on {len(artists)} artists ({covered:.0%} of the listening time).")

        with st.expander("Which genre each artist got"):
            table = pd.DataFrame({"Artist": list(saved["genre_of"]),
                                  "Genre": list(saved["genre_of"].values())})
            st.dataframe(table, hide_index=True, width="stretch")